"""W151.4 (H-DEPTH-ARCH-2): NBA team shot-zone matchup split from Muse's archive, behind ``PM_NBA_ARCHIVE_ZONES`` (default OFF; built OFF).

Leaf ``zone_matchup@side`` = home offence's points per shot against the away defence's allowed zone FG% (own zone mix x opponent-allowed
FG% x zone points), minus the same for the away offence; cut at terciles frozen on the first half of the 2025-26 priced games
(12_EXPLORATORY/archive_nba_split/result.json). Leaves: home_edge / neutral / away_edge / unknown.
Point in time: a game in season Y-(Y+1) reads ONLY the (Y-1)-Y profile (prior completed season). The vendored table holds 2024-25, so
2025-26 games resolve and every 2026-27 game is ``unknown`` (no 2025-26 profile is vendored). Unknown is never scored. Never raises.
Data: qualitative_data/archive_vendor/nba/zone_table_2024-25.csv, derived from archive chunks C-5830..C-5859 at SHA 8d8d6152 (REPORTED).
"""
from __future__ import annotations

import csv
import datetime as dt
import os
from pathlib import Path
from typing import Optional

FLAG = "PM_NBA_ARCHIVE_ZONES"
UNKNOWN = "unknown"
ZONES = ("restricted_area", "in_the_paint_non_ra", "mid_range", "corner_3", "above_the_break_3")
PTS = dict(zip(ZONES, (2, 2, 2, 3, 3)))
CUTS = (-0.0159, 0.0096)  # frozen train terciles of the side differential (a test recomputes them from result.json)
TABLE = Path(__file__).resolve().parents[4] / "qualitative_data" / "archive_vendor" / "nba" / "zone_table_2024-25.csv"
_cache: dict = {}


def enabled() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def _profiles(path: Optional[Path] = None) -> dict:
    p = Path(path) if path else TABLE
    if p not in _cache:
        with p.open() as fh:
            _cache[p] = {(r["team"], r["season"]): {k: float(v) for k, v in r.items() if k not in ("team", "season")} for r in csv.DictReader(fh)}
    return _cache[p]


def prior_season_label(game_date) -> str:
    d = game_date if isinstance(game_date, dt.date) else dt.date.fromisoformat(str(game_date)[:10])
    y = d.year if d.month >= 10 else d.year - 1   # season starting year of this game
    return f"{y - 1}-{str(y)[2:]}"


def _pps(off: dict, dfn: dict) -> float:
    return sum(off[f"own_share_{z}"] * dfn[f"opp_fg_{z}"] * PTS[z] for z in ZONES)


def zone_filters(home: str, away: str, game_date, table: Optional[dict] = None) -> dict:
    """{'zone_matchup@side': leaf}. {} when the switch is OFF and no table is passed; never raises."""
    if table is None and not enabled():
        return {}
    try:
        t = table if table is not None else _profiles()
        s = prior_season_label(game_date)
        h, a = t.get((home, s)), t.get((away, s))
        if h is None or a is None:
            return {"zone_matchup@side": UNKNOWN}
        d = _pps(h, a) - _pps(a, h)
        return {"zone_matchup@side": "away_edge" if d < CUTS[0] else "home_edge" if d > CUTS[1] else "neutral"}
    except Exception:  # noqa: BLE001 - a candidate leaf never blocks a row
        return {"zone_matchup@side": UNKNOWN}
