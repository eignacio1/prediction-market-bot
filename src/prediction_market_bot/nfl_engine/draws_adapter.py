"""NFL adapter (W160.5): board_v3 draws + the v3 player layer -> one ``GameDraws`` (the W160 draw spec, board_draws/contract.py).

One call prices a game's whole board from ONE simulation: moneyline, spread, total, team totals AND player props and same-game combos
share the draw index. The anchoring is v3's own (price_board_v3): the tilt (a, b) is solved on the NEUTRAL draws so the market's spread
and total are the medians, then applied per draw to the CONDITIONED draws. ``GameDraws`` arrays are equal-weight, so the weighted draws
are resampled by systematic resampling (deterministic given the seed); ``ess`` of the weights and the number of distinct source draws
are stamped, because a heavily tilted game carries fewer independent draws than ``n``.

Contract: ``GameDraws`` is 160.1's (``prediction_market_bot.board_draws.contract``), which generalizes ``nba_engine.sgp_price.GameDraws``.
It is imported at call time (``contract_cls`` overrides it), so this module does not exist-or-fail at import. If 160.1 has not landed
the call raises ``ContractMissing`` rather than inventing a parallel type (W160 rule: no other draw type).
"""
from __future__ import annotations

import hashlib
import os
from dataclasses import replace
from datetime import datetime, timezone
from typing import Optional

import numpy as np
import pandas as pd

from prediction_market_bot.nfl_engine import board_v3 as B3
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine import player_usage as PU
from prediction_market_bot.nfl_engine import v3_players as VP
from prediction_market_bot.nfl_engine.board_v2 import _tilt

MODEL_ID = "nfl_board_v3_players_v1"
CORRECTED_SUFFIX = "_mc1"          # W180.3: appended to the model id when the margin correction and team catch volume are on


class ContractMissing(RuntimeError):
    """160.1's GameDraws is not importable (board_draws/contract.py has not landed)."""


def _contract():
    try:
        from prediction_market_bot.board_draws.contract import GameDraws      # type: ignore
    except ImportError as e:                                                   # pragma: no cover - exercised by test with the module absent
        raise ContractMissing("board_draws.contract.GameDraws (W160.1) is not on this tree; the NFL adapter will not define its own draw type") from e
    return GameDraws


def anchor_weights(hn: np.ndarray, an: np.ndarray, hc: np.ndarray, ac: np.ndarray, line: float, total: float,
                   factors=None) -> tuple:
    """price_board_v3's anchoring, returned per draw: weights w (sum 1) on the draw index, plus (a, b). The tilt is solved on the
    neutral draws and applied to the conditioned draws of the same index (common random numbers keep the weather / matchup shift).
    ``factors`` (W180.3) re-weights winning margins: solved with the tilt on the neutral draws, applied to each draw's own margin."""
    mn, tn = (hn - an).astype(int), (hn + an).astype(int)
    uniq, cnt = np.unique(np.stack([mn, tn], axis=1), axis=0, return_counts=True)
    base = cnt / cnt.sum()
    if factors is not None:
        base = base * B3.margin_factor(uniq[:, 0], factors)
        base = base / base.sum()
    _, a, b = _tilt(base, uniq[:, 0].astype(float), uniq[:, 1].astype(float), line, total)
    x = a * mn + b * tn
    w = np.exp(x - x.max())
    if factors is not None:
        w = w * B3.margin_factor((hc - ac).astype(int), factors)
    return w / w.sum(), float(a), float(b)


def systematic_resample(w: np.ndarray, n_out: int, seed: int) -> np.ndarray:
    """n_out source indices, one per equal-weight output draw (deterministic given seed)."""
    u = (np.random.default_rng(seed + 31337).random() + np.arange(n_out)) / n_out
    return np.minimum(np.searchsorted(np.cumsum(w), u), len(w) - 1)


def _sha(p) -> str:
    return hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]  # ledger-read-ok: frozen params json committed to git (a few kB)


def nfl_game_draws(cond: "B3.GameConditions", line: float, total: float, home: str, away: str, roster: Optional["PL.Roster"],
                   game_id: str, as_of: datetime, n: int = 20000, seed: int = 20261201, stamps: Optional[dict] = None,
                   contract_cls=None, slots: Optional[tuple] = None):
    """One game's equal-weight ``GameDraws`` (n draws), players on the same index.

    ``line`` is the market main spread (home-favoured positive), ``total`` the market total. ``roster`` must be built from games BEFORE
    ``as_of`` (point in time is the caller's: ``roster_asof``). ``stamps`` = the caller's input_name -> "source@timestamp" for weather,
    matchup book, lines; the adapter adds its own (params, layer, roster cut, anchor, ESS). ``slots`` overrides roster-derived slots (tests).
    """
    if as_of.tzinfo is None:
        raise ValueError("as_of must be timezone-aware UTC")
    cls = contract_cls or _contract()
    # W175.1: with no player rates (roster None) the game still gets team draws; before this the whole game, game lines included, raised.
    sl = slots or tuple(VP.TeamSlots(team=t) if roster is None else VP.team_slots(roster, t, (m, total))
                        for t, m in ((home, line), (away, -line)))
    hn, an = B3.simulate(cond, n, seed, neutral=True)
    hc, ac, tap = VP.simulate_with_players(cond, sl, n, seed)
    factors = B3.v4_tables()["margin_factor"] if B3.nfl_sim_v4_on() else None
    w, a, b = anchor_weights(hn, an, hc, ac, line, total, factors)
    src = systematic_resample(w, n, seed)
    players = {k: v[src] for k, v in VP.player_arrays(tap, sl).items()}
    ess = float(1.0 / (w ** 2).sum())
    stamp = dict(stamps or {})
    stamp.update(
        market_anchor=f"line={line:g};total={total:g};tilt_a={a:.5f};tilt_b={b:.5f}",
        v3_params=f"{B3.PARAMS_PATH.name}@{_sha(B3.PARAMS_PATH)}",
        player_rates=("none" if roster is None else f"nflverse week-stats through idx {roster.now_idx} (season*18+week)"),
        weights=f"ess={ess:.1f};distinct_source_draws={len(np.unique(src))};n={n}",
        player_flags=",".join(VP.PLAYER_FLAGS),
        player_codes=";".join(f"{s}:{p}={c}" for (s, p), c in sorted(VP.player_codes(sl).items())),
    )
    model_id = PU.MODEL_ID if any(s.rec_yards for s in sl) else MODEL_ID
    if factors is not None:
        model_id += CORRECTED_SUFFIX
        stamp["margin_correction"] = f"{B3.V4_PATH.name}@{_sha(B3.V4_PATH)}"
    return cls(home=hc[src].astype(np.int16), away=ac[src].astype(np.int16), periods=None, players=players, n=n, seed=seed,
               model_id=model_id, sport="nfl", game_id=game_id, as_of=as_of.astimezone(timezone.utc), inputs_stamp=stamp)


# W183.1 - a stat follows his team's expected points against that team's USUAL, at its measured size. Default OFF.
# Measured 2018-22, read 2023-25 with playoffs (12_EXPLORATORY/one_game_183/fit_nfl.py). The board's own follow is against the LEAGUE level
# (player shares are over the league team-game mean), so it is taken out first. Only the three stats whose held-out error fell against it.
TEAM_FOLLOW_SWITCH, TEAM_FOLLOW_VERSION = "PM_NFL_TEAM_FOLLOW", "nfl_team_follow_v1"
TEAM_FOLLOW = {"RSHYDS": (0.35, 0.53), "PASSYDS": (0.35, 0.25), "PASSTDS": (0.65, 1.08)}       # stat: (measured, what the board does)
LEAGUE_POINTS = 23.07                                                                           # mean implied team points, 2018-22
USUAL_MIN_GAMES = 4


def team_follow_on() -> bool:
    return os.environ.get(TEAM_FOLLOW_SWITCH, "").strip().lower() in ("1", "true", "on", "yes")


def usual_points(games, home: str, away: str, season: int, week: int) -> Optional[tuple]:
    """(home, away) mean closing implied points this season before ``week`` from the nflverse schedule frame; None under four games."""
    d = games[(games["season"] == season) & (games["week"] < week)].dropna(subset=["spread_line", "total_line", "home_score"])
    out = []
    for team in (home, away):
        h, a = d[d["home_team"] == team], d[d["away_team"] == team]
        pts = list(h["total_line"] / 2 + h["spread_line"] / 2) + list(a["total_line"] / 2 - a["spread_line"] / 2)
        if len(pts) < USUAL_MIN_GAMES:
            return None
        out.append(float(np.mean(pts)))
    return tuple(out)


def team_follow(draws, line: float, total: float, usual: Optional[tuple]):
    """``draws`` with RSHYDS / PASSYDS / PASSTDS (and RRYDS through the rushing part) moved to the measured follow. Off or no usual = as is.
    Receivers and touchdown scorers are not touched: no held-out gain."""
    if not team_follow_on() or usual is None:
        return draws
    rng = np.random.default_rng(draws.seed)
    exp = {"home": total / 2 + line / 2, "away": total / 2 - line / 2}
    was = {"home": usual[0], "away": usual[1]}
    k = {(s, st): float(np.clip(exp[s] / was[s], 0.6, 1.6) ** b / np.clip(exp[s] / LEAGUE_POINTS, 0.5, 1.8) ** e)
         for s in exp for st, (b, e) in TEAM_FOLLOW.items()}
    players = dict(draws.players)
    for (side, pid, stat), x in draws.players.items():
        if stat not in TEAM_FOLLOW:
            continue
        f = k[(side, stat)]
        if stat == "PASSTDS":
            y = rng.binomial(x, f) if f < 1 else x + rng.poisson(x * (f - 1))
        else:
            y = np.rint(x * f)
        players[(side, pid, stat)] = y.astype(x.dtype)
        if stat == "RSHYDS" and (side, pid, "RRYDS") in players:
            rr = draws.players[(side, pid, "RRYDS")]
            players[(side, pid, "RRYDS")] = (rr - x + y).astype(rr.dtype)
    said = ";".join(f"{s}:{st}={v:.3f}" for (s, st), v in sorted(k.items()))
    return replace(draws, players=players, inputs_stamp={**draws.inputs_stamp, "team_follow": f"{TEAM_FOLLOW_VERSION};{said}"})


ROSTER_CHUNKS = 16


def roster_asof(layer: "PL.PlayerLayer", week_stats, season: int, week: int) -> "PL.Roster":
    """Roster from player-weeks strictly before (season, week): the rates a pre-game price may use. ``week_stats`` = load_week_stats()."""
    d = week_stats[(week_stats["season"] < season) | ((week_stats["season"] == season) & (week_stats["week"] < week))]
    # W168.1: built in chunks of players. A player's rates use only that player's own rows, so the result is the same, and the peak over the
    # loaded week stats falls from ~180 MB to ~5 MB (the box has 961 MB; 153k rows were copied twice with 54 columns).
    part = pd.factorize(d["player_id"])[0] % ROSTER_CHUNKS
    out = None
    for i in range(ROSTER_CHUNKS):
        rows = d[part == i]
        if not len(rows):
            continue
        r = PL.Roster(layer, rows)
        if out is None:
            out = r
            continue
        for key, recs in r.by_key.items():
            out.by_key.setdefault(key, []).extend(recs)
        out.now_idx = max(out.now_idx, r.now_idx)
    return out if out is not None else PL.Roster(layer, d)
