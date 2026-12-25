#!/usr/bin/env python3
"""W160.6: freshness alarm for the live Muse feed (snapshots/live/). Alarm-only: always exits 0, prints one block for the governance scan.

RED means the bot's copy is behind while Muse itself is producing; AMBER means stale or unprovable with the reason; OK means every family is fresh.
The feed check reads only the repo (live/<sport>/MANIFEST.json and live/HEARTBEAT.json, both written by ``muse_snapshot_vendor.py --live``); no network.

  RED   pipeline: the last refresh is older than 36 h (the workflow is not running, or ARCHIVE_READ_TOKEN is missing and it exits 0 saying so)
  RED   family:   snapshot_last older than 36 h AND Muse's HEARTBEAT shows a snapshot job in the last 36 h AND the sport is in play (a sibling
                  family of the same sport is fresh, or the archive's newest day for this family, recorded at the last refresh, is newer than ours)
  AMBER family:   stale but Muse shows no snapshot job in 36 h, or the sport shows no sign of play (off-season), or a game-day-only family (nfl:inactives)
  AMBER feed:     no live/ yet (the workflow has not run with a token)

W181.7 adds ``news_check``: one line per sport for a game day (the newest "who plays" row, its age against the first start, the saved
prices that carry it), RED when the day has games and no news two hours before the first one. It reads the committed NBA / NFL schedules
and the public NHL schedule (the one network call).
HEARTBEAT.md does not name the family a job ran for, so "Muse ran" is "a snapshot job ran" plus the in-play test above; that is the strongest
statement the file supports, and a family Muse stopped writing mid-season shows as AMBER (sport in play, archive not newer) until it is looked at.
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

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


# ------------------------------------------------------------------ W181.7: news by game day ("who plays tonight")
NEWS_DUE = timedelta(hours=2)  # RED when a game day has no news this long before its first start
NEWS_KINDS = {"nba": ("injuries", "lineups"), "nfl": ("inactives",), "nhl": ("injuries", "lineups", "goalies", "scratches")}
NO_SOURCE = {"nba": "injury report: no permitted source", "nhl": "injuries: never delivered"}
ET = ZoneInfo("America/New_York")
NBA_SCHEDULE = ROOT / "data" / "reference" / "nba_schedule_2026_27.json"
NFL_SCHEDULE = ROOT / "data" / "schedules" / "nfl_2026.json"
NHL_SCHEDULE_URL = "https://api-web.nhle.com/v1/schedule/{}"
DRAWS_ROOT = ROOT / "exp_output" / "BOARD_DRAWS"
SCRATCH_DIR = ROOT / "data" / "raw" / "nhl_scratches"


def _get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "news-freshness"})
    with urllib.request.urlopen(req, timeout=6) as r:
        return json.loads(r.read())


def starts(sport: str, day: str, fetch=_get_json) -> list:
    """Start times (UTC) of the sport's games on the ET date ``day``. Raises when the schedule cannot be read."""
    if sport == "nba":
        return sorted(_t(g[3]) for g in json.loads(NBA_SCHEDULE.read_text())["games"] if g[0] == day)  # ledger-read-ok: repo schedule
    if sport == "nfl":
        games = json.loads(NFL_SCHEDULE.read_text())["games"]  # ledger-read-ok: repo schedule
        return sorted(datetime.fromisoformat(f"{g['gameday']}T{g['gametime']}").replace(tzinfo=ET).astimezone(timezone.utc)
                      for g in games if g["gameday"] == day)
    week = fetch(NHL_SCHEDULE_URL.format(day))["gameWeek"]
    return sorted(_t(g["startTimeUTC"]) for d in week if d["date"] == day for g in d["games"])


def news_rows(sport: str, day: str, live_root: Path, scratch_dir: Path) -> list:
    """[(stamp, kind, game_id)] for every stamped row about the games of ``day``."""
    out = []
    for kind in NEWS_KINDS[sport]:
        d = Path(scratch_dir) if kind == "scratches" else Path(live_root) / sport
        p = d / f"{kind}-{day}.jsonl"
        if not p.is_file():
            continue
        for line in p.read_text().splitlines():  # ledger-read-ok: one day's file, a few hundred rows
            try:
                row = json.loads(line)
                out.append((_t(row["snapshot_at_utc"]), kind, str(row.get("game_id") or "")))
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    return out


def prices_using_news(sport: str, day: str, draws_root: Path) -> str:
    """How many of the day's saved draws carry a news stamp. The draws live on the server; elsewhere this says it cannot see them."""
    d = Path(draws_root) / sport
    files = sorted(d.glob(datetime.fromisoformat(day).strftime("%y%b%d").upper() + "*.npz")) if d.is_dir() else []
    if not files:
        return "prices not readable here"
    import numpy as np
    used = 0
    for f in files:
        with np.load(f, allow_pickle=False) as z:  # ledger-read-ok: one game's draws file
            m = json.loads(str(z["__meta__"]))
        st = m.get("inputs_stamp", {})
        if sport == "nba":  # who_out is stamped with the news time, or with the draw's own time when there was none
            v = st.get("who_out", "")
            used += " @ " in v and _t(v.rsplit(" @ ", 1)[1]) != _t(m["as_of"])
        elif sport == "nfl":
            used += "availability_inactives" in st
        else:
            used += bool((st.get("goalie") or {}).get("snapshot_at_utc") or (st.get("who_plays") or {}).get("out"))
    return f"prices with news {used}/{len(files)}"


def news_check(now: datetime, *, live_root: Path = sn.LIVE_ROOT, day: str | None = None, fetch=_get_json,
               draws_root: Path = DRAWS_ROOT, scratch_dir: Path = SCRATCH_DIR) -> list:
    """One (level, message) per sport for ``day`` (ET; default today)."""
    day = day or now.astimezone(ET).date().isoformat()
    out = []
    for sport in NEWS_KINDS:
        try:
            st = starts(sport, day, fetch)
        except Exception as e:  # an unreadable schedule is AMBER, never silent
            out.append(("AMBER", f"{sport} {day}: schedule unreadable ({type(e).__name__})"))
            continue
        if not st:
            out.append(("OK", f"{sport} {day}: no games"))
            continue
        first = st[0]
        seen = [r for r in news_rows(sport, day, live_root, scratch_dir) if r[0] <= now]
        rows = [r for r in seen if r[0] <= first]
        head = f"{sport} {day}: {len(st)} games from {first:%H:%MZ}"
        gap = f"; {NO_SOURCE[sport]}" if sport in NO_SOURCE and not any(r[1] == "injuries" for r in rows) else ""
        if rows:
            at, kind, _ = max(rows)
            level = "OK"
            what = f"newest {kind} {at:%m-%d %H:%MZ}, {(first - at).total_seconds() / 3600:.1f} h before first start, on {len({r[2] for r in rows if r[2]})}/{len(st)} games"
        else:
            level = "RED" if now >= first - NEWS_DUE else "AMBER"
            what = f"NO NEWS before first start (due {first - NEWS_DUE:%H:%MZ}" + (f"; newest {max(seen)[0]:%H:%MZ}, late)" if seen else ")")
        out.append((level, f"{head}; {what}; {prices_using_news(sport, day, draws_root)}{gap}"))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--day", help="ET date for the news lines (default today)")
    ap.add_argument("--now", help="replay clock, ISO UTC")
    a = ap.parse_args([] if argv is None else argv)
    now = _t(a.now) if a.now else datetime.now(timezone.utc)
    try:
        res = check(sn.LIVE_ROOT, now)
    except Exception as e:  # alarm-only: a defect in the checker never gates the scan
        print(f"MUSE LIVE FEED (W160.6): checker error {type(e).__name__}: {e}")
    else:
        print(f"MUSE LIVE FEED (W160.6 -- snapshots/live freshness vs Muse's heartbeat; alarm-only): {res[0][0]}")
        for lv, msg in res[:7]:  # the scan keeps the last 12 lines: 1+7 here, 1+3 below
            print(f"  {lv:5} {msg}")
    try:
        news = news_check(now, day=a.day)
    except Exception as e:
        print(f"NEWS BY GAME DAY (W181.7): checker error {type(e).__name__}: {e}")
        return 0
    worst = min((lv for lv, _ in news), key={"RED": 0, "AMBER": 1, "OK": 2}.get)
    print(f"NEWS BY GAME DAY (W181.7, this checkout's copy; alarm-only): {worst}")
    for lv, msg in news:
        print(f"  {lv:5} {msg}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
