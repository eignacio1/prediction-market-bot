"""W181.4 checks run AFTER the judge. None of them is the judge; they are listed as later versions in the result.

python diag.py <table_dir>   (reads fitted.pkl; writes DIAG.json beside this file)
"""
from __future__ import annotations

import json
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (writes stay inside 12_EXPLORATORY)

import numpy as np
import pandas as pd

import run


def within_night(t, m1, d, mask):
    """The judge slope with a level per stat AND date: only differences among players on the same night count."""
    key = (t.stat + "|" + t.date)[mask]
    y, x = pd.Series((t.z - m1)[mask], index=key.index), pd.Series(d[mask], index=key.index)
    y, x = y - y.groupby(key).transform("mean"), x - x.groupby(key).transform("mean")
    u = pd.DataFrame(dict(stat="all", game=t.game[mask], z=y, x=x))
    u.index = range(len(u))
    return run.slope(u, np.zeros(len(u)), u.x.to_numpy(), np.ones(len(u), bool), b=1000)


def null_run(job):
    tdir, sport, seed = job
    t, split = run.load(tdir, sport)
    F = run.shuffled(t, seed)
    m1, m2, _, _ = run.pipeline(t, split, F)
    r = within_night(t, m1, m2 - m1, np.isin(t.season, split["judge"]))
    return sport, r["beta"], r["lo"]


def main():
    tdir = sys.argv[1]
    fitted = pickle.load(open(Path(tdir) / "fitted.pkl", "rb"))
    with Pool(7) as pool:
        null = pool.map(null_run, [(tdir, sp, seed) for sp in run.SPORTS for seed in range(100, 120)], chunksize=1)
    out = {}
    for sp, (t, split, m1, m2, _) in fitted.items():
        d = m2 - m1
        J = np.isin(t.season, split["judge"])
        mine = [r for r in null if r[0] == sp]
        month = t.date.str.replace("-", "").str[4:6]
        out[sp] = dict(within_night=within_night(t, m1, d, J),
                       within_night_shuffle=dict(runs=len(mine), above_zero=sum(lo > 0 for _, _, lo in mine),
                                                 median_beta=round(float(np.median([b for _, b, _ in mine])), 3)),
                       by_season={str(s): run.slope(t, m1, d, J & (t.season == s).to_numpy()) for s in split["judge"]},
                       miss_after_singles_by_month={k: round(float(v), 3) for k, v in (t.z - m1)[J].groupby(month[J]).mean().items()})
    # the season before the judged ones, with models fitted on the fitting seasons only
    for sp, (t, split, _, _, _) in fitted.items():
        keep = t.season.isin(split["fit"] + split["choose"])
        u = t[keep].reset_index(drop=True)
        picked = json.loads((run.HERE / "JUDGE.json").read_text())[sp]["picked"]
        F = u[picked["facts"]].to_numpy(float)
        m1, m2 = np.zeros(len(u)), np.zeros(len(u))
        depth, leaf, rounds = picked["combo_trees"]
        for s in sorted(u.stat.unique()):
            ix = np.flatnonzero((u.stat == s).to_numpy())
            X, z, fit = F[ix], u.z.to_numpy()[ix], np.isin(u.season.to_numpy()[ix], split["fit"])
            b = run.ridge(run.onehot(X, fit), z, fit, picked["ridge"])
            m1[ix], m2[ix] = b, b + run.boost(X, z - b, fit, depth, leaf)[0][rounds]
        ch = np.isin(u.season, split["choose"])
        out[sp]["season_before"] = dict(season=str(split["choose"][0]), **run.slope(u, m1, m2 - m1, ch))
    safe_out(run.HERE / "DIAG.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
