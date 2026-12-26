"""Players follow the game their own engine expects (GG-2192; operator 2026-12-25: "we CAN'T EVEN COMPOUND OUR DEVELOPMENTS AT THE FOUNDATION").

Before this, ``joint.simulate_team`` gave every extra expected team point to the bench bucket, so a better pace, injury or season term moved the game
line and no player. Now a player's mean tonight = his own mean * (the engine's team points tonight / his team's average so far) ** b, one b per stat.

b fitted on 2022-24, read on 25,379 player games of 2024-26 (12_EXPLORATORY/connection_182/fit_follow.py): squared error falls for all four stats
(points -0.135 [-0.177, -0.094]); in the fastest fifth of games points went from 4.9% too low to 2.2%, assists 6.6% to 3.6%.
Those newer seasons want a larger b (points 0.80, assists 1.10); the fitted ones are kept until a refit is judged on games neither has seen.

Applies to: the shared NBA game (shadow and challenger rows). A side with fewer than MIN_GAMES this season is left alone."""
from __future__ import annotations

import os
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


# W183.1, PM_NBA_PACE_FOLLOW (default OFF): points and rebounds follow the game's possessions and its points per possession apart, in
# place of the one points ratio (never on top of it). (b on possessions, b on points per possession), fitted on 2022-24, read on 2024-26
# (12_EXPLORATORY/one_game_183/fit_nba.py). Assists and threes got no better that way and keep B. Needs PM_NBA_TOTAL_V2 for possessions.
PACE_SWITCH = "PM_NBA_PACE_FOLLOW"
PACE_VERSION = "follow_game_pace_v2"
B_PACE = {"points": (1.10, 0.20), "rebounds": (1.10, -0.10)}


def pace_on() -> bool:
    return os.environ.get(PACE_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def pace_from(source, game) -> Optional[tuple]:
    """(game possessions per 48, home usual, away usual) saved by the box source with the new total; None with the switch off."""
    if not pace_on():
        return None
    got = (getattr(source, "late", {}).get(game.game_key) or {}).get("follow_pace")
    return tuple(got) if got else None


def follow(roster, expected: float, usual: Optional[float], pace: Optional[tuple] = None):
    """The roster with each player's mean moved to the game's level. Unchanged when the team's usual scoring is unknown."""
    r = ratio(expected, usual)
    k = {s: r ** B.get(s, 0.0) for s in roster.mu}
    if pace is not None and usual and pace[1]:                       # pace = (tonight's possessions, this team's usual)
        rp, re_ = ratio(pace[0], pace[1]), ratio(expected / pace[0], usual / pace[1])
        k.update({s: rp ** a * re_ ** b for s, (a, b) in B_PACE.items() if s in k})
    if all(v == 1.0 for v in k.values()):
        return roster
    return replace(roster, mu={s: [float(x) * k[s] for x in v] for s, v in roster.mu.items()})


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
