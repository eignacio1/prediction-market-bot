"""Week 17 rebuilt as of the hand build (2026-12-25 19:44Z) and set beside the file in git.
  PYTHONHASHSEED=0 PYTHONPATH=src python3 12_EXPLORATORY/nfl_weekly_188/prove.py <full_data_dir>
Today's release files are cut back to what was known then; stat corrections since and the wind forecast cannot be."""
from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import rebuild as R
from _fence import safe_out

CUT, NOW = "2026-12-25", datetime(2026, 12, 25, 19, 44, 45, tzinfo=timezone.utc)
CUT_DIR = R.OUT.parent / "wk17"


def write(name: str, rows: list, fields: list) -> None:
    with open(safe_out(CUT_DIR / name), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def cut(full: Path) -> None:
    safe_out(CUT_DIR / "x").parent.mkdir(parents=True, exist_ok=True)
    s = str(R.SEASON)
    games = R.read(full / "games.csv")
    later = {g["game_id"] for g in games if g["season"] == s and g["gameday"] >= CUT}
    for g in games:
        if g["game_id"] in later:
            for k in ("home_score", "away_score", "result", "total", "overtime", "home_qb_id", "away_qb_id",
                      "home_qb_name", "away_qb_name", "temp", "wind"):
                g[k] = ""
    write("games.csv", games, list(games[0]))
    pbp = f"pbp_{s}.csv.gz"
    keep = {f"injuries_{s}.csv": lambda r: int(r["week"]) <= 16,
            f"snap_counts_{s}.csv": lambda r: r["game_id"] not in later,
            f"depth_charts_{s}.csv": lambda r: r["dt"] < NOW.strftime("%Y-%m-%dT%H:%M:%SZ"),
            f"roster_weekly_{s}.csv": lambda r: int(r["week"]) <= 16}
    import gzip
    with gzip.open(full / pbp, "rt", newline="") as f:
        r = csv.DictReader(f)
        rows, fields = [x for x in r if x["game_id"] not in later], r.fieldnames
    with gzip.open(safe_out(CUT_DIR / pbp), "wt", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for name, ok in keep.items():
        rows = R.read(full / name)
        write(name, [x for x in rows if ok(x)], list(rows[0]))
    for name in R.files().values():
        p = CUT_DIR / name
        if not p.exists() and not p.is_symlink():
            p.symlink_to((full / name).resolve())


def main(full: Path) -> None:
    cut(full)
    R.build(CUT_DIR, NOW)
    new = json.loads((R.OUT / "nfl_game_ratings.json").read_text())  # ledger-read-ok: our own output
    old = json.loads((R.REF / "nfl_game_ratings.json").read_text())  # ledger-read-ok: reference file committed to git
    from prediction_market_bot.nfl_engine import game_rating as GR
    for week in (16, 17):
        a, b = (next(w for w in d["weeks"] if w["week"] == week) for d in (old, new))
        sa, sb = a["state"], b["state"]
        print(f"week {week}: as_of {sa['as_of_utc']} / {sb['as_of_utc']}")
        for side in ("off", "def"):
            print(f"  {side}: largest team difference {max(abs(sa[side][t] - sb[side][t]) for t in sa[side]):.3f}")
        both = set(sa["qb"]) & set(sb["qb"])
        print(f"  passers {len(sa['qb'])} / {len(sb['qb'])}, largest value difference {max(abs(sa['qb'][p] - sb['qb'][p]) for p in both):.3f}")
        nb = {(g["away"], g["home"]): g for g in b["games"]}
        named, moved = [], []
        for g in a["games"]:
            h = nb[(g["away"], g["home"])]
            named += [f"{g['away']}@{g['home']} {side}: {g[side + '_qb_name']} -> {h[side + '_qb_name']}"
                      for side in ("home", "away") if g[side + "_qb"] != h[side + "_qb"]]
            x, y = GR.rate(sa, g), GR.rate(sb, g)        # the old game inputs for both: only the state differs
            moved.append((abs(x["margin"] - y["margin"]), abs(x["total"] - y["total"])))
        print(f"  games {len(a['games'])} / {len(b['games'])}; margin moved at most {max(m for m, _ in moved):.3f}, "
              f"total at most {max(t for _, t in moved):.3f}; passers named differently: {named or 'none'}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
