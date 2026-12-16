"""W159.3: the point-in-time NBA referee crew for a shadow row, from Muse's vendored ``refs-<day>.jsonl`` (built OFF, not wired).

Caller this serves: ``decision_trees/filter_supply._default_depth_inputs`` -> ``nba_depth_adapter(crew=, refs_snap_at=)`` ->
``filters/nba_depth.depth_filters`` -> ``nba_depth.ref_leaf`` (S5 ``ref_crew@total``, logged-only; ``DEPTH_SPLIT_LOGGED``). Today that
function passes only ``rotation_out``, so S5 is ``unknown`` on every row (GG-2070). The wire is one line, in a file this block does not own::

    out.update(nba_refs.depth_inputs_for_row(row))

Switches (all default OFF; nothing here is on): ``PM_MUSE_SNAPSHOT_VENDOR=on`` AND ``PM_MUSE_SNAPSHOT_FAMILIES`` containing ``nba:refs``
AND the vendored directory present with a verifying manifest (``snapshots.vendored_dir("nba", kind="refs")``). Any miss returns ``{}``:
the leaf stays ``unknown``, nothing is imputed.

Point in time: the latest snapshot of the game whose ``snapshot_at_utc`` is at or before the row's ``ts_utc``; a later snapshot is never
read, so ``nba_depth.ref_leaf`` cannot raise its PIT error. A crew with a ``TBA`` / empty slot is returned as the names that are present
(``ref_leaf`` itself needs >= 2 of them in the prior-season register).
Memory: one day file is parsed at a time (<= 4 cached, each <= 1 MB by the vendoring cap; real files are ~5 KB): well under 1 MB resident.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Optional

from prediction_market_bot.archive_intake import snapshots as sn

# Muse writes full team names; Kalshi event tickers carry the 3-letter code (nba_ingest.KALSHI_TEAMS).
TEAM_CODE = {
    "Atlanta Hawks": "ATL", "Boston Celtics": "BOS", "Brooklyn Nets": "BKN", "Charlotte Hornets": "CHA", "Chicago Bulls": "CHI",
    "Cleveland Cavaliers": "CLE", "Dallas Mavericks": "DAL", "Denver Nuggets": "DEN", "Detroit Pistons": "DET",
    "Golden State Warriors": "GSW", "Houston Rockets": "HOU", "Indiana Pacers": "IND", "LA Clippers": "LAC",
    "Los Angeles Clippers": "LAC", "Los Angeles Lakers": "LAL", "Memphis Grizzlies": "MEM", "Miami Heat": "MIA",
    "Milwaukee Bucks": "MIL", "Minnesota Timberwolves": "MIN", "New Orleans Pelicans": "NOP", "New York Knicks": "NYK",
    "Oklahoma City Thunder": "OKC", "Orlando Magic": "ORL", "Philadelphia 76ers": "PHI", "Phoenix Suns": "PHX",
    "Portland Trail Blazers": "POR", "Sacramento Kings": "SAC", "San Antonio Spurs": "SAS", "Toronto Raptors": "TOR",
    "Utah Jazz": "UTA", "Washington Wizards": "WAS",
}
CREW_FIELDS = ("crew_chief", "referee", "umpire")
_BLANK = {"", "tba", "tbd", "n/a", "none", "null"}


def _utc(s) -> Optional[datetime]:
    if not s:
        return None
    try:
        d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return d.astimezone(timezone.utc) if d.tzinfo else d.replace(tzinfo=timezone.utc)


@lru_cache(maxsize=4)
def _day_rows(path: str, mtime_ns: int) -> tuple:
    """Parsed rows of one refs file (a malformed line is skipped, never guessed). ``mtime_ns`` keys the cache so a re-vendored file is re-read."""
    out = []
    with open(path, "r", encoding="utf-8") as fh:  # ledger-read-ok: repo-tracked vendored snapshot, capped at 1 MB by snapshots.MAX_FILE_BYTES
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError:
                continue
    return tuple(out)


def _game_key(event_ticker: str):
    """(away, home, 'YYYY-MM-DD') of an NBA event ticker (game or player-prop series), else None."""
    from prediction_market_bot.decision_trees.filter_supply import nba_game_teams
    from prediction_market_bot.pregame_shadow.nba_forecaster import _MON

    ah = nba_game_teams(event_ticker or "")
    if ah is None:
        return None
    import re

    m = re.search(r"-(\d{2})([A-Z]{3})(\d{2})[A-Z]{6}$", event_ticker or "")
    if not m or m.group(2) not in _MON:
        return None
    return ah[0], ah[1], f"20{m.group(1)}-{_MON[m.group(2)]:02d}-{m.group(3)}"


def crew_for_row(row: dict, directory: Optional[Path] = None) -> Optional[tuple]:
    """``(crew names, snapshot_at_utc)`` for an NBA row, or None (off, no file for that day, game not listed, nothing stamped at or
    before the row, or fewer than 2 named officials). ``directory`` is for tests; production resolves it through the switch."""
    d = Path(directory) if directory else sn.vendored_dir("nba", kind="refs")
    ts = _utc(row.get("ts_utc"))
    key = _game_key(str(row.get("event_ticker") or ""))
    if d is None or ts is None or key is None:
        return None
    away, home, day = key
    f = d / f"refs-{day}.jsonl"
    if not f.is_file():
        return None
    best = None
    for r in _day_rows(str(f), f.stat().st_mtime_ns):
        if TEAM_CODE.get(r.get("away_team")) != away or TEAM_CODE.get(r.get("home_team")) != home:
            continue
        at = _utc(r.get("snapshot_at_utc"))
        if at is None or at > ts:
            continue
        crew = [str(r[k]).strip() for k in CREW_FIELDS if r.get(k) and str(r[k]).strip().lower() not in _BLANK]
        if len(crew) >= 2 and (best is None or at > best[0]):
            best = (at, crew, r["snapshot_at_utc"])
    return (best[1], best[2]) if best else None


def depth_inputs_for_row(row: dict, directory: Optional[Path] = None) -> dict:
    """The kwargs ``nba_depth_adapter`` takes for S5: ``{"crew": [...], "refs_snap_at": "..."}``, or ``{}`` (leaf stays ``unknown``)."""
    got = crew_for_row(row, directory)
    return {"crew": got[0], "refs_snap_at": got[1]} if got else {}
