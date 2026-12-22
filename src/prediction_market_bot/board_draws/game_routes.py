"""W167.4 — the frozen route table (sport, game family) -> what prices the family's ladder: the anchored engine, the anchored generic, or the market's own mid.

Why. 166.1 gave the player props a measured route table (``prop_shapes.ROUTES``); the game families (spread / puck line, total, moneyline, team total) ran
"engine everywhere" by default. This table replaces that default with a measurement. "Does not beat the market" is a routing result: it says which price the
leaf gets. Nothing consumes this table yet (167.1 takes its families from it). Challenger only: no orders, Kelly 0. No fee, spread or fill is applied.

Columns behind each row (``12_EXPLORATORY/board_anchor/``, ``acceptance.py``, ``run_w167_4.sh``; write-up RESULT_W167_4.md):
  e  the engine's draws anchored to the main rungs' mids      g  the generic stand-in draws anchored the same way      m  the rung's mid at the same horizon
``e_minus_g`` / ``e_minus_m`` / ``g_minus_m`` are log loss differences as (mean, lo, hi), 90% game-clustered bootstrap; negative = the first column is better.

CLASSIFY RULE (``classify``; 166.1's: routed only where an interval clears, or the market-matching generic on >= 100 held-out games).
  engine  routed       e clears g or m, and neither clears e.
  generic routed       g clears e and is not itself behind the mid.
  market               g is behind the mid (interval off zero). routed when the mid also clears e, else provisional.
  generic              otherwise (nothing separates them): routed on >= 100 games, else provisional.
"""
from __future__ import annotations

import hashlib
import json
from typing import Dict, Sequence

ROUTE_NAMES = ("engine", "generic", "market")
STATUSES = ("routed", "provisional", "unmeasured")
FAMILIES = ("spread", "total", "moneyline", "team_total")          # "spread" is the NHL puck line
SPORTS = ("nfl", "nba", "nhl")
RESULT_FAMILY = {"spread": "spread", "total": "total", "moneyline": "ml", "team_total": "team_total"}   # family -> the stored table's key
MARKET_MATCH_GAMES = 100
SOURCE = "12_EXPLORATORY/board_anchor/result_w167_4_{sport}.json"
DEFAULT_ROUTE = "generic"


def classify(e_minus_g: Sequence[float], e_minus_m: Sequence[float], g_minus_m: Sequence[float], games: int) -> tuple:
    """(route, status) from three (mean, lo, hi) log loss differences. An interval clears when it lies wholly on one side of zero."""
    eg_lo, eg_hi = e_minus_g[1], e_minus_g[2]
    em_lo, em_hi = e_minus_m[1], e_minus_m[2]
    gm_lo = g_minus_m[1]
    if (eg_hi < 0 or em_hi < 0) and not em_lo > 0 and not eg_lo > 0:
        return "engine", "routed"
    if eg_lo > 0 and not gm_lo > 0:
        return "generic", "routed"
    if gm_lo > 0:
        return "market", "routed" if em_lo > 0 else "provisional"
    return "generic", "routed" if games >= MARKET_MATCH_GAMES else "provisional"


def _row(route: str, status: str, games: int, rows: int, ll: tuple, eg: tuple, em: tuple, gm: tuple, routing: str) -> dict:
    return dict(route=route, status=status, evidence=dict(id="W167.4", games=games, rows=rows, logloss=dict(engine=ll[0], generic=ll[1], mid=ll[2])),
                e_minus_g=eg, e_minus_m=em, g_minus_m=gm, routing=routing)


# A row is never edited: a change means a new evidence id (the test pins the digest and re-derives every number from the stored result).
ROUTES: Dict[tuple, dict] = {
    # --- NFL: 71 games, 2026-09-10 .. 12-20 ------------------------------------------------------------------------------------------------------------
    ("nfl", "moneyline"): _row("engine", "routed", 71, 142, (.5752, .6042, .5576), (-.0290, -.0466, -.0117), (.0176, -.0013, .0376), (.0466, .0177, .0759),
                               "engine over the generic; still behind the mid on the point estimate, interval just spans zero"),
    ("nfl", "total"): _row("engine", "routed", 71, 1275, (.5157, .5487, .5155), (-.0330, -.0675, -.0003), (.0001, -.0082, .0088), (.0331, .0033, .0649),
                           "engine over the generic (margin is thin: upper bound -0.0003, Brier touches zero) and level with the mid"),
    ("nfl", "spread"): _row("market", "provisional", 65, 1598, (.4914, .5033, .4873), (-.0119, -.0254, .0002), (.0041, -.0019, .0100), (.0159, .0013, .0313),
                            "ride the market: the generic is behind the mid and the engine is not yet separated from either"),
    ("nfl", "team_total"): _row("generic", "provisional", 71, 1854, (.4195, .4294, .4184), (-.0098, -.0220, .0022), (.0011, -.0026, .0050), (.0110, -.0002, .0227),
                                "nothing separates; fewer than 100 games"),
    # --- NBA: 353 games, 2026-10-28 .. 12-20 -----------------------------------------------------------------------------------------------------------
    ("nba", "moneyline"): _row("generic", "routed", 353, 706, (.6149, .6238, .6131), (-.0089, -.0195, .0025), (.0018, -.0069, .0100), (.0108, -.0062, .0264),
                               "market-matching generic; nothing separates"),
    ("nba", "spread"): _row("generic", "routed", 301, 9507, (.4625, .4641, .4609), (-.0016, -.0093, .0057), (.0016, -.0016, .0049), (.0032, -.0042, .0112),
                            "market-matching generic; nothing separates"),
    ("nba", "total"): _row("generic", "routed", 353, 9884, (.4836, .4810, .4754), (.0026, -.0038, .0081), (.0082, .0028, .0137), (.0057, -.0019, .0136),
                           "market-matching generic; the mid is ahead of the engine"),
    ("nba", "team_total"): _row("generic", "routed", 353, 13408, (.4735, .4712, .4680), (.0023, -.0026, .0065), (.0055, .0021, .0090), (.0032, -.0020, .0090),
                                "market-matching generic; the mid is ahead of the engine"),
    # --- NHL: 381 games, 2026-10-28 .. 12-20 ('spread' = puck line) ------------------------------------------------------------------------------------
    ("nhl", "moneyline"): _row("engine", "routed", 381, 762, (.6548, .6656, .6516), (-.0108, -.0169, -.0047), (.0032, -.0041, .0107), (.0140, .0040, .0234),
                               "engine over the generic; level with the mid"),
    ("nhl", "spread"): _row("engine", "routed", 330, 990, (.4966, .5044, .4931), (-.0078, -.0124, -.0031), (.0035, -.0041, .0114), (.0113, .0032, .0197),
                            "engine over the generic; level with the mid"),
    ("nhl", "team_total"): _row("engine", "routed", 381, 3810, (.5105, .5129, .5112), (-.0024, -.0043, -.0006), (-.0008, -.0027, .0012), (.0016, -.0007, .0040),
                                "engine over the generic; level with the mid"),
    ("nhl", "total"): _row("generic", "routed", 381, 2983, (.4114, .4108, .4116), (.0006, -.0018, .0030), (-.0002, -.0024, .0018), (-.0008, -.0035, .0018),
                           "market-matching generic; engine, generic and mid are level"),
}


def route_for(sport: str, family: str) -> dict:
    """The row for (sport, family) as a copy; with no row, the flagged ``unmeasured`` default (generic at market level)."""
    r = ROUTES.get((sport, family))
    if r is not None:
        return {**r, "sport": sport, "family": family, "source": SOURCE.format(sport=sport)}
    return dict(route=DEFAULT_ROUTE, status="unmeasured", evidence=dict(id="unmeasured", games=0, rows=0, logloss=None), e_minus_g=None, e_minus_m=None,
                g_minus_m=None, routing="unmeasured: the generic at market level", source=None, sport=sport, family=family)


def table_digest() -> str:
    return hashlib.sha256(json.dumps({f"{k[0]}|{k[1]}": v for k, v in sorted(ROUTES.items())}, sort_keys=True, default=str).encode()).hexdigest()
