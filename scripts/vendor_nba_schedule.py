#!/usr/bin/env python3
"""W139.1 / GG-2033: build data/reference/nba_schedule_2026_27.json, the vendored NBA tip-time schedule. RUN BY HAND, NO CRON.

Source: the sportsdataverse-data GitHub release ``espn_nba_schedules/nba_schedule_2027.parquet`` (MIT licence, the same feed
``nba_current_season`` already reads on the box). It is a GitHub-hosted file: this script calls no ESPN or NBA host.
Regular-season rows only (season_type 2). Re-running keeps the existing ``amendments`` and never lowers ``snapshot_utc``.
A reschedule is recorded as an amendment with its own ``known_at``; see ``nba_static_schedule``.

  python3 scripts/vendor_nba_schedule.py --parquet <downloaded file> --upstream-updated 2026-12-02T13:02:45Z
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion.nba_static_schedule import DEFAULT_PATH, et_date_of, game_key  # noqa: E402

URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_nba_schedules/nba_schedule_2027.parquet"


def build(rows: list[dict], snapshot_utc: str, upstream_updated: str, sha256: str, amendments: list) -> dict:
    """rows: dicts with date (ISO UTC tip), home_abbreviation, away_abbreviation. Dupes on (ET day, pair) are dropped as ambiguous."""
    games, seen, dropped, tbd = [], {}, 0, 0
    for r in rows:
        if "TBD" in (r["home_abbreviation"], r["away_abbreviation"]):      # placeholder slot (e.g. Cup final); any other unknown code raises
            tbd += 1
            continue
        tip = datetime.fromisoformat(str(r["date"]).replace("Z", "+00:00"))
        if tip.tzinfo is None:
            tip = tip.replace(tzinfo=timezone.utc)
        d = et_date_of(tip)
        k = game_key(d, r["home_abbreviation"], r["away_abbreviation"])
        seen[k] = seen.get(k, 0) + 1
        games.append([d, r["home_abbreviation"], r["away_abbreviation"], tip.strftime("%Y-%m-%dT%H:%MZ")])
    keep = [g for g in games if seen[game_key(*g[:3])] == 1]
    dropped = len(games) - len(keep)
    keep.sort()
    return {
        "source": URL, "licence": "MIT (sportsdataverse-data repository); schedule data originates with the leagues' published schedules",
        "upstream_updated_utc": upstream_updated, "source_sha256": sha256, "snapshot_utc": snapshot_utc,
        "scope": "NBA regular season 2026-27 only (no preseason, Cup knockout or playoff games); [ET date, home, away, tip UTC], ESPN-style abbreviations",
        "dropped_ambiguous": dropped, "skipped_tbd": tbd, "games": keep, "amendments": amendments,
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", required=True)
    ap.add_argument("--upstream-updated", required=True, help="the release asset's updated_at (ISO UTC)")
    ap.add_argument("--out", default=str(DEFAULT_PATH))
    ap.add_argument("--snapshot-utc", help="when this file was downloaded (default: now)")
    a = ap.parse_args(argv)
    import pandas as pd
    raw = Path(a.parquet).read_bytes()
    df = pd.read_parquet(a.parquet)
    df = df[df["season_type"] == 2]
    out = Path(a.out)
    old = json.loads(out.read_text()) if out.exists() else {}
    snap = a.snapshot_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if old and old.get("snapshot_utc", "") > snap:
        raise SystemExit("refusing to lower snapshot_utc")
    doc = build(df[["date", "home_abbreviation", "away_abbreviation"]].astype(str).to_dict("records"), snap,
                a.upstream_updated, hashlib.sha256(raw).hexdigest(), old.get("amendments", []))
    out.write_text(json.dumps(doc, separators=(",", ":")) + "\n")
    print(f"wrote {out}: {len(doc['games'])} games, dropped_ambiguous={doc['dropped_ambiguous']}, skipped_tbd={doc['skipped_tbd']}, snapshot_utc={snap}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
