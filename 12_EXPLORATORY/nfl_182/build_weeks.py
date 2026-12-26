"""One point-in-time roster and usage table per week, cached once (the slow part). ``PYTHONPATH=src python build_weeks.py <nflverse> <season>``"""
from __future__ import annotations

import pickle
import shutil
import sys

from common import CACHE, S, fit_objects


def main(season: int) -> None:
    F, stats, layer = fit_objects()
    for week in range(2 if season == 2021 else 1, 19 if season >= 2021 else 18):
        d = CACHE / f"wk_{season}_{week}"
        if (d / "roster.pkl").exists():
            continue
        if not ((S.games.season == season) & (S.games.week == week)).any():
            continue
        d.mkdir(parents=True, exist_ok=True)
        S.PU.TABLE_DIR = d
        S.build_table(F, stats, season, week)
        S.BT.add_volume(F, season, week, d / f"usage_{season}.json")
        r = S.DA.roster_asof(layer, stats, season, week)
        (d / "roster.pkl").write_bytes(pickle.dumps(r))
        print(season, week, flush=True)
    shutil.rmtree(CACHE / "tmp", ignore_errors=True)


if __name__ == "__main__":
    main(int(sys.argv[2]))
