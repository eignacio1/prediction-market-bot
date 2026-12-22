"""W170.3 add-on — how late can a snapshot run and still have the move ahead of it? Read-only; run after run_w170_3.py (uses its work/ cache).

    PYTHONPATH=src python3 12_EXPLORATORY/info_arrival/muse_schedule.py --nhl <dir> --nba <parquet>
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

import run_w170_3 as study

HERE = Path(__file__).resolve().parent
REF = 720                                                  # minutes before start: the "before the news" price
GRID = (600, 480, 360, 300, 240, 180, 150, 120, 90, 75, 60, 30)
PT = ZoneInfo("America/Los_Angeles")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nhl", type=Path, required=True)
    ap.add_argument("--nba", type=Path, required=True)
    args = ap.parse_args()
    rows = json.loads((HERE / "work" / "rows.json").read_text())
    data, cache = [], HERE / "work" / "candles"
    for r in rows:
        q = []
        for f in cache.glob(r["ticker"] + "_*.json"):
            a, b = map(int, f.stem.rsplit("_", 2)[1:])
            q += study.candles(cache, r["ticker"], a, b)
        q.sort()
        start = r["start"] - 60
        m = {t: study.mid(q, r["start"] - t * 60) for t in (REF,) + GRID}
        m1 = study.mid(q, start)
        if m1 is None or any(v is None for v in m.values()):
            continue
        out = {"sport": r["sport"], "family": r["family"], "game": r["game"], "total": r["sign"] * (m1 - m[REF]) * 100}
        for t in GRID:
            out["left%d" % t] = r["sign"] * (m1 - m[t]) * 100
        if r["src"]:
            at = study.mid(q, min(r["src"], start))
            out["src_min"] = (r["start"] - r["src"]) / 60
            if at is not None:
                out["left_pub"] = r["sign"] * (m1 - at) * 100
        data.append(out)

    rng = random.Random(1703)
    groups = defaultdict(list)
    for r in data:
        groups[(r["sport"], "player_prop" if r["family"] == "player_prop" else "game_lines")].append(r)
        if r["family"] != "player_prop":
            groups[(r["sport"], r["family"])].append(r)

    def ratio(k):
        def f(d):
            tot = sum(r["total"] for r in d)
            return None if tot <= 0 else sum(r[k] for r in d) / tot
        return f

    for key in sorted(groups):
        d = groups[key]
        tot = study.boot(d, study.mean_of("total"), rng)
        print("\n## %s / %s  n=%d games=%d | move start-12h→start: %s" % (key + (len(d), len({r["game"] for r in d}), study.fmt(tot))))
        for t in GRID:
            left = study.boot(d, study.mean_of("left%d" % t), rng)
            s = ratio("left%d" % t)(d)
            print("  %3d min before start: still ahead %s  share %s" % (t, study.fmt(left), "n/a" if s is None else "%.2f" % s))
        p = [r for r in d if "left_pub" in r]
        if p:
            s = ratio("left_pub")(p)
            print("  at the source's publish time (median %.0f min before start, n=%d): still ahead %s  share %s of %s" %
                  (statistics.median(r["src_min"] for r in p), len(p), study.fmt(study.boot(p, study.mean_of("left_pub"), rng)),
                   "n/a" if s is None else "%.2f" % s, study.fmt(study.boot(p, study.mean_of("total"), rng))))

    # when does each source publish, and what do the slates look like (for run counts)
    print("\n## source publish time, minutes before start (every confirmed record, once per team-game)")
    games = pd.read_parquet(args.nhl / "games_2026.parquet")
    start_of = {(g.game_date_et, g.home, g.away): study.ts(g.start_time_utc) for g in games.itertuples()}
    seen, lead = set(), []
    for r in study.rows("nhl", "goalies"):
        h, a = study.NHL_ABBR.get(r.get("home_team")), study.NHL_ABBR.get(r.get("away_team"))
        day = r["game_id"][-10:]
        if day[:2] != "20":
            day = dt.datetime.fromtimestamp(study.ts(r["snapshot_at_utc"]) - 5 * 3600, dt.timezone.utc).strftime("%Y-%m-%d")
        s = start_of.get((day, h, a))
        for side in ("home", "away"):
            both = r.get("confirmed_at_utc")
            t = (both.get(side) if isinstance(both, dict) else None) or r.get(side + "_confirmed_at_utc")
            if s and t and r.get(side + "_confirmed") and (day, h, side) not in seen:
                seen.add((day, h, side))
                lead.append((s - study.ts(t)) / 60)
    print("nhl goalies n=%d, quartiles %s" % (len(lead), [round(x) for x in statistics.quantiles(lead, n=4)]))
    for t in GRID:
        print("  published ≥%3d min before start: %.2f" % (t, sum(x >= t for x in lead) / len(lead)))

    print("\n## slates, last 4 full weeks in the data (PT)")
    lo, hi = study.ts("2026-11-23T08:00:00Z"), study.ts("2026-12-21T08:00:00Z")
    nfl = [study.ts("%sT%s:00-05:00" % (g["gameday"], g["gametime"])) for g in json.load(open("data/schedules/nfl_2026.json"))["games"]]
    box = pd.read_parquet(args.nba)
    nba = [t.timestamp() for t in pd.to_datetime(box.game_date_time.drop_duplicates(), utc=True)]
    for name, starts in (("nhl", list(start_of.values())), ("nba", nba), ("nfl", nfl)):
        ss = sorted({s for s in starts if lo <= s < hi})
        if not ss:
            continue
        days = defaultdict(list)
        for s in ss:
            days[dt.datetime.fromtimestamp(s, PT).date()].append(s)
        windows = 0
        for v in days.values():          # a window = starts within 60 minutes of its first
            first = None
            for s in v:
                if first is None or s - first > 3600:
                    first, windows = s, windows + 1
        weeks = (max(ss) - min(ss)) / 86400 / 7
        first_pt = sorted(dt.datetime.fromtimestamp(v[0], PT).strftime("%H:%M") for v in days.values())
        print("%s: %.1f game days/week, %.1f start windows/week, data spans %.1f weeks; first start of day PT: earliest %s median %s latest %s" %
              (name, len(days) / weeks, windows / weeks, weeks, first_pt[0], first_pt[len(first_pt) // 2], first_pt[-1]))


if __name__ == "__main__":
    main()
