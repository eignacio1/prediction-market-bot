#!/usr/bin/env python3
"""W160.6: freshness alarm for the live Muse feed (snapshots/live/). Alarm-only: always exits 0, prints one block for the governance scan.

RED means the bot's copy is behind while Muse itself is producing; AMBER means stale or unprovable with the reason; OK means every family is fresh.
Reads only the repo (live/<sport>/MANIFEST.json and live/HEARTBEAT.json, both written by ``muse_snapshot_vendor.py --live``); no network.

  RED   pipeline: the last refresh is older than 36 h (the workflow is not running, or ARCHIVE_READ_TOKEN is missing and it exits 0 saying so)
  RED   family:   snapshot_last older than 36 h AND Muse's HEARTBEAT shows a snapshot job in the last 36 h AND the sport is in play (a sibling
                  family of the same sport is fresh, or the archive's newest day for this family, recorded at the last refresh, is newer than ours)
  AMBER family:   stale but Muse shows no snapshot job in 36 h, or the sport shows no sign of play (off-season), or a game-day-only family (nfl:inactives)
  AMBER feed:     no live/ yet (the workflow has not run with a token)
HEARTBEAT.md does not name the family a job ran for, so "Muse ran" is "a snapshot job ran" plus the in-play test above; that is the strongest
statement the file supports, and a family Muse stopped writing mid-season shows as AMBER (sport in play, archive not newer) until it is looked at.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.archive_intake import snapshots as sn  # noqa: E402

STALE_HOURS = 36
GAME_DAY_ONLY = frozenset({("nfl", "inactives"), ("nfl", "practice"), ("nfl", "roles")})  # written on game days only; staleness is never RED


def _t(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def check(live_root: Path, now: datetime) -> list:
    """[(level, message)] with level in RED / AMBER / OK, worst first."""
    live_root = Path(live_root)
    mans = {}
    for d in sorted(p for p in live_root.glob("*") if p.is_dir()) if live_root.is_dir() else []:
        mp = d / sn.MANIFEST
        if mp.is_file():
            mans[d.name] = json.loads(mp.read_text())  # ledger-read-ok: repo-tracked manifest, a few kB
    if not mans:
        return [("AMBER", "live feed not started: no live/<sport>/MANIFEST.json (the daily workflow has not run with ARCHIVE_READ_TOKEN)")]
    hb_path = live_root / sn.HEARTBEAT_FILE
    hb = json.loads(hb_path.read_text()) if hb_path.is_file() else {}  # ledger-read-ok: repo-tracked, a few kB
    out, limit = [], timedelta(hours=STALE_HOURS)

    fetched = hb.get("fetched_at_utc") or max((m.get("refreshed_at_utc") or "" for m in mans.values()), default="")
    if not fetched:
        out.append(("RED", "pipeline: no refresh time recorded in live/ (HEARTBEAT.json missing)"))
    elif now - _t(fetched) > limit:
        out.append(("RED", f"pipeline: last refresh {fetched} is {(now - _t(fetched)).total_seconds() / 3600:.0f} h old "
                           f"(the workflow is not running, or ARCHIVE_READ_TOKEN is not set)"))
    jobs = [_t(x) for x in hb.get("snapshot_jobs_utc", [])]
    muse_ran = any(now - j <= limit for j in jobs)

    last = {}  # (sport, kind) -> latest snapshot_last
    for sport, man in mans.items():
        for e in man.get("files", []):
            p = sn.parse_name(e["path"])
            if p and e.get("snapshot_last"):
                k = (sport, p[0])
                last[k] = max(last.get(k, ""), e["snapshot_last"])
    fresh = {k for k, v in last.items() if now - _t(v) <= limit}
    for (sport, kind), v in sorted(last.items()):
        age = now - _t(v)
        if age <= limit:
            continue
        hrs = f"{age.total_seconds() / 3600:.0f} h"
        newest_arch = (mans[sport].get("archive_newest_day") or {}).get(kind, "")
        archive_ahead = bool(newest_arch) and newest_arch > v[:10]
        in_play = archive_ahead or any(s == sport and k != kind for (s, k) in fresh)
        what = f"{sport}:{kind} snapshot_last {v} is {hrs} old"
        if (sport, kind) in GAME_DAY_ONLY:
            out.append(("AMBER", f"{what} (game-day-only family: not alarmed)"))
        elif not muse_ran:
            out.append(("AMBER", f"{what}; Muse's HEARTBEAT shows no snapshot job in {STALE_HOURS} h (Muse side, or the heartbeat copy is stale)"))
        elif in_play:
            why = f"the archive has day {newest_arch}" if archive_ahead else f"{sport} siblings are fresh"
            out.append(("RED", f"{what} while Muse's snapshot jobs ran and {why}"))
        else:
            out.append(("AMBER", f"{what}; no sign {sport} is in play (off-season or Muse idle)"))
    if not any(lv == "RED" for lv, _ in out) and not out:
        out.append(("OK", f"{len(last)} families fresh (newest {max(last.values()) if last else 'n/a'})"))
    rank = {"RED": 0, "AMBER": 1, "OK": 2}
    return sorted(out, key=lambda x: rank[x[0]])


def main(argv=None) -> int:
    now = datetime.now(timezone.utc)
    try:
        res = check(sn.LIVE_ROOT, now)
    except Exception as e:  # alarm-only: a defect in the checker never gates the scan
        print(f"MUSE LIVE FEED (W160.6): checker error {type(e).__name__}: {e}")
        return 0
    worst = res[0][0]
    print(f"MUSE LIVE FEED (W160.6 -- snapshots/live freshness vs Muse's heartbeat; alarm-only): {worst}")
    for lv, msg in res[:10]:
        print(f"  {lv:5} {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
