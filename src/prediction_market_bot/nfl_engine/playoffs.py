"""W186.1 (GG-2184): one switch for every live football input that used to keep regular-season games only.

``PM_NFL_PLAYOFF_INPUTS`` (default OFF): ON, the matchup book, the player rates and the pre-kickoff capture also take the Wild Card, Divisional,
Championship and Super Bowl games from season ``FROM_SEASON`` on. Earlier playoffs stay out, so turning it on moves no price before the first
playoff game of 2026 is played (the books were fitted and have priced without them). OFF is what ran before. Training fits and player-attribute
builds are not routed through here."""
from __future__ import annotations

import os

FLAG = "PM_NFL_PLAYOFF_INPUTS"
FROM_SEASON = 2026
PLAYOFF_GAME_TYPES = ("WC", "DIV", "CON", "SB")


def on() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "on", "true")


def keep(frame, column: str, playoff_values: tuple):
    """Row mask: regular season, plus (switch ON) ``playoff_values`` of ``column`` from FROM_SEASON on."""
    regular = frame[column] == "REG"
    if not on():
        return regular
    return regular | (frame[column].isin(playoff_values) & (frame["season"] >= FROM_SEASON))


def season_type_rows(frame):
    """nflverse play-by-play and player weeks (``season_type`` REG / POST)."""
    return keep(frame, "season_type", ("POST",))


def schedule_rows(frame):
    """nflverse schedule (``game_type`` REG / WC / DIV / CON / SB)."""
    return keep(frame, "game_type", PLAYOFF_GAME_TYPES)
