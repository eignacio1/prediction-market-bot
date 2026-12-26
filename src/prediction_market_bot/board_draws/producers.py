"""W161.3: the ONE producer. ``PRODUCERS[sport](game, as_of, *, joint_version="base", source=None) -> GameDraws``.

Before this module nothing called ``store.save``: the engines could emit ``GameDraws`` in code, but no evening run turned them into files the
challenger could read. A producer here takes one game and the decision time and returns that game's draws; ``scripts/board_draws_produce.py``
loops a slate over it and writes the store. Challenger only: no order, no sizing, no ledger row is made here.

What a producer guarantees (tests pin each):
  * point in time: ``as_of`` is before the tip; every input comes from ``source`` (the box files at ``as_of``) and is stamped in
    ``inputs_stamp``; a stamp dated after ``as_of`` raises ``LookaheadError``.
  * seeded from (game_id, as_of) by ``derive_seed``: the same game at the same decision time gives byte-identical draws.
  * ``game_id`` is the ticker grammar's game key (``nba:26DEC19LALDEN``), the key ``store.load`` and ``legs.parse_ticker`` use, whatever id the
    engine used internally; ``as_of`` is a UTC ISO string; integer arrays are shrunk losslessly (``shrink``) so a night's store stays small.
  * ``joint_version`` ("base" = today's player layer, output unchanged) is passed to the sport's player layer when that layer accepts it
    (161.4 publishes corrections as ids); a non-base id on a layer that does not take one raises ``UnsupportedJointVersion``, never silently
    prices on the base layer.
  * MLB is registered and skips with reason ``idle`` (no 2026 games until the 2027 season).

``source`` supplies the sport's inputs (``board_draws/box_sources.py`` reads the box; tests pass a fake). A producer never reads a file itself.
"""
from __future__ import annotations

import hashlib
import inspect
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Callable, Mapping, Optional

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.board_draws.store import iso_z

# Draws per game. NBA's is the engine's own default (the W160.2-A calibration ran at it); NHL / NFL are their emitters' defaults. The store
# holds ints (``shrink``), so a night's bytes are dominated by player arrays, not the draw count: measure and change via ``--draws``.
N_DRAWS = {"nba": 4000, "nhl": 20000, "nfl": 20000}
NHL_PERIOD_LABELS = {1: "1P", 2: "2P", 3: "3P"}      # board_draws/legs.py period labels; the emitter keys periods 1, 2, 3 and "OT"


class ProducerSkip(Exception):
    """One game is not produced, with the reason that goes in the run summary (never a guess in place of an input)."""

    def __init__(self, reason: str, detail: str = "") -> None:
        super().__init__(f"{reason}: {detail}" if detail else reason)
        self.reason, self.detail = reason, detail


class UnsupportedJointVersion(ProducerSkip):
    def __init__(self, sport: str, version: str) -> None:
        super().__init__("joint_version_unsupported", f"{sport} player layer takes no joint_version {version!r}")


class LookaheadError(ProducerSkip):
    def __init__(self, detail: str) -> None:
        super().__init__("lookahead", detail)


@dataclass(frozen=True)
class Game:
    sport: str                       # nba | nfl | nhl | mlb
    event: str                       # the ticker's event suffix: <DDMMMYY><AWAY><HOME>, e.g. 26DEC19LALDEN
    away: str
    home: str
    tip_utc: Optional[datetime] = None

    @property
    def game_key(self) -> str:
        return f"{self.sport}:{self.event}"


def parse_game(sport: str, event: str, tip_utc: Optional[datetime] = None) -> Game:
    """``event`` = a Kalshi event ticker (``KXNBAGAME-26DEC19LALDEN``) or its suffix. Raises ``ProducerSkip`` when the teams do not split."""
    from prediction_market_bot.board_draws import legs as L
    suffix = event.split("-", 1)[1] if event.startswith("KX") else event
    m = L._EVENT.match(suffix)
    if not m:
        raise ProducerSkip("bad_event", event)
    teams = L._split_teams(m.group("teams"), "", L.TEAM_CODES.get(sport))
    if teams is None:
        raise ProducerSkip("ambiguous_team_split", event)
    return Game(sport, suffix, teams[0], teams[1], tip_utc)


def utc(x) -> datetime:
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(x).replace("Z", "+00:00")).astimezone(timezone.utc)


def derive_seed(game_id: str, as_of, salt: str = "") -> int:
    """A seed that is a function of (game_id, as_of) and nothing else, so a re-run at the same decision time is the same draw set."""
    return int(hashlib.sha256(f"board_draws|{salt}|{game_id}|{iso_z(utc(as_of))}".encode()).hexdigest()[:8], 16) % 2_000_003


def shrink(a):
    """Smallest signed int dtype that holds ``a`` exactly (an integer or integer-valued float array; anything else is returned as it is)."""
    a = np.asarray(a)
    if a.dtype.kind == "f" and a.size and np.isfinite(a).all() and np.array_equal(a, np.rint(a)) and np.abs(a).max() < 2**31:
        a = a.astype(np.int64)                               # integer-valued floats (NBA scores) are counts; exactly representable
    if a.dtype.kind not in "iu" or a.size == 0:
        return a
    lo, hi = int(a.min()), int(a.max())
    for dt in (np.int8, np.int16, np.int32):
        if np.iinfo(dt).min <= lo and hi <= np.iinfo(dt).max:
            return a.astype(dt, copy=False)
    return a


def _check_pre_game(game: Game, as_of: datetime) -> None:
    if game.tip_utc is None:
        raise ProducerSkip("no_tip")
    if as_of >= game.tip_utc:
        raise ProducerSkip("as_of_not_pre_game", f"as_of {iso_z(as_of)} tip {iso_z(game.tip_utc)}")


def _accepts(fn: Callable, name: str) -> bool:
    try:
        return name in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


def finalize(g: GameDraws, game: Game, as_of: datetime, *, joint_version: str = "base") -> GameDraws:
    """Re-key a sport's draws to the store's contract: game key, ISO ``as_of``, shrunk ints, a ``joint_version`` stamp. Same draws, same values."""
    if g.sport and g.sport != game.sport:
        raise ValueError(f"producer for {game.sport} got {g.sport} draws")
    periods = None
    if g.periods:
        periods = {(NHL_PERIOD_LABELS.get(k, k) if game.sport == "nhl" else k): (shrink(v[0]), shrink(v[1])) for k, v in g.periods.items()}
    stamp = dict(g.inputs_stamp)
    stamp["joint_version"] = joint_version
    # W166.5 / GG-2165: the scheduled tip rides in every sport's stamp (a plain ISO string: no " @ ", so the point-in-time check ignores it, and a schedule
    # fact is known pre-game), so board mode can give every row its horizon; without it every board row routed NO_BET "started_or_unparseable".
    if game.tip_utc is not None:
        stamp["tip_utc"] = iso_z(game.tip_utc)
    return replace(g, home=shrink(g.home), away=shrink(g.away), players={k: shrink(v) for k, v in g.players.items()}, periods=periods,
                   sport=game.sport, game_id=game.game_key, as_of=iso_z(as_of), inputs_stamp=stamp, n=None)


def assert_stamps_not_after(g: GameDraws, as_of: datetime) -> None:
    """Every stamp that carries a timestamp (``... @ <ISO>`` or ``{"timestamp": <ISO>}``) is at or before ``as_of``."""
    def ts_of(v):
        if isinstance(v, Mapping):
            return v.get("timestamp") or v.get("snapshot_at_utc")
        if isinstance(v, str) and " @ " in v:
            return v.rsplit(" @ ", 1)[1]
        return None
    for name, v in g.inputs_stamp.items():
        t = ts_of(v)
        if t:
            try:
                tt = utc(t)
            except ValueError:
                continue
            if tt > as_of:
                raise LookaheadError(f"{g.game_id}: input {name!r} stamped {iso_z(tt)} is after as_of {iso_z(as_of)}")


# ------------------------------------------------------------------------------------------------------------------ the sports
def produce_nba(game: Game, as_of, *, joint_version: str = "base", source=None, n_draws: Optional[int] = None) -> GameDraws:
    from prediction_market_bot.nba_engine import board_draws_nba as B
    as_of = utc(as_of)
    _check_pre_game(game, as_of)
    inp, model = source.nba(game, as_of)                    # (GameInputs, MeansModel), every input stamped
    from prediction_market_bot.nba_engine import follow_game as FG
    inp = replace(inp, usual_pts=FG.usual_from(source, game, as_of), pace=FG.pace_from(source, game))         # GG-2192, W183.1
    if n_draws:
        model = replace(model, n_draws=n_draws)
    kw = {}
    if joint_version != "base":
        if not _accepts(B.build_game_draws, "joint_version"):
            raise UnsupportedJointVersion("nba", joint_version)
        kw["joint_version"] = joint_version
    try:
        g = B.build_game_draws(replace(inp, game_id=game.game_key, as_of=as_of, tip_utc=game.tip_utc), model, **kw)
    except B.LookaheadError as e:
        raise LookaheadError(str(e)) from e
    except KeyError as e:                                   # 161.4's layer refuses an id it does not know: a skip, never priced on base
        if "joint_version" in str(e):
            raise UnsupportedJointVersion("nba", joint_version) from e
        raise
    except B.MissingInput as e:
        raise ProducerSkip("missing_input", str(e)) from e
    return finalize(g, game, as_of, joint_version=joint_version)


def produce_nhl(game: Game, as_of, *, joint_version: str = "base", source=None, n_draws: Optional[int] = None) -> GameDraws:
    from prediction_market_bot.nhl_engine import board_draws_v1 as B
    as_of = utc(as_of)
    _check_pre_game(game, as_of)
    spec = source.nhl(game, as_of)       # {"fit", "row", "features_as_of", "snapshot_rows", "snapshot_key", "gsax_by_goalie", "period_shares", "rates", "fit_id", "player_layer"}
    spec = dict(spec)
    player_layer = spec.pop("player_layer", None)           # a callable (GameDraws, joint_version) -> GameDraws, or None: team-level draws only
    fit = spec.pop("fit")
    row = spec.pop("row")
    try:
        g = B.emit_game_draws(fit, row, game_id=game.game_key, as_of=as_of, n=n_draws or N_DRAWS["nhl"],
                              seed=derive_seed(game.game_key, as_of, "nhl"), **spec)
    except ValueError as e:
        if "not point-in-time" in str(e):
            raise LookaheadError(str(e)) from e
        raise ProducerSkip("emit_refused", str(e)) from e
    if player_layer is not None:
        if joint_version != "base" and not _accepts(player_layer, "joint_version"):
            raise UnsupportedJointVersion("nhl", joint_version)
        try:
            g = player_layer(g, joint_version=joint_version) if _accepts(player_layer, "joint_version") else player_layer(g)
        except KeyError as e:                               # unknown correction id from the layer: a skip, never priced on base
            if "joint_version" in str(e):
                raise UnsupportedJointVersion("nhl", joint_version) from e
            raise
    elif joint_version != "base":
        raise UnsupportedJointVersion("nhl", joint_version)
    return finalize(g, game, as_of, joint_version=joint_version)


def _key_by_code(g):
    """GG-2164: ``nfl_game_draws`` keys players by gsis id (its research readers depend on that); ``price._player`` looks a leg up by the Kalshi code
    (``<INITIAL><SURNAME>``), as the NBA and MLB stores are keyed. Re-keyed here, on the one path that feeds the board. ``player_codes`` in the
    stamp ("side:pid=code;...") is the map, and codes are unique within a team (``v3_players.eligible`` drops ambiguous ones)."""
    codes = {}
    for kv in str(g.inputs_stamp.get("player_codes", "")).split(";"):
        if "=" in kv:
            who, code = kv.rsplit("=", 1)
            codes[tuple(who.split(":", 1))] = code
    return replace(g, players={(side, codes.get((side, pid), pid), stat): v for (side, pid, stat), v in g.players.items()})


def _no_tie(g):
    """W179.4: a playoff game is played until someone wins; ``board_v3._overtime`` leaves some draws tied (a regular-season rule). Each tied
    draw gets a coin winner by 3 or 7 (the board's own overtime split). Player draws are untouched. Seeded by the game's own seed."""
    import numpy as np
    from prediction_market_bot.nfl_engine.board_v3 import OT_FG
    h, a = np.asarray(g.home).copy(), np.asarray(g.away).copy()
    r = np.random.default_rng(int(g.seed or 0) + 19)
    side, pts = r.random(len(h)), np.where(r.random(len(h)) < OT_FG, 3, 7).astype(h.dtype)
    tied = h == a
    h[tied & (side < 0.5)] += pts[tied & (side < 0.5)]
    a[tied & (side >= 0.5)] += pts[tied & (side >= 0.5)]
    return replace(g, home=h, away=a, inputs_stamp={**g.inputs_stamp, "playoff": f"no_tie;resolved={int(tied.sum())}"}, n=None)


def produce_nfl(game: Game, as_of, *, joint_version: str = "base", source=None, n_draws: Optional[int] = None) -> GameDraws:
    from prediction_market_bot.nfl_engine import draws_adapter as A
    as_of = utc(as_of)
    _check_pre_game(game, as_of)
    spec = source.nfl(game, as_of)       # {"cond", "line", "total", "home", "away", "roster", "stamps"}: line / total read point in time
    if joint_version != "base":
        raise UnsupportedJointVersion("nfl", joint_version)  # nfl_game_draws takes no joint_version yet (161.4 owns player_layer)
    g = A.nfl_game_draws(spec["cond"], spec["line"], spec["total"], spec["home"], spec["away"], spec.get("roster"), game.game_key, as_of,
                         n=n_draws or N_DRAWS["nfl"], seed=derive_seed(game.game_key, as_of, "nfl"), stamps=spec.get("stamps"))
    from prediction_market_bot.nfl_engine.season_stakes_nfl import scale_passing   # W178.6 / W179.4: no-op unless apply_weekly stamped a passer
    g = scale_passing(g)
    g = A.team_follow(g, spec["line"], spec["total"], spec.get("usual_pts"))   # W183.1: PM_NFL_TEAM_FOLLOW, OFF
    if spec.get("playoff"):
        g = _no_tie(g)
    return finalize(_key_by_code(g), game, as_of, joint_version=joint_version)


def produce_mlb(game: Game, as_of, *, joint_version: str = "base", source=None, n_draws: Optional[int] = None) -> GameDraws:
    raise ProducerSkip("idle", "MLB has no 2026 games; the 2027 slate is the next input (W161.1 owns the MLB engine)")


PRODUCERS: dict = {"nba": produce_nba, "nhl": produce_nhl, "nfl": produce_nfl, "mlb": produce_mlb}


def produce(game: Game, as_of, *, joint_version: str = "base", source=None, n_draws: Optional[int] = None) -> GameDraws:
    """Dispatch + the point-in-time stamp check, the one entry the run script calls."""
    fn = PRODUCERS.get(game.sport)
    if fn is None:
        raise ProducerSkip("unknown_sport", game.sport)
    g = fn(game, as_of, joint_version=joint_version, source=source, n_draws=n_draws)
    assert_stamps_not_after(g, utc(as_of))
    return g
