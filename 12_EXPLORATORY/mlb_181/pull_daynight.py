"""W181.8: day or night for every regular-season game 2024-2026, one call a month, public schedule route, run from this Mac.

usage: python3 12_EXPLORATORY/mlb_181/pull_daynight.py
The flag is on the schedule before the day, so it is a morning input. A refusal stops the pull (never routed around)."""
import csv
import gzip
import io
import json
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

URL = "https://statsapi.mlb.com/api/v1/schedule?sportId=1&gameType=R&startDate={y}-{m:02d}-01&endDate={y}-{m:02d}-{d}"


def main():
    seen = {}
    for year in (2024, 2025, 2026):
        for m in range(3, 11):
            u = URL.format(y=year, m=m, d=30 if m in (4, 6, 9) else 31)
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client/1.0"}), timeout=60) as r:
                for day in json.load(r).get("dates", []):
                    for g in day.get("games", []):
                        seen[g["gamePk"]] = (g["gamePk"], g["officialDate"], g.get("dayNight", ""))
            time.sleep(1.0)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(("game_pk", "game_date", "day_night"))
    w.writerows(sorted(seen.values(), key=lambda r: (r[1], r[0])))
    with open(safe_out(Path(__file__).with_name("daynight_2024_2026.csv.gz")), "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z:
        z.write(buf.getvalue().encode())
    print(len(seen), "rows")


if __name__ == "__main__":
    main()
