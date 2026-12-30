"""NBA board draws (W160.2-A): ONE ``GameDraws`` per NBA game from engine_v4_pam's team means plus the joint.py player layer.

Every NBA family prices from the same draw index (``board_draws.price`` reads it): moneyline, spread, game total, team total; player
points / rebounds / assists / threes; their sums (pra, pr, pa, ra: derived from the same draws); and same-game combos. What the draws
cannot price yet is listed by ``coverage()`` with the missing stat, not guessed.

Means. v4_pam = v2 core + the seven v4 matchup factors (``engine_v4``) + the PAM rotation-archetype shift (``engine_v4_pam``), all as of
the row. Per game, if either team has no PAM mix (no expected rotation, or fewer than ``MIN_COVERED`` classified players) the game
falls back to v4 for THAT game only and ``inputs_stamp["means"]`` says so and why. If the v4 matchup inputs themselves are missing the
build raises ``MissingInput``: there is no third engine to fall back to and a guess is not a price. v3's availability layer is NOT in
v4_pam (its factor parquet is not rebuildable, W151.5), so this board carries no injury-report shift: the roster minutes are the
expected rotation, not tonight's lineup.

Point in time. Every input is stamped ``name -> (source, timestamp)``; ``build_game_draws`` raises ``LookaheadError`` if any stamp is
after ``as_of`` or ``as_of`` is not before the tip. The result's ``inputs_stamp`` is the contract's ``{name: "source @ timestamp"}``.

Draws are the engine's raw distribution (no Platt: v4's recipe fits none), team scores from ``engine_v2.simulate`` with the ties it
leaves behind broken here (v2 adds +1 to home only when its flip says so; 1.5% of draws stay tied and home ML + away ML sum to 0.985, GG-2083). v2 is not edited. Places no order, reads no ledger.

Periods (W176.2). With ``PM_NBA_PERIODS=1`` (default OFF) the regulation part of the same draws is split into quarters and halves by
``rest_of_game.periods_from_final`` (reads its committed segment table); no full-game or player draw moves. OFF, the board does no I/O.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Mapping, Optional

import numpy as np

from prediction_market_bot.board_draws.adapters import from_nba
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4_pam as VP, follow_game as FG, joint as J, rest_of_game as R

MODEL_ID = "nba_board_v4_pam_w160_2a"
DEFAULT_DRAWS = 4000
# Earlier of the two NBA forward starts known at W160.2-A (ADR-0072 arm-order epoch 2026-11-06T01:03Z; LEAF-MAP-FWD 2026-11-12T00:25Z).
# GG-2075: calibration reads games before this. No registry-wide sweep of forward starts exists (GG-2079 text), so this is a floor, not a proof.
ADMISSIBLE_BEFORE = datetime.fromisoformat("2026-11-06T01:03:00+00:00")


class LookaheadError(ValueError):
    """An input is stamped after ``as_of`` (or ``as_of`` is not pre-game)."""


class MissingInput(ValueError):
    """An input v4 needs is absent: no price is made."""


@dataclass(frozen=True)
class MeansModel:
    """Everything fixed across games: v4 params + centres (refit on a TRAINING frame), the PAM ridge artifact (None = no PAM at all)."""
    params: V.V2Params
    centers: V3.Centers
    pam: Optional[Mapping] = None
    joint: J.JointParams = field(default_factory=J.JointParams)    # W113.3 fit; W114.4 pool latents off (did not help held out)
    n_draws: int = DEFAULT_DRAWS

    def sha(self) -> str:
        p = self.params
        body = dict(h=p.hca, t=p.tbias, sm=p.sd_margin, st=p.sd_total, shm=dict(p.shift_margin), sht=dict(p.shift_total),
                    c=dict(self.centers.mean), pam=self.pam, j=self.joint.__dict__, n=self.n_draws)
        return hashlib.sha256(json.dumps(body, sort_keys=True, default=float).encode()).hexdigest()[:16]


@dataclass(frozen=True)
class MeansInput:
    """One game's means inputs. ``row``: mu_poss, ppp_h, ppp_a and the seven v4 factor columns (as of the row). ``x_pam``: the six PAM
    factors, {} when a team has no mix, with ``pam_missing`` saying which input is missing."""
    row: Optional[Mapping[str, float]]
    x_pam: Mapping[str, float] = field(default_factory=dict)
    pam_missing: str = ""


@dataclass(frozen=True)
class GameInputs:
    game_id: str                          # "nba:<DDMMMYY><AWAY><HOME>", the key legs.py gives a ticker's game
    tip_utc: datetime
    as_of: datetime
    means: MeansInput
    home_roster: J.JointRoster
    away_roster: J.JointRoster
    home_names: tuple                     # display names, same order as the roster (Kalshi codes derive from them)
    away_names: tuple
    stamps: Mapping[str, tuple]           # input name -> (source, datetime the input was observed through)
    seed: Optional[int] = None            # W177.1: the late re-price keeps the first build's seed, so only the news moves the price
    usual_pts: Optional[tuple] = None     # GG-2192: (home, away) mean points so far this season; None = players keep their own means
    pace: Optional[tuple] = None          # W183.1: (game possessions, home usual, away usual), only with PM_NBA_PACE_FOLLOW on


def team_means(model: MeansModel, inp: MeansInput):
    """(mean margin, mean total, source, why) for one game: v4_pam, or v4 for this game with the missing input named."""
    if inp.row is None:
        raise MissingInput("v4 matchup inputs missing (mu_poss / ppp / matchup factors): no price")
    row = dict(inp.row)
    need = ("mu_poss", "ppp_h", "ppp_a") + VP.V4_NAMES
    bad = [k for k in need if k not in row or not np.isfinite(row[k])]
    if bad:
        raise MissingInput(f"v4 matchup inputs missing: {bad}")
    if model.pam is not None and inp.x_pam:
        m, t = VP.means(model.params, model.centers, row, model.pam, inp.x_pam)
        return m, t, "v4_pam", ""
    why = inp.pam_missing or ("no_pam_artifact" if model.pam is None else "no_pam_factors")
    m, t = VP.means(model.params, model.centers, row)
    return m, t, "v4", why


def _check_point_in_time(inp: GameInputs) -> None:
    if inp.as_of >= inp.tip_utc:
        raise LookaheadError(f"{inp.game_id}: as_of {inp.as_of.isoformat()} is not pre-game (tip {inp.tip_utc.isoformat()})")
    for name, (src, ts) in inp.stamps.items():
        if ts > inp.as_of:
            raise LookaheadError(f"{inp.game_id}: input {name!r} ({src}) is stamped {ts.isoformat()}, after as_of {inp.as_of.isoformat()}")


def _seed(inp: GameInputs) -> int:
    return int(hashlib.sha256(f"{MODEL_ID}|{inp.game_id}|{inp.as_of.isoformat()}".encode()).hexdigest()[:8], 16) % 2_000_003


OT_MINUTES, GAME_MINUTES = 5.0, 48.0
OT_DISPERSION = 1.5      # variance / mean of one team's points in one overtime. ASSUMED, not measured: it widens the OT margin and adds
                         # points to the total, it cannot move a moneyline (the two sides are exchangeable in overtime).
MAX_OT = 12


def _break_ties(h: np.ndarray, a: np.ndarray, rng: np.random.Generator):
    """Settle a regulation tie the way the NBA does: play five-minute overtimes until one side leads (W161.1; was a coin flip worth one
    point, which left the winner's margin at 1 and the total unchanged). Each team scores a negative binomial with mean
    ``score * 5 / 48`` (its own regulation scoring rate over five minutes) and variance ``OT_DISPERSION`` times that mean, so both
    teams' final scores, and with them the margin, total, team totals and the player layer's team points, include the overtime
    points. Overtime is symmetric: given a tie, home and away are equally likely to lead, so home ML + away ML = 1 on every draw.
    Draws that are not tied are returned untouched. If ``MAX_OT`` overtimes all tie (about 1e-10 of ties) a fair coin gives one point."""
    h, a = h.copy(), a.copy()
    for _ in range(MAX_OT):
        idx = np.flatnonzero(h == a)
        if idx.size == 0:
            return h, a
        mu = np.maximum(h[idx] * (OT_MINUTES / GAME_MINUTES), 1e-6)          # a zero score cannot make the size parameter zero
        r, p = mu / (OT_DISPERSION - 1.0), 1.0 / OT_DISPERSION
        h[idx] += rng.negative_binomial(r, p)
        a[idx] += rng.negative_binomial(r, p)
    idx = np.flatnonzero(h == a)
    up = rng.random(idx.size) < 0.5
    h[idx[up]] += 1.0
    a[idx[~up]] += 1.0
    return h, a


def build_game_draws(inp: GameInputs, model: MeansModel, joint_version: str = J.DEFAULT_VERSION) -> GameDraws:
    """Simulate one game once: v4_pam (or v4) means -> team scores -> joint player layer on the same draws -> contract ``GameDraws``.

    ``joint_version`` (W161.4) picks the player layer's dependence parameters by id (``joint.VERSIONS``). The default leaves ``model.joint`` as given, so
    default output is unchanged (bit-identical); a named version replaces it, names itself in ``inputs_stamp["joint_version"]`` and moves no team score."""
    if joint_version != J.DEFAULT_VERSION:
        model = replace(model, joint=J.params_for(joint_version))
    _check_point_in_time(inp)
    m, t, source, why = team_means(model, inp.means)
    seed = _seed(inp) if inp.seed is None else inp.seed
    h, a = V.simulate(model.params, m, t, model.n_draws, seed=seed)
    periods = None
    if os.environ.get("PM_NBA_PERIODS", "") == "1":                     # split BEFORE ties are broken: halves and quarters exclude OT
        periods = R.periods_from_final(R.load_table(), h, a, m, t, seed=seed + 3)
    h, a = _break_ties(h, a, np.random.default_rng(seed + 2))
    margin_abs = np.abs(h - a)
    rng = np.random.default_rng(seed + 1)
    ros_h = replace(inp.home_roster, team_mean_pts=(t + m) / 2.0)        # pace is T / the engine's own mean, not a trailing average
    ros_a = replace(inp.away_roster, team_mean_pts=(t - m) / 2.0)
    if inp.usual_pts is not None:                                        # GG-2192: the game's level reaches the players
        ph, pa = (None, None) if inp.pace is None else ((inp.pace[0], inp.pace[1]), (inp.pace[0], inp.pace[2]))
        ros_h = FG.follow(ros_h, ros_h.team_mean_pts, inp.usual_pts[0], ph)
        ros_a = FG.follow(ros_a, ros_a.team_mean_pts, inp.usual_pts[1], pa)
    jd = {}
    for side, ros, pts, opp, opp_ros in (("home", ros_h, h, a, ros_a), ("away", ros_a, a, h, ros_h)):
        d = J.simulate_team(pts, margin_abs, ros, rng, model.joint, opp_pts=opp, opp_mean_pts=opp_ros.team_mean_pts)
        jd[side] = replace(d, stat={k: v.astype(np.int16) for k, v in d.stat.items()})     # int16: a slate is ~4x smaller, values are < 100
    stamp = {n: f"{src} @ {ts.isoformat()}" for n, (src, ts) in sorted(inp.stamps.items())}
    stamp["means"] = source if source == "v4_pam" else f"v4 (fallback, pam_missing: {why})"
    stamp["engine_params"] = f"{MODEL_ID} sha {model.sha()}"
    if joint_version != J.DEFAULT_VERSION:
        stamp["joint_version"] = joint_version
    stamp["mean_margin_total"] = f"{m:.4f} / {t:.4f}"
    if J.trim_centred():                  # W187.1: minutes each price used, and the mean the game drew (no " @ ": not a point-in-time input)
        stamp[J.MINUTES_STAMP] = J.minutes_stamp({"home": (inp.home_names, ros_h, jd["home"]), "away": (inp.away_names, ros_a, jd["away"])})
    if inp.usual_pts is not None:
        stamp["players_follow_game"] = f"{FG.VERSION} {FG.ratio(ros_h.team_mean_pts, inp.usual_pts[0]):.3f} / {FG.ratio(ros_a.team_mean_pts, inp.usual_pts[1]):.3f} @ {inp.as_of.isoformat()}"
        if inp.pace is not None:
            stamp["players_follow_game"] = f"{FG.PACE_VERSION} poss {inp.pace[0]:.1f} (usual {inp.pace[1]} / {inp.pace[2]}) + {stamp['players_follow_game']}"
    if periods is not None:
        stamp["periods"] = f"{R.MODEL_ID} table {R.table_id(R.load_table())}"
    return from_nba(h, a, {"home": (inp.home_names, jd["home"]), "away": (inp.away_names, jd["away"])}, seed=seed, model_id=MODEL_ID,
                    game_id=inp.game_id, as_of=inp.as_of.isoformat(), inputs_stamp=stamp, periods=periods)


class BoardDrawsCache:
    """One ``GameDraws`` per (game, as_of); a repeat returns the cached object, a repeat with changed inputs raises."""

    def __init__(self, model: MeansModel, joint_version: str = J.DEFAULT_VERSION) -> None:
        self.model, self.joint_version, self._d, self.builds = model, joint_version, {}, 0

    @staticmethod
    def _fingerprint(inp: GameInputs) -> str:
        r = lambda x: [list(map(float, v)) if not isinstance(v, str) else v for v in x]
        body = dict(m=dict(inp.means.row or {}), x=dict(inp.means.x_pam), why=inp.means.pam_missing,
                    ros=[[ros.players, list(map(float, ros.mpg)), {s: list(map(float, v)) for s, v in ros.mu.items()},
                          None if ros.usage is None else list(map(float, ros.usage))]
                         + ([] if ros.p_play is None else [list(map(float, ros.p_play))]) for ros in (inp.home_roster, inp.away_roster)],
                    st={k: [v[0], v[1].isoformat()] for k, v in inp.stamps.items()}, tip=inp.tip_utc.isoformat())
        return hashlib.sha256(json.dumps(body, sort_keys=True, default=float).encode()).hexdigest()

    def get(self, inp: GameInputs) -> GameDraws:
        key, fp = (inp.game_id, inp.as_of.isoformat()), self._fingerprint(inp)
        if key in self._d:
            if self._d[key][0] != fp:
                raise ValueError(f"{key}: inputs changed at the same as_of; use a new as_of")
            return self._d[key][1]
        g = build_game_draws(inp, self.model, self.joint_version)
        self._d[key] = (fp, g)
        self.builds += 1
        return g

    def nbytes(self) -> int:
        return sum(int(g.home.nbytes + g.away.nbytes + sum(np.asarray(v).nbytes for v in g.players.values())) for _, g in self._d.values())


# ---------------------------------------------------------------- what the draws can and cannot price

def coverage(g: GameDraws, player: Optional[str] = None) -> dict:
    """{family: "priced" | "unpriced: <reason>"} for every NBA family ``legs.py`` parses, tested against THIS draw set (one representative
    ticker each), so the list cannot drift from the draws. ``player`` = a Kalshi code in the draws (default: the first one)."""
    from prediction_market_bot.board_draws import legs as L, price as PR
    home = g.game_id.split(":", 1)[-1]
    away_c, home_c = home[-6:-3], home[-3:]
    if player is None:
        player = next((k[1] for k in g.players if k[0] == "home"), "XPLAYER")
    ev = home
    tickers = {"moneyline": f"KXNBAGAME-{ev}-{home_c}", "spread": f"KXNBASPREAD-{ev}-{home_c}3", "total": f"KXNBATOTAL-{ev}-220",
               "team_total": f"KXNBATEAMTOTAL-{ev}-{home_c}110",
               "1H_spread": f"KXNBA1HSPREAD-{ev}-{home_c}2", "1H_total": f"KXNBA1HTOTAL-{ev}-110", "1Q_total": f"KXNBA1QTOTAL-{ev}-55"}
    for ser, stat in L.PLAYER_SERIES["nba"].items():
        tickers[f"player_{stat}"] = f"KXNBA{ser}-{ev}-{home_c}{player}0-10"
    out = {}
    for fam, tk in tickers.items():
        leg = L.parse_ticker(tk)
        r = PR.price_leg(g, leg)
        out[fam] = "priced" if r["p"] is not None else f"unpriced: {r['reason']}"
    return out


# The three period families are missing only while PM_NBA_PERIODS is OFF; ``coverage`` tests the draws it is given either way.
MISSING_STAT = {"player_steals": "steals", "player_blocks": "blocks", "player_stocks": "steals + blocks", "player_free_throws": "free throws made",
                "1H_spread": "first-half score (period draws)", "1H_total": "first-half score (period draws)",
                "1Q_total": "first-quarter score (period draws)"}
