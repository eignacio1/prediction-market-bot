"""W186.3: how far recent form may move a player's mean depends on how settled he is. Behind PM_NBA_SETTLED_FORM (default OFF),
on top of PM_NBA_TRIES. Declared in 12_EXPLORATORY/nba_form_186/SPEC.md.

A settled player (eight games, usage 24+ and 24+ minutes over his last ten): a downward move in what he has tried counts for
nothing, and expected minutes below his season's go three quarters of the way back up. Upward moves and every other player are
unchanged. With the switch on the board's shared game also centres its blowout trim, so the game and the prop use one set of
minutes. Pure apart from the environment."""
from __future__ import annotations

import os

from . import props_v2 as V
from . import shot_volume as SHOTS

SWITCH = "PM_NBA_SETTLED_FORM"
VERSION = "settled_form_v1"
BACK = 0.75                 # share of the way from tonight's expected minutes back up to the season's
GAMES = 8


def enabled() -> bool:
    return SHOTS.enabled() and os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def settled(season: "SHOTS.Season", player: str) -> bool:
    rows = season.rows.get(player, [])
    if len(rows) < GAMES:
        return False
    used = [(r["min"], r["use"], r["tm"], r["tu"]) for r in rows if r.get("use") is not None and r.get("tu") is not None]
    return V.is_star(V.usage(used))


def minutes(season: "SHOTS.Season", player: str, expected: float) -> float:
    """``expected`` for anyone not settled."""
    if not settled(season, player):
        return expected
    rows = season.rows[player]
    return expected + BACK * max(sum(r["min"] for r in rows) / len(rows) - expected, 0.0)
