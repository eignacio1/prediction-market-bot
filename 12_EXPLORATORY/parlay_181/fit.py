"""W181.6 steps 2 and 4: the links in life (``links.json``) and the one held-out judgement (``judge.json``), from ``history.py``'s file.

    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/fit.py --hist <hist.npz> links
    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/fit.py --hist <hist.npz> judge      # once
"""
from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm

from prediction_market_bot.board_draws import pairs as P
from prediction_market_bot.quant.variance import partial_pool
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
GLX, GLW = np.polynomial.legendre.leggauss(24)
B, SEED, LEVEL = 2000, 20261002, 0.90
CLASS = {"PASSYDS": "yards", "RECYDS": "yards", "RSHYDS": "yards", "TD": "td", "points": "count", "rebounds": "count", "assists": "count",
         "ml": "line", "spread": "line", "total": "line"}


def family(k) -> tuple:
    return (k[0],) + tuple(sorted((CLASS[k[1]], CLASS[k[2]]))) + (k[3],)


def phi2(a, b, r):
    return np.exp(-(a * a - 2 * r * a * b + b * b) / (2 * (1 - r * r))) / (2 * math.pi * np.sqrt(1 - r * r))


def both(pa, pb, a, b, r):
    """P(both legs) under the Gaussian link: pa pb + integral of the bivariate density from 0 to r (vectorised)."""
    out = pa * pb
    for x, w in zip(GLX, GLW):
        out = out + 0.5 * r * w * phi2(a, b, 0.5 * r * (x + 1))
    return out


class Key:
    """One pair type's instances."""

    def __init__(self, rows):
        self.ca, self.cb, self.ya, self.yb, self.g, self.season = (rows[:, i].astype(np.int64) for i in range(6))
        self.w = rows[:, 6]


def marginal(cell, coarse, y, w):
    """Realised frequency of each row's cell in these rows; under 30 weighted rows, of its (type, line)."""
    n, k = np.bincount(cell, w), np.bincount(cell, w * y)
    cn, ck = np.bincount(coarse[cell], w), np.bincount(coarse[cell], w * y)
    fine = np.where(n[cell] >= 30, k[cell] / np.maximum(n[cell], 1e-12), ck[coarse[cell]] / np.maximum(cn[coarse[cell]], 1e-12))
    return np.clip(fine, 0.005, 0.995)


class Fold:
    """The rows of some seasons with their real frequencies."""

    def __init__(self, key: Key, mask, coarse):
        self.g, self.w = key.g[mask], key.w[mask]
        self.ya, self.yb = key.ya[mask], key.yb[mask]
        self.pa = marginal(key.ca[mask], coarse, self.ya, self.w)
        self.pb = marginal(key.cb[mask], coarse, self.yb, self.w)
        self.a, self.b = norm.ppf(self.pa), norm.ppf(self.pb)
        code = np.stack([self.pa, self.pb, self.ya.astype(float), self.yb.astype(float)], axis=1)
        u, inv = np.unique(code, axis=0, return_inverse=True)
        self.u, self.uw = u, np.bincount(inv.ravel(), self.w)

    def prob(self, pa, pb, a, b, ya, yb, r):
        p11 = both(pa, pb, a, b, r)
        p = np.where(ya == 1, np.where(yb == 1, p11, pa - p11), np.where(yb == 1, pb - p11, 1 - pa - pb + p11))
        return np.clip(p, 1e-9, 1.0)

    def fit(self) -> float:
        pa, pb, ya, yb = self.u.T
        a, b = norm.ppf(pa), norm.ppf(pb)
        f = lambda r: -float(np.dot(self.uw, np.log(self.prob(pa, pb, a, b, ya, yb, r))))
        return float(minimize_scalar(f, bounds=(-0.9, 0.95), method="bounded", options={"xatol": 1e-4}).x)

    def se(self, r: float) -> float:
        """Cluster-robust (game) standard error of the maximum likelihood rho."""
        def score(x):
            p = self.prob(self.pa, self.pb, self.a, self.b, self.ya, self.yb, x)
            return self.w * np.where(self.ya == self.yb, 1.0, -1.0) * phi2(self.a, self.b, x) / p
        h = -(score(r + 1e-4).sum() - score(r - 1e-4).sum()) / 2e-4
        _, inv = np.unique(self.g, return_inverse=True)
        s = np.bincount(inv, score(r))
        G = len(s)
        return float(math.sqrt(G / (G - 1) * np.dot(s, s)) / h)


def shrink(est: dict) -> dict:
    """{key: (rho, se)} -> {key: shrunk rho}, partial pooling inside each family with two or more members."""
    fam = defaultdict(dict)
    for k, v in est.items():
        fam[family(k)][k] = v
    out = {}
    for members in fam.values():
        if len(members) < 2:
            out.update({k: v[0] for k, v in members.items()})
        else:
            out.update({c["cell"]: c["shrunk"] for c in partial_pool(members, LEVEL)["cells"]})
    return out


def ratio_ci(num, den, g):
    """Weighted mean of per-row values with whole-game resampling (quant.inference.cluster_bootstrap's method, with row weights)."""
    _, inv = np.unique(g, return_inverse=True)
    n, d = np.bincount(inv, num), np.bincount(inv, den)
    rng = np.random.default_rng(SEED)
    ix = rng.integers(0, len(n), size=(B, len(n)))
    m = np.sort(n[ix].sum(1) / d[ix].sum(1))
    return float(n.sum() / d.sum()), float(m[int(0.05 * B)]), float(m[int(0.95 * B) - 1]), len(n)


def load(path):
    z = np.load(path, allow_pickle=False)
    meta = json.loads(str(z["meta"]))
    keys = {tuple(k): Key(z[f"r{i}"]) for i, k in enumerate(meta["keys"])}
    lines = {}
    coarse = np.array([lines.setdefault(tuple(c[:3]), len(lines)) for c in meta["cells"]])
    return keys, coarse, meta, z


def links(path) -> None:
    keys, coarse, _, _ = load(path)
    est, row = {}, {}
    for k, key in keys.items():
        f = Fold(key, np.ones(len(key.w), bool), coarse)
        r = f.fit()
        est[k] = (r, f.se(r))
        W = f.w.sum()
        row[k] = {"games": int(len(np.unique(f.g))), "pa": float(np.dot(f.w, f.pa) / W), "pb": float(np.dot(f.w, f.pb) / W),
                  "both_happened": float(np.dot(f.w, f.ya * f.yb) / W), "product_of_two": float(np.dot(f.w, f.pa * f.pb) / W)}
    sh = shrink(est)
    for k, v in row.items():
        r, se = est[k]
        a, b = norm.ppf(v["pa"]), norm.ppf(v["pb"])
        v.update(rho_raw=r, rho_se=se, rho=sh[k], cents=float(100 * (both(v["pa"], v["pb"], a, b, sh[k]) - v["pa"] * v["pb"])),
                 cents_se=float(100 * phi2(a, b, sh[k]) * se))
        print(f"{'|'.join(k):32s} n={v['games']:5d} rho={v['rho']:+.3f} ({se:.3f}) raw={r:+.3f} p={v['pa']:.2f},{v['pb']:.2f} "
              f"cents={v['cents']:+.2f} ({v['cents_se']:.2f}) both={v['both_happened']:.3f} product={v['product_of_two']:.3f}")
    safe_out(HERE / "links.json").write_text(json.dumps({"|".join(k): v for k, v in row.items()}, indent=1) + "\n")


def judge(path) -> None:
    keys, coarse, meta, z = load(path)
    seasons = {s: sorted({int(x) for k, key in keys.items() if k[0] == s for x in np.unique(key.season)}) for s in ("nfl", "nba")}
    diffs = {k: [[], [], []] for k in keys}                                    # weighted diff, weight, game
    fold_rho = {}
    for sport, ss in seasons.items():
        mine = {k: v for k, v in keys.items() if k[0] == sport}
        for held in ss:
            est, folds = {}, {}
            for k, key in mine.items():
                tr = Fold(key, key.season != held, coarse)
                r = tr.fit()
                est[k] = (r, tr.se(r))
            sh = shrink(est)
            fold_rho[(sport, held)] = sh
            for k, key in mine.items():
                te = Fold(key, key.season == held, coarse)
                ours = te.prob(te.pa, te.pb, te.a, te.b, te.ya, te.yb, sh[k])
                prod = te.prob(te.pa, te.pb, te.a, te.b, te.ya, te.yb, 0.0)
                d = np.log(prod) - np.log(ours)                                # log loss ours - log loss product
                diffs[k][0].append(te.w * d)
                diffs[k][1].append(te.w)
                diffs[k][2].append(te.g)
    out, pool_ok, pool_all = {"pairs": {}}, [[], [], []], [[], [], []]
    for k, (n, w, g) in diffs.items():
        n, w, g = np.concatenate(n), np.concatenate(w), np.concatenate(g)
        m, lo, hi, G = ratio_ci(n, w, g)
        status = "accepted" if G >= 200 and hi < 0 else "refused"
        out["pairs"]["|".join(k)] = {"status": status, "diff": m, "lo": lo, "hi": hi, "games": G,
                                     "fold_rho": {str(s): fold_rho[(k[0], s)][k] for s in seasons[k[0]]}}
        for pool in ([pool_ok] if status == "accepted" else []) + [pool_all]:
            pool[0].append(n), pool[1].append(w), pool[2].append(g)
        print(f"{'|'.join(k):32s} {status:8s} diff={m:+.5f} [{lo:+.5f}, {hi:+.5f}] games={G}")
    for name, pool in (("pooled_accepted", pool_ok), ("pooled_all_twenty", pool_all)):
        m, lo, hi, G = ratio_ci(*(np.concatenate(x) for x in pool))
        out[name] = {"diff": m, "lo": lo, "hi": hi, "games": G}
        print(name, f"{m:+.5f} [{lo:+.5f}, {hi:+.5f}] games={G}")
    out["multi"] = judge_multi(z, keys, coarse, fold_rho, {k for k, v in out["pairs"].items() if v["status"] == "accepted"})
    safe_out(HERE / "judge.json").write_text(json.dumps(out, indent=1) + "\n")


def judge_multi(z, keys, coarse, fold_rho, accepted) -> dict:
    """Three and four legs built from accepted pairs only: log loss of "all legs hit", ours against the product."""
    m = z["multi"].astype(np.int64)
    mkeys = [tuple(k) for k in json.loads(str(z["multi_keys"]))]
    ok = np.array(["|".join(k) in accepted for k in mkeys])
    kids = m[:, 11:17]
    m = m[np.all((kids < 0) | ok[np.clip(kids, 0, None)], axis=1)]
    # real frequency of a leg = its cell over every pair instance of the season being scored
    cell_p = {}
    for sport in ("nfl", "nba"):
        for s in sorted({s for sp, s in fold_rho if sp == sport}):
            c, y, w = [], [], []
            for k, key in keys.items():
                if k[0] == sport:
                    t = key.season == s
                    c += [key.ca[t], key.cb[t]]
                    y += [key.ya[t], key.yb[t]]
                    w += [key.w[t], key.w[t]]
            c, y, w = np.concatenate(c), np.concatenate(y), np.concatenate(w)
            used = np.zeros(len(coarse))
            n = np.bincount(c, w, minlength=len(coarse))
            hit = np.bincount(c, w * y, minlength=len(coarse))
            cn, ch = np.bincount(coarse, n), np.bincount(coarse, hit)
            used = np.where(n >= 30, hit / np.maximum(n, 1e-12), ch[coarse] / np.maximum(cn[coarse], 1e-12))
            cell_p[(sport, s)] = np.clip(used, 0.005, 0.995)
    games = z["meta"] and json.loads(str(z["meta"]))["games"]
    res, per = {}, defaultdict(lambda: [[], [], []])
    for row in m:
        size, season, g = int(row[0]), int(row[1]), int(row[2])
        sport = games[g][0]
        ps = [float(cell_p[(sport, season)][c]) for c in row[3:3 + size]]
        rho = [fold_rho[(sport, season)][mkeys[i]] for i in row[11:17] if i >= 0]
        ours = P.joint_all(ps, P.matrix(size, rho), n=40000)
        prod = math.prod(ps)
        y = int(all(row[7:7 + size]))
        ll = lambda p: -math.log(min(max(p if y else 1 - p, 1e-6), 1.0))
        x = per[size]
        x[0].append(ll(ours) - ll(prod)), x[1].append(1.0), x[2].append(g)
    for size, (n, w, g) in sorted(per.items()):
        mean, lo, hi, G = ratio_ci(np.array(n), np.array(w), np.array(g))
        res[str(size)] = {"diff": mean, "lo": lo, "hi": hi, "games": G, "parlays": len(n)}
        print(f"{size} legs: {mean:+.5f} [{lo:+.5f}, {hi:+.5f}] games={G} parlays={len(n)}")
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--hist", type=Path, required=True)
    ap.add_argument("what", choices=("links", "judge"))
    a = ap.parse_args()
    {"links": links, "judge": judge}[a.what](a.hist)


if __name__ == "__main__":
    main()
