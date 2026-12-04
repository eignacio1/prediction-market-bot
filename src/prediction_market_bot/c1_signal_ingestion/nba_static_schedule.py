"""Vendored NBA regular-season tip times (W139.1 / GG-2033): the fallback for ``tips.json`` while ESPN 403s the box.

The 2026-27 schedule is fixed in advance, so tip times for upcoming games are a file in the repo, not a live fetch. The file
``data/reference/nba_schedule_2026_27.json`` is built once, by hand, by ``scripts/vendor_nba_schedule.py`` from the
sportsdataverse-data GitHub release (MIT; the same release feed ``nba_current_season`` already reads on the box). Nothing here
touches the network and no ESPN host is called.

Point in time: every entry carries the moment it became known. The base schedule is known from ``snapshot_utc``; a later
reschedule goes into ``amendments`` with its own ``known_at`` and applies only from that moment. ``tips_for(now)`` never
returns a tip, or a tip change, that was not yet known at ``now``.

Keys match ``tips.json``: ``"<ET date>|<code>|<code>"`` with the two Kalshi team codes sorted.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code

SOURCE_LABEL = "static_schedule_snapshot"
DEFAULT_PATH = Path(__file__).resolve().parents[3] / "data" / "reference" / "nba_schedule_2026_27.json"


def _utc(s: str) -> datetime:
    t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def game_key(date_et: str, home: str, away: str) -> str:
    """``tips.json`` key from ESPN-style team abbreviations (mapped to Kalshi codes, sorted)."""
    return date_et + "|" + "|".join(sorted((kalshi_code(home), kalshi_code(away))))


def load(path: Optional[Path] = None) -> dict:
    return json.loads(Path(path or DEFAULT_PATH).read_text())  # ledger-read-ok: vendored schedule data/reference/nba_schedule_2026_27.json, committed to git (58 kB)


def tips_for(now: datetime, since_et: str, until_et: str, path: Optional[Path] = None, data: Optional[dict] = None) -> dict:
    """{tips.json key: ISO UTC tip} for games whose ET date is in [since_et, until_et], as known at ``now``.

    A missing file returns {} (the caller logs it): a fallback that is not there must not break the primary path."""
    try:
        d = data if data is not None else load(path)
    except (OSError, ValueError):
        return {}
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    out: dict[str, tuple[datetime, str]] = {}
    if _utc(d["snapshot_utc"]) <= now:
        for date_et, home, away, tip in d["games"]:
            if since_et <= date_et <= until_et:
                out[game_key(date_et, home, away)] = (_utc(tip), tip)
    # amendments: newest known_at (<= now) wins per game; one that moves a game to another ET day also needs the old key dropped
    for a in sorted(d.get("amendments", []), key=lambda r: r["known_at"]):
        if _utc(a["known_at"]) > now:
            continue
        old = game_key(a["old_date_et"] if a.get("old_date_et") else a["date_et"], a["home"], a["away"])
        out.pop(old, None)
        if a.get("tip_utc") and since_et <= a["date_et"] <= until_et:
            out[game_key(a["date_et"], a["home"], a["away"])] = (_utc(a["tip_utc"]), a["tip_utc"])
    return {k: iso for k, (_, iso) in out.items()}


def coverage(path: Optional[Path] = None) -> dict:
    """What the file holds: snapshot time, first / last ET date, game count, amendment count (for the inventory read)."""
    try:
        d = load(path)
    except (OSError, ValueError):
        return {"present": False}
    dates = [g[0] for g in d["games"]]
    return {"present": True, "snapshot_utc": d["snapshot_utc"], "games": len(dates), "first": min(dates), "last": max(dates),
            "amendments": len(d.get("amendments", []))}


def et_date_of(tip_utc: datetime) -> str:
    """ET calendar date of an instant (the date ESPN and the Kalshi event ticker use). Fixed-offset free: uses zoneinfo."""
    from zoneinfo import ZoneInfo
    return tip_utc.astimezone(ZoneInfo("America/New_York")).date().isoformat()


def window(now: datetime, days_ahead: int = 2) -> tuple[str, str]:
    """(today ET, today ET + days_ahead) as ET date strings; the same window ``refresh`` writes tips for."""
    t = (now - timedelta(hours=5)).date()          # ``refresh``'s own "today" (UTC-5), kept identical on purpose
    return t.isoformat(), (t + timedelta(days=days_ahead)).isoformat()
