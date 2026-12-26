"""Players follow the game their own engine expects (GG-2192; operator 2026-12-25: "we CAN'T EVEN COMPOUND OUR DEVELOPMENTS AT THE FOUNDATION").

Before this, ``joint.simulate_team`` gave every extra expected team point to the bench bucket, so a better pace, injury or season term moved the game
line and no player. Now a player's mean tonight = his own mean * (the engine's team points tonight / his team's average so far) ** b, one b per stat.

b fitted on 2022-24, read on 25,379 player games of 2024-26 (12_EXPLORATORY/connection_182/fit_follow.py): squared error falls for all four stats
(points -0.135 [-0.177, -0.094]); in the fastest fifth of games points went from 4.9% too low to 2.2%, assists 6.6% to 3.6%.
Those newer seasons want a larger b (points 0.80, assists 1.10); the fitted ones are kept until a refit is judged on games neither has seen.

Applies to: the shared NBA game (shadow and challenger rows). A side with fewer than MIN_GAMES this season is left alone."""
from __future__ import annotations

from dataclasses import replace
from typing import Mapping, Optional

VERSION = "follow_game_v1"
B = {"points": 0.45, "rebounds": 0.20, "assists": 0.50, "threes": 0.65}
MIN_GAMES = 10
CAP = (0.85, 1.15)          # the ratio's sd over 9,710 team-games is 0.037: beyond 4 sd is a bad input, not a fast game


def ratio(expected: float, usual: Optional[float]) -> float:
    if not usual or not usual > 0:
        return 1.0
    return min(max(float(expected) / float(usual), CAP[0]), CAP[1])


def follow(roster, expected: float, usual: Optional[float]):
    """The roster with each player's mean moved to the game's level. Unchanged when the team's usual scoring is unknown."""
    r = ratio(expected, usual)
    return roster if r == 1.0 else replace(roster, mu={s: [float(x) * r ** B.get(s, 0.0) for x in v] for s, v in roster.mu.items()})


def usual_points(tg, team_id, season: int, cut) -> Optional[float]:
    """The team's mean points in games finished before ``cut`` this season, or None under MIN_GAMES."""
    from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import COMPLETION_BUFFER
    d = tg[(tg["team_id"] == team_id) & (tg["season"] == season) & (tg["tip_latest"] + COMPLETION_BUFFER <= cut)]
    return float(d["pts"].mean()) if len(d) >= MIN_GAMES else None


def usual_from(source, game, as_of) -> Optional[tuple]:
    """(home, away) usual points from the box source's own team-game table, kept on the late-pass record too. None for a source without one."""
    import pandas as pd
    from prediction_market_bot.nba_engine import live as L
    if not hasattr(source, "_load"):
        return None
    c = source._load()
    if "tg" not in c or "pts" not in getattr(c["tg"], "columns", ()):
        return None
    got = tuple(usual_points(c["tg"], c["ids"].get(t), L.SEASON, pd.Timestamp(as_of)) for t in (game.home, game.away))
    rec: Optional[Mapping] = getattr(source, "late", {}).get(game.game_key)
    if rec is not None:
        rec["usual_pts"] = list(got)
    return got
