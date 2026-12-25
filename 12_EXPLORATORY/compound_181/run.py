"""W181.4 models: nothing, single facts, combinations. Judged on the slope of the combinations' correction.

python run.py power|judge <table_dir>     (tables from build.py; writes POWER.json / JUDGE.json beside this file)
"""
from __future__ import annotations

import json
import math
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (writes stay inside 12_EXPLORATORY)

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor as HGB

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

HERE = Path(__file__).resolve().parent
LAMS, LEAVES, ROUNDS, DEPTHS = (10, 30, 100, 300, 1000), (200, 500), tuple(range(25, 251, 25)), (2, 3, 4)
SPORTS = ("nba", "nfl")


def load(tdir, sport):
    t, split = pickle.load(open(Path(tdir) / f"{sport}.pkl", "rb"))
    t = t.sort_values(["stat", "season", "date", "game", "player"]).reset_index(drop=True)
    t["z"] = (t.y - t.mu) / t.sd
    return t, split


def onehot(X, fit):
    cols = []
    for j in range(X.shape[1]):
        v = X[:, j]
        u = np.unique(v[fit & np.isfinite(v)])
        if len(u) <= 5:
            groups = [v == x for x in u[1:]]
        else:
            cut = np.unique(np.quantile(v[fit & np.isfinite(v)], [0.2, 0.4, 0.6, 0.8]))
            b = np.where(np.isfinite(v), np.searchsorted(cut, v, side="right"), -1)
            groups = [b == k for k in range(1, len(cut) + 1)]
        cols += [g.astype(float) for g in groups]
        if (~np.isfinite(v)).any():
            cols.append((~np.isfinite(v)).astype(float))
    return np.column_stack(cols)


def ridge(O, z, fit, lam):
    mo, mz = O[fit].mean(axis=0), z[fit].mean()
    A = O[fit] - mo
    b = np.linalg.solve(A.T @ A + lam * np.eye(O.shape[1]), A.T @ (z[fit] - mz))
    return mz + (O - mo) @ b


def boost(X, r, fit, depth, leaf):
    """Staged predictions on every row at each round count in ROUNDS."""
    m = HGB(max_depth=depth, max_leaf_nodes=None, learning_rate=0.05, min_samples_leaf=leaf, max_bins=63, max_iter=ROUNDS[-1],
            early_stopping=False, random_state=0).fit(X[fit], r[fit])
    keep = set(ROUNDS)
    return {i + 1: p for i, p in enumerate(m.staged_predict(X)) if i + 1 in keep}, m


def pipeline(t, split, facts):
    """(M1, M2) on every row: settings picked on the choose season, then refit on fit + choose."""
    cols = [c for c in t if c.startswith("f_")]
    z, season = t.z.to_numpy(), t.season.to_numpy()
    parts = []
    for s in sorted(t.stat.unique()):
        ix = np.flatnonzero((t.stat == s).to_numpy())
        X, zz, ss = facts[ix], z[ix], season[ix]
        fit, ch, both = np.isin(ss, split["fit"]), np.isin(ss, split["choose"]), np.isin(ss, split["fit"] + split["choose"])
        parts.append((ix, X, zz, fit, ch, both, onehot(X, fit)))

    def err(pred, p):
        return float(((p[2][p[4]] - pred[p[4]]) ** 2).sum())

    lam = min(LAMS, key=lambda l: sum(err(ridge(p[6], p[2], p[3], l), p) for p in parts))
    base = [ridge(p[6], p[2], p[3], lam) for p in parts]

    def pick(depths, prior, zero):
        score = {}
        for depth in depths:
            for leaf in LEAVES:
                for p, b in zip(parts, prior):
                    staged, _ = boost(p[1], p[2] - b, p[3], depth, leaf)
                    for n, a in staged.items():
                        score[(depth, leaf, n)] = score.get((depth, leaf, n), 0.0) + err(b + a, p)
        best = min(score, key=score.get)
        none = sum(err(b, p) for p, b in zip(parts, prior))
        return (None, 0.0) if zero and score[best] >= none else (best, none - score[best])

    one, _ = pick((1,), base, True)

    def singles(p, mask):
        b = ridge(p[6], p[2], mask, lam)
        if one:
            b = b + boost(p[1], p[2] - b, mask, one[0], one[1])[0][one[2]]
        return b

    prior = [singles(p, p[3]) for p in parts]
    two, gain = pick(DEPTHS, prior, False)
    m1, m2, models = np.zeros(len(t)), np.zeros(len(t)), {}
    for p, s in zip(parts, sorted(t.stat.unique())):
        ix, both = p[0], p[5]
        b = singles(p, both)
        staged, model = boost(p[1], p[2] - b, both, two[0], two[1])
        m1[ix], m2[ix] = b, b + staged[two[2]]
        models[s] = model
    picked = dict(ridge=lam, singles_trees=one, combo_trees=two, choose_gain_sq=round(gain, 3), facts=cols)
    return m1, m2, picked, models


def slope(t, m1, d, mask, b=2000):
    """z - M1 on d with a level per stat; cluster bootstrap by game."""
    u = pd.DataFrame(dict(stat=t.stat[mask], game=t.game[mask], y=(t.z - m1)[mask], x=d[mask]))
    u["y"] -= u.groupby("stat").y.transform("mean")
    u["x"] -= u.groupby("stat").x.transform("mean")
    g = u.assign(xy=u.x * u.y, xx=u.x * u.x).groupby("game")[["xy", "xx"]].sum().to_numpy()
    beta = g[:, 0].sum() / g[:, 1].sum()
    w = np.random.default_rng(20261225).multinomial(len(g), np.full(len(g), 1 / len(g)), size=b)
    draws = (w @ g[:, 0]) / (w @ g[:, 1])
    se = float(draws.std(ddof=1))
    return dict(beta=round(float(beta), 3), se=round(se, 3), lo=round(float(np.quantile(draws, 0.025)), 3),
                hi=round(float(np.quantile(draws, 0.975)), 3), p=float(math.erfc(abs(beta) / se / math.sqrt(2))),
                rows=int(mask.sum()), games=len(g), rms_d=round(float(u.x.std()), 4))


def shuffled(t, seed):
    """Fact vectors permuted among players of the same date and stat."""
    rng = np.random.default_rng(seed)
    F = t[[c for c in t if c.startswith("f_")]].to_numpy(float)
    key = (t.stat + "|" + t.date).to_numpy()
    order = np.lexsort((rng.random(len(t)), key))
    home = np.argsort(key, kind="stable")
    out = np.empty_like(F)
    out[home] = F[order]
    return out


def one_run(job):
    tdir, sport, seed, cents = job
    t, split = load(tdir, sport)
    F = shuffled(t, seed)
    if cents:
        rng = np.random.default_rng(10_000 + seed)
        while True:
            j = rng.choice(F.shape[1], 3, replace=False)
            s = np.all([np.nan_to_num(F[:, k], nan=-1e9) > np.nanmean(F[:, k]) for k in j], axis=0)
            if 0.04 < s.mean() < 0.5:
                break
        t["z"] += cents * 0.025 / math.sqrt(s.mean() * (1 - s.mean())) * (s - s.mean())
    m1, m2, _, _ = pipeline(t, split, F)
    r = slope(t, m1, m2 - m1, np.isin(t.season, split["judge"]), b=1000)
    return sport, cents, r["beta"], r["lo"]


def main():
    mode, tdir = sys.argv[1], sys.argv[2]
    if mode == "power":
        jobs = [(tdir, sp, seed, c) for c in (0.5, 1.0, 2.0, 3.0) for sp in SPORTS for seed in range(10)]
        with Pool(7) as pool:
            res = pool.map(one_run, jobs, chunksize=1)
        out = {sp: {str(c): round(float(np.mean([lo > 0 for s, cc, _, lo in res if s == sp and cc == c])), 2)
                    for c in (0.5, 1.0, 2.0, 3.0)} for sp in SPORTS}
        safe_out(HERE / "POWER.json").write_text(json.dumps(out, indent=1) + "\n")
        print(out)
        return
    with Pool(7) as pool:
        null = pool.map(one_run, [(tdir, sp, seed, 0) for sp in SPORTS for seed in range(100, 120)], chunksize=1)
    out, keep = {}, {}
    for sp in SPORTS:
        t, split = load(tdir, sp)
        cols = [c for c in t if c.startswith("f_")]
        m1, m2, picked, models = pipeline(t, split, t[cols].to_numpy(float))
        d, J = m2 - m1, np.isin(t.season, split["judge"])
        res = slope(t, m1, d, J)
        res["picked"] = picked
        res["by_stat"] = {s: slope(t, m1, d, J & (t.stat == s).to_numpy()) for s in sorted(t.stat.unique())}
        M0 = t[np.isin(t.season, split["fit"] + split["choose"])].groupby("stat").z.mean()
        m0 = t.stat.map(M0).to_numpy()
        res["sq_error"] = {k: round(float(((t.z - v)[J] ** 2).mean()), 5) for k, v in (("m0", m0), ("m1", m1), ("m2", m2))}
        mine = [r for r in null if r[0] == sp]
        res["shuffle"] = dict(runs=len(mine), above_zero=sum(lo > 0 for _, _, _, lo in mine),
                              median_beta=round(float(np.median([b for _, _, b, _ in mine])), 3))
        out[sp] = res
        keep[sp] = (t, split, m1, m2, models)
    for sp, adj in zip(SPORTS, holm([out[sp]["p"] for sp in SPORTS])):
        out[sp]["p_holm"] = adj["p_adj"]
        out[sp]["passes"] = bool(adj["reject"] and out[sp]["beta"] > 0 and out[sp]["shuffle"]["above_zero"] <= 2)
    safe_out(HERE / "JUDGE.json").write_text(json.dumps(out, indent=1) + "\n")
    pickle.dump(keep, open(safe_out(Path(tdir).resolve() / "fitted.pkl"), "wb"))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
