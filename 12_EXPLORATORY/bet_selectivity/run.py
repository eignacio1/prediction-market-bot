"""W173.7: luck test and planted edges. SPEC.md. Run from the repo root:
PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/run.py [base|half|double]  -> out_<dep>.json"""
import json
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
import bet_rules as br  # noqa: E402
import sim  # noqa: E402

SLATES, DRAWS, SELECT = 40, 50, 20  # rule chosen on slates 0-19, reported from 20-39
WORLDS = {"fair": 0.0, "plus2": 0.02, "plus4": 0.04}
N_PLANT = 18


def one_slate(args):
    seed, dep = args
    books, skel = sim.Books(), sim.skeleton()
    s = sim.Slate(books, seed, skel)
    keys, fr, fg = skel[0], skel[1], skel[2]
    groups = [(k[0], k[1]) for k in keys]
    armable = np.flatnonzero((fr >= br.MIN_ROWS) & (fg >= br.MIN_GAMES))
    rng = np.random.default_rng(10_000 + seed)
    planted = {int(i): int(rng.integers(0, 2)) for i in rng.choice(armable, size=N_PLANT, replace=False)}
    w = s.double_weight() if dep == "double" else 0.0
    z = s.draw(rng, DRAWS, dep, w)
    bets = s.bets()
    res = {"corr": s.mean_abs_corr(dep, w), "w": w, "worlds": {}}
    for world, edge in WORLDS.items():
        p = s.p_true(planted if edge else None, edge)
        tn = s.true_net(p)
        y = s.outcomes(z, p)
        nets = s.nets(y)
        acc = {r: defaultdict(list) for r in br.RULES}
        leaf_means = []
        for d in range(DRAWS):
            st = [br.clustered_stats(x[d], s.leaf, s.game, s.n_leaf, s.n_game) for x in nets]
            mean, se, n, g = (np.stack(v, axis=1) for v in zip(*st))
            if world == "fair":
                leaf_means.append(mean)
            for r in br.RULES:
                arm, _ = br.apply_rule(r, mean, se, n, g, groups)
                idx = np.flatnonzero(arm >= 0)
                a = arm[idx]
                t = tn[idx, a]
                b = bets[idx, a]
                false = t <= 0
                hit = sum(1 for i, ai in zip(idx, a) if int(i) in planted and tn[i, ai] > 0) if edge else 0
                rec = acc[r]
                rec["armed"].append(len(idx))
                rec["false"].append(int(false.sum()))
                rec["hit"].append(hit)
                rec["S"].append(float((t * b).sum()))
                rec["bets"].append(float(b.sum()))
                rec["claimed_w"].append(float((mean[idx, a] * n[idx, a]).sum()))
                rec["claimed_n"].append(float(n[idx, a].sum()))
                rec["claimed"].append(float(mean[idx, a].mean()) if len(idx) else 0.0)
        out = {r: {k: np.asarray(v) for k, v in rec.items()} for r, rec in acc.items()}
        res["worlds"][world] = out
        if world == "fair":
            res["null_se"] = np.nanstd(np.stack(leaf_means), axis=0)
    return res


def summarise(results, idx):
    out = {}
    for world in WORLDS:
        out[world] = {}
        for r in br.RULES:
            cat = lambda k: np.concatenate([results[i]["worlds"][world][r][k] for i in idx])  # noqa: E731
            per_slate = [results[i]["worlds"][world][r]["S"].mean() for i in idx]
            armed, false, bets, S = cat("armed"), cat("false"), cat("bets"), cat("S")
            out[world][r] = {
                "armed_mean": armed.mean(), "armed_p5": np.quantile(armed, 0.05), "armed_p95": np.quantile(armed, 0.95),
                "armed_max": float(armed.max()), "p_any_armed": float((armed > 0).mean()),
                "false_mean": false.mean(), "false_share": float(false.sum() / max(armed.sum(), 1)),
                "hit_mean": cat("hit").mean(), "S": S.mean(), "S_mcse": float(np.std(per_slate, ddof=1) / np.sqrt(len(idx))),
                "bets_mean": bets.mean(), "true_net_per_bet": float(S.sum() / max(bets.sum(), 1)),
                "claimed_leaf_mean": float(cat("claimed")[armed > 0].mean()) if (armed > 0).any() else 0.0,
                "claimed_p95": float(np.quantile(cat("claimed"), 0.95)),
                "claimed_row_mean": float(cat("claimed_w").sum() / max(cat("claimed_n").sum(), 1)),
            }
    return out


if __name__ == "__main__":
    dep = sys.argv[1] if len(sys.argv) > 1 else "base"
    with Pool(6) as pool:
        results = pool.map(one_slate, [(i, dep) for i in range(SLATES)])
    out = {"dep": dep, "corr": float(np.mean([r["corr"] for r in results])), "w": float(np.mean([r["w"] for r in results])),
           "select": summarise(results, range(SELECT)), "report": summarise(results, range(SELECT, SLATES)),
           "all": summarise(results, range(SLATES))}
    here = Path(__file__).resolve().parent
    safe_out(here / f"out_{dep}.json").write_text(json.dumps(out, indent=1, default=float))
    if dep == "base":
        keys = sim.skeleton()[0]
        se = np.nanmean(np.stack([r["null_se"] for r in results]), axis=0)
        safe_out(here / "null_se.json").write_text(json.dumps([{"leaf": list(k), "se": [None if np.isnan(v) else round(float(v), 6) for v in row]}
                                                       for k, row in zip(keys, se)]))
    for world in WORLDS:
        print("==", world)
        for r, v in out["all"][world].items():
            print(f"{r:7s} armed {v['armed_mean']:6.1f} [{v['armed_p5']:.0f},{v['armed_p95']:.0f}] false {v['false_mean']:6.1f} "
                  f"hit {v['hit_mean']:5.2f} S {v['S']:8.2f}±{v['S_mcse']:.2f} net/bet {v['true_net_per_bet']:+.4f} claimed {v['claimed_leaf_mean']:+.4f}")
    print("corr", out["corr"], "w", out["w"])
