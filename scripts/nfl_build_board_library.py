#!/usr/bin/env python3
"""W141.4: build the FROZEN board_v2 library snapshot (decision_trees/filter_data/nfl_board_library.csv + _meta.json).

board_v2 prices a game from a kernel-weighted library of past (margin, total) outcomes with the lines they closed at. The T1 cron's
schedule cache (exp_output/NFL/cache_w47/schedule_extended.parquet) carries scores but NO closing lines, and the NFL_EVENTS store the
research scripts read is not on the box, so the v3 challenger's board_v2 comparator reads this committed snapshot instead.

Source: the public nflverse games table (https://github.com/nflverse/nfldata, data/games.csv), $0. Regular-season games of 2011..LAST_SEASON with both
scores and both closing lines. ``build_library(before_season=S)`` then keeps seasons strictly before S, so a snapshot that later gains a season
never leaks it into that season's own rows. Rebuilding is a manual, dated act (a new season is added AFTER it ends); nothing retrains in production.
stdlib only: the input is downloaded data and is parsed as data.

  python3 -I scripts/nfl_build_board_library.py /path/to/games.csv [--last-season 2025]
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "src" / "prediction_market_bot" / "decision_trees" / "filter_data"
FIRST_SEASON = 2011
COLS = ("game_id", "season", "home_score", "away_score", "spread_line", "total_line")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("games_csv")
    ap.add_argument("--last-season", type=int, default=2025)
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)
    src = Path(a.games_csv)
    raw = src.read_bytes()  # ledger-read-ok: one-off 2 MB build input, run by hand
    rows = []
    for r in csv.DictReader(raw.decode("utf-8").splitlines()):
        try:
            s = int(r["season"])
            if r["game_type"] != "REG" or not (FIRST_SEASON <= s <= a.last_season):
                continue
            vals = [float(r[k]) for k in ("home_score", "away_score", "spread_line", "total_line")]
        except (KeyError, ValueError):
            continue                                   # a game with a score or a line missing is not a library row
        rows.append((r["game_id"], s, *vals))
    rows.sort()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "nfl_board_library.csv").open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(COLS)
        for gid, s, hs, as_, sl, tl in rows:
            w.writerow([gid, s, int(hs), int(as_), sl, tl])
    csv_sha = hashlib.sha256((out / "nfl_board_library.csv").read_bytes()).hexdigest()  # ledger-read-ok: the 140 kB file just written
    meta = {"source": "https://github.com/nflverse/nfldata/blob/master/data/games.csv", "source_sha256": hashlib.sha256(raw).hexdigest(),
            "game_type": "REG", "seasons": [FIRST_SEASON, a.last_season], "rows": len(rows), "csv_sha256": csv_sha,
            "convention": "spread_line positive = home favoured (nflverse); margin = home_score - away_score",
            "built_by": "scripts/nfl_build_board_library.py (W141.4)"}
    (out / "nfl_board_library_meta.json").write_text(json.dumps(meta, indent=1, sort_keys=True) + "\n")
    print(json.dumps(meta, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
