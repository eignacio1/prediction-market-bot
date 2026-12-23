"""Sport adapters: an engine's own output -> ``GameDraws`` (contract.py). NBA and MLB here; NFL's comes from W160.5, NHL's from W160.4.

An adapter only RENAMES and RE-KEYS: it never re-simulates, re-seeds or changes a number, so a price read through the board equals the
price the engine's own module reads from the same arrays (the golden tests).
"""
from __future__ import annotations

from typing import Callable, Mapping, Optional, Sequence

import numpy as np

from prediction_market_bot.board_draws.contract import GameDraws


def from_nba(home_pts, away_pts, rosters: Mapping[str, tuple], *, seed: Optional[int] = None, model_id: str = "nba_engine_v2+joint",
             game_id: str = "", as_of: str = "", inputs_stamp: Optional[Mapping[str, str]] = None,
             player_code: Optional[Callable[[str], str]] = None, periods: Optional[Mapping[str, tuple]] = None) -> GameDraws:
    """``rosters`` = {"home": (names, JointDraws), "away": (names, JointDraws)} from ``nba_engine.joint.simulate_team`` (``names`` in the
    order of the JointDraws' player axis). ``player_code`` maps a roster name to Kalshi's ``<INITIAL><SURNAME>`` (default: the one
    ``scripts/nba_combo_shadow.py`` uses). Team scores are whatever the caller passes: ``engine_v2.simulate``'s own draws still carry ties (GG-2083: it adds the
    +1 to home only on half of them), so the adapter does NOT settle them. ``nba_engine.board_draws_nba`` settles by overtime before it calls
    this; ``scripts/nba_combo_shadow.py`` passes the raw v2 draws and keeps the leak (v2 is pinned by EXP-047)."""
    if player_code is None:
        from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname

        def player_code(name: str) -> str:
            return _initial(name) + _norm_surname(name)
    players = {}
    for side, (names, jd) in rosters.items():
        for stat, arr in jd.stat.items():
            for i, name in enumerate(names):
                players[(side, player_code(name), stat)] = arr[:, i]
    return GameDraws(np.asarray(home_pts), np.asarray(away_pts), players, periods, seed, model_id, "nba", game_id, as_of,
                     dict(inputs_stamp or {}))


# sim output key -> canonical stat (legs.STATS). Batter strikeouts have no Kalshi series, so that stat is named but never matched by a leg.
MLB_BATTER_STATS = {"hits": "hits", "tb": "total_bases", "hrs": "home_runs", "rbi": "rbis", "ks": "batter_strikeouts"}


def from_mlb(draws: Mapping[str, np.ndarray], *, lineup_codes: Optional[Mapping[str, Sequence[str]]] = None, seed: Optional[int] = None,
             model_id: str = "mlb_engine_sim", game_id: str = "", as_of: str = "",
             inputs_stamp: Optional[Mapping[str, str]] = None,
             starter_codes: Optional[Mapping[str, Optional[str]]] = None) -> GameDraws:
    """``draws`` = the dict ``mlb_engine.sim.simulate`` returns (``home_runs``, ``away_runs``, ``hits`` (n, 2, 9) with side index 0 = away).
    ``lineup_codes`` = {"home": [9 player ids in batting order], "away": [...]}: Kalshi codes when known, else any stable id (the MLB
    emitter passes the MLBAM id as a string); without it a batter is ``slotN`` (1-9). Ties are resolved inside the sim (extra innings
    played, a coin flip worth one run after 15 innings), so ``home != away`` on every draw and home ML + away ML = 1 exactly.

    When the sim dict also carries them (W160.3) the adapter keeps, on the same draw index: ``tb`` / ``hrs`` / ``rbi`` / ``ks`` per batter
    (``total_bases`` / ``home_runs`` / ``rbis`` / ``batter_strikeouts``), ``starter_ks`` as the starting pitcher's ``strikeouts`` (needs
    ``starter_codes`` = {"home": id, "away": id}; a falsy id is skipped; the home starter faces the AWAY batters, sim side 0), and
    ``runs_f5`` as the ``F5`` period (sim side 0 = away, 1 = home). Absent keys add nothing, so a dict with only ``hits`` is unchanged.
    The sim keeps no per-inning line beyond the fifth, so ``F3`` / ``F7`` stay ``period_not_in_draws``."""
    players = {}
    for si, side in ((0, "away"), (1, "home")):
        codes = (lineup_codes or {}).get(side) or [f"slot{k}" for k in range(1, 10)]
        for key, stat in MLB_BATTER_STATS.items():
            if key not in draws:
                continue
            arr = np.asarray(draws[key])
            for slot in range(9):
                players[(side, codes[slot], stat)] = arr[:, si, slot]
    if "starter_ks" in draws:
        ks = np.asarray(draws["starter_ks"])
        for pit_side, bat_s in (("home", 0), ("away", 1)):
            sid = (starter_codes or {}).get(pit_side)
            if sid:
                players[(pit_side, sid, "strikeouts")] = ks[:, bat_s]
    periods = None
    if "runs_f5" in draws:
        f5 = np.asarray(draws["runs_f5"])
        periods = {"F5": (f5[:, 1], f5[:, 0])}
    return GameDraws(np.asarray(draws["home_runs"]), np.asarray(draws["away_runs"]), players, periods, seed, model_id, "mlb", game_id, as_of,
                     dict(inputs_stamp or {}))
