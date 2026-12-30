"""Step 1: was each evening's lineup / goalie file on the server before each game? Times only, no news content.

Usage: on_time.py --latency latency.json --games games_2026.parquet --landed landed.txt
  latency = muse_snapshot_vendor.py --latency output; landed =
  git log origin/main --diff-filter=A --format=@%cI --name-only -- qualitative_data/archive_vendor/snapshots/live > landed.txt
Landing = first commit on origin/main adding the live file; server = landing + PULL_MIN. On time = in hand LEAD_MIN before the start."""
import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

LEAD_MIN, PULL_MIN, POLL_MIN = 20, 5, 10
KINDS = {"nhl": "goalies", "nba": "lineups"}
FIRST_DAY, LAST_DAY = "2026-12-19", "2026-12-29"


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def landed(log, sport, kind, day):
    """Earliest commit adding the live file, from ``git log --format=@%cI --name-only`` text (command in the module docstring)."""
    path = f"qualitative_data/archive_vendor/snapshots/live/{sport}/{kind}-{day}.jsonl"
    when, found = None, []
    for line in log.splitlines():
        if line.startswith("@"):
            when = ts(line[1:])
        elif line == path:
            found.append(when)
    return min(found) if found else None


def starts(sport, games_parquet):
    if sport == "nba":
        games = json.loads((ROOT / "data/reference/nba_schedule_2026_27.json").read_text())["games"]
        rows = [(g[0], g[3]) for g in games]
    else:
        import pandas as pd
        d = pd.read_parquet(games_parquet, columns=["game_date_et", "start_time_utc"])
        rows = list(zip(d.game_date_et.astype(str), d.start_time_utc))
    out = {}
    for day, t in rows:
        if FIRST_DAY <= day <= LAST_DAY:
            out.setdefault(day, []).append(ts(t))
    return out


def on_time(start_list, have):
    return sum(1 for s in start_list if have is not None and have <= s - timedelta(minutes=LEAD_MIN))


def table(latency, games_parquet, log):
    rows = []
    for sport, kind in KINDS.items():
        for day, ss in sorted(starts(sport, games_parquet).items()):
            muse = [r for r in latency if (r["sport"], r["kind"], r["day"]) == (sport, kind, day)]
            written = min((ts(c) for r in muse for c in r["commits_utc"]), default=None)
            read = min((ts(r["snapshot_first"]) for r in muse if r["snapshot_first"]), default=None)
            repo = landed(log, sport, kind, day)
            poll = written + timedelta(minutes=POLL_MIN + PULL_MIN) if written else None
            z = lambda t: t.strftime("%m-%d %H:%MZ") if t else None
            rows.append({"sport": sport, "day": day, "games": len(ss), "first_start": z(min(ss)), "muse_read": z(read),
                         "muse_written": z(written), "repo_landed": z(repo),
                         "on_time_today": on_time(ss, repo + timedelta(minutes=PULL_MIN) if repo else None),
                         "on_time_with_poller": on_time(ss, poll), "on_time_at_muse_write": on_time(ss, written)})
    return rows


def render(rows):
    out = ["# News on time, the last ten evenings (W187.3 step 1)", "",
           f"Game counted when the file was on the server {LEAD_MIN} minutes before its start. Server = repo landing + {PULL_MIN} min "
           f"(deploy pull, `deploy/cron.conf`). Poller = Muse's write + {POLL_MIN} + {PULL_MIN} min, its slowest. Muse commit times are "
           "from the archive; landing times are git commit times on main. 12-19 to 12-21 landed together when the copy was first run by hand, "
           "so read 12-22 on as the timer's own record.", ""]
    for sport in KINDS:
        rs = [r for r in rows if r["sport"] == sport]
        g = sum(r["games"] for r in rs)
        out += [f"## {sport.upper()} {KINDS[sport]}", "",
                "| Evening | Games | First start | Muse read | Muse wrote | Landed here | On time today | With poller |",
                "|---|---|---|---|---|---|---|---|"]
        out += [f"| {r['day']} | {r['games']} | {r['first_start']} | {r['muse_read'] or 'no file'} | {r['muse_written'] or 'no file'} | "
                f"{r['repo_landed'] or 'never'} | {r['on_time_today']} | {r['on_time_with_poller']} |" for r in rs]
        tot = {k: sum(r[k] for r in rs) for k in ("on_time_today", "on_time_with_poller", "on_time_at_muse_write")}
        out += ["", f"**{sport.upper()}: today {tot['on_time_today']} of {g} games ({100 * tot['on_time_today'] / g:.0f}%), with the poller "
                    f"{tot['on_time_with_poller']} of {g} ({100 * tot['on_time_with_poller'] / g:.0f}%), ceiling at Muse's write "
                    f"{tot['on_time_at_muse_write']} of {g}.**", ""]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--latency", required=True)
    ap.add_argument("--games", required=True)
    ap.add_argument("--landed", required=True)
    a = ap.parse_args()
    rows = table(json.loads(Path(a.latency).read_text()), a.games, Path(a.landed).read_text())
    safe_out(HERE / "on_time.json").write_text(json.dumps(rows, indent=1) + "\n")
    safe_out(HERE / "ON_TIME.md").write_text(render(rows))
    print(render(rows))
