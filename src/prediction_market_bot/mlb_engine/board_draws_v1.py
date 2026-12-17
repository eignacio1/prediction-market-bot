"""MLB engine -> one ``GameDraws`` per game (W160.3, DEPTH D4 / D6, BREADTH B4).

Applies: the 9-inning plate-appearance simulation (`sim.simulate`, driven by `pa_model.game_inputs`) emitted in the frozen
W160 draw spec (COMMON_RULES_W160): ``home`` / ``away`` final runs as the market settles them (extra innings played, one-run
coin flip after 15), ``periods`` {"F5": (home, away)} the score after five innings (that is the first-five-innings market;
innings 1 and 9 are not carried), and ``players`` keyed (side, player_id, stat) on the SAME draw index as the scores, so every
cross-family dependence (a team total with a batter's total bases) is an output of the draws, never an input.
  batter stats  : "hits", "total_bases", "home_runs", "rbis", "batter_strikeouts"   key (side, batter_id, stat)
  starter stats : "strikeouts" (by the opposing lineup while he pitches)           key (side, starter_id, "strikeouts")
`side` is the batter's / pitcher's own team ('home' | 'away'); ids are the MLBAM id as a string (a Kalshi player code needs a name
table nobody has built for MLB yet). Stat names are ``board_draws.legs.STATS``. Built by ``board_draws.adapters.from_mlb`` (W161.1: the
one adapter, the one ``GameDraws``; this module no longer defines a draw type). Every ``inputs_stamp`` entry is "source @ timestamp".
Does not apply: any market the draws do not carry (innings other than F5; pitcher outs / hits allowed; pinch hitters), the
Kalshi series names for these stats (160.1's survey owns them, not verified here), and a PIT lineup when the caller passes
``lineup_source="as_played"`` (the backtest hands in the as-played nine and the as-played starters: a stated, small leak that a
posted-lineup feed, which does not exist yet, would remove). Kelly 0; nothing here places an order.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Dict, Optional

import numpy as np

from prediction_market_bot.board_draws.adapters import MLB_BATTER_STATS, from_mlb
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.mlb_engine import pa_model as M
from prediction_market_bot.mlb_engine.sim import simulate

MODEL_ID = "mlb_engine_board_draws_v1"
SPORT = "mlb"
PLAYER_STATS = tuple(MLB_BATTER_STATS.values())


def _utc(x) -> datetime:
    if isinstance(x, datetime):
        return x if x.tzinfo else x.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(str(x).replace("Z", "+00:00")).astimezone(timezone.utc)


def _iso(x) -> str:
    return _utc(x).strftime("%Y-%m-%dT%H:%M:%SZ")


def emit_game_draws(inputs: Dict[str, np.ndarray], i: int, *, n: int, seed: int, as_of, features_as_of,
                    lineup_source: str = "as_played", history_through: Optional[str] = None,
                    league_source: str = "unnamed_league_fit", game_id: Optional[str] = None) -> GameDraws:
    """One ``GameDraws`` for game ``i`` of ``pa_model.game_inputs`` output.

    ``features_as_of`` is the UTC time the last result folded into the PA history became final; it must not be after ``as_of``
    (the point-in-time assertion). ``history_through`` is the last game date the PA counts include (stamped). Park is read from
    ``inputs["park_factor"]`` when `game_inputs` was given a `ParkHistory`; the stamp says so either way. Same inputs, seed -> same draws."""
    if _utc(features_as_of) > _utc(as_of):
        raise ValueError(f"features_as_of {_iso(features_as_of)} is after as_of {_iso(as_of)}: not point-in-time")
    pk = int(inputs["game_pk"][i])
    d = simulate(inputs["P"][i], inputs["bf_mean"][i], int(n), int(seed))
    codes = {side: [str(int(inputs["batter_id"][i, s, slot])) for slot in range(9)] for s, side in ((0, "away"), (1, "home"))}
    # the home starter pitches against the AWAY batters (sim side 0), and the reverse
    starters = {pit_side: (str(int(inputs["starter_id"][i, bat_s])) if int(inputs["starter_id"][i, bat_s]) else None)
                for pit_side, bat_s in (("home", 0), ("away", 1))}
    pf = inputs.get("park_factor")
    ts = _iso(features_as_of)
    stamp = {
        "pa_history": f"mlb_store raw Statcast PA, strictly before game date (pa_model.PAHistory) @ {ts}"
                      + (f" (through game date {history_through})" if history_through else ""),
        "league_rates": f"{league_source} @ frozen on the training window (Hard Rule 4)",
        "lineup": f"{lineup_source} @ " + ("backtest hands in the played nine and starters (known small leak)" if lineup_source == "as_played"
                                           else "posted lineup"),
        "park": (f"pa_model.ParkHistory home/road PA-class ratio, strictly before date @ k_park={M.K_PARK} home_team={inputs['home_team'][i]} "
                 f"factor={[round(float(x), 6) for x in pf[i]]}" if pf is not None else "none @ park not applied"),
        "sim": f"mlb_engine.sim.simulate @ n={int(n)} seed={int(seed)}; extra innings played, automatic runner on 2nd from the 10th, "
               "coin-flip run after 15 (home ML + away ML = 1)",
        "periods": "F5 @ score after both halves of the 5th; no game ends before the 9th",
    }
    return from_mlb(d, lineup_codes=codes, starter_codes=starters, seed=int(seed), model_id=MODEL_ID,
                    game_id=str(game_id if game_id is not None else pk), as_of=_iso(as_of), inputs_stamp=stamp)
