"""W180.4 step 4: regular-season scores and venues, 2015-2026, one call a month from the public schedule route.

usage: python3 12_EXPLORATORY/mlb_180/pull_schedule.py
Read-only, 1 request per second, generic client. A refusal stops the pull (never routed around).
Writes schedule_2015_2026.csv.gz beside this file."""
import csv
import gzip
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

URL = "https://statsapi.mlb.com/api/v1/schedule"
OUT = Path(__file__).with_name("schedule_2015_2026.csv.gz")
FIELDS = ("game_pk", "season", "game_date", "venue_id", "venue", "home_id", "away_id", "home", "home_runs", "away_runs", "innings_scheduled")


def month(year: int, m: int):
    end = f"{year}-{m:02d}-{30 if m in (4, 6, 9, 11) else 31}"
    q = urllib.parse.urlencode({"sportId": 1, "startDate": f"{year}-{m:02d}-01", "endDate": end, "gameType": "R",
                                "hydrate": "team"})
    req = urllib.request.Request(f"{URL}?{q}", headers={"User-Agent": "research-client/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return [g for d in json.load(r).get("dates", []) for g in d.get("games", [])]


def row(g):
    h, a = g["teams"]["home"], g["teams"]["away"]
    return (g["gamePk"], g["season"], g["officialDate"], g["venue"]["id"], g["venue"]["name"], h["team"]["id"],
            a["team"]["id"], h["team"].get("abbreviation"), h.get("score"), a.get("score"), g.get("scheduledInnings", 9))


def main():
    seen = {}
    for year in range(2015, 2027):
        for m in range(3, 11):
            for g in month(year, m):
                # Final games only; a suspended or moved game appears twice and the completed entry wins
                if g["status"]["abstractGameState"] == "Final" and g["teams"]["home"].get("score") is not None:
                    seen[g["gamePk"]] = row(g)
            time.sleep(1.0)
        print(year, sum(1 for r in seen.values() if int(r[1]) == year), "games", flush=True)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(FIELDS)
    w.writerows(sorted(seen.values(), key=lambda r: (r[2], r[0])))
    with open(safe_out(OUT), "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z:
        z.write(buf.getvalue().encode())
    print(len(seen), "rows")


if __name__ == "__main__":
    main()
