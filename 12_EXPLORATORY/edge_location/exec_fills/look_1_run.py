#!/usr/bin/env python3
"""H-EXEC-4 look 1 (W137.5): applies PREREG sections 4-5 on top of the frozen exec_fills.py (imported, not edited).
Per cell: n, t = n / n_target, Lan-DeMets O'Brien-Fleming one-sided spent alpha at t, the game-clustered bootstrap interval at that spent
level (two-sided level = 2 * alpha_t, so the lower bound is the one-sided bound), verdict. Named lead = 2-6 h, all arms pooled, n_target 310.
Input: recs file (look_1_recs.json = one JSON record per line; .jsonl is gitignored) built from the exec_fills_export box result (see LOOK_1.md)."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import exec_fills as ef  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from statistics import NormalDist  # noqa: E402

N = NormalDist()
N_TARGET_CELL, N_TARGET_LEAD = 1238, 310


def obf_alpha(t: float) -> float:
    return min(0.05, 2 - 2 * N.cdf(N.inv_cdf(1 - 0.025) / math.sqrt(t)))


def judge(g: dict, n: int, target: int) -> dict:
    t = min(1.0, n / target)
    a = obf_alpha(t)
    m, lo, hi = cluster_bootstrap(g, 2000, ef.SEED, min(0.999, 2 * a))
    return {"n": n, "games": len(g), "t": round(t, 4), "alpha_spent": a, "net": m, "lo": lo, "hi": hi}


def main(recs_path: str, out: str) -> None:
    recs = [json.loads(l) for l in open(recs_path) if l.strip()]
    _, fwd = ef.split_by_cut(recs)
    by, lead = defaultdict(lambda: defaultdict(list)), defaultdict(list)
    for r in fwd:
        v = ef.net_of(r)
        if v is None:
            continue
        by[ef.cell_of(r)][ef.game_of(r)].append(v)
        if ef.bucket(r.get("hours")) == "2-6h":
            lead[ef.game_of(r)].append(v)
    rows = []
    for k, g in sorted(by.items()):
        n = sum(len(v) for v in g.values())
        j = judge(g, n, N_TARGET_CELL)
        j.update(arm=k[0], series=k[1], bucket=k[2], judgeable=n >= 10 and len(g) >= 5)
        j["result"] = ("not judged (below n)" if not j["judgeable"] else "supports" if j["lo"] > 0 else "does not support (interval below zero)" if j["hi"] < 0 else "continue (interval spans zero)")
        rows.append(j)
    n_l = sum(len(v) for v in lead.values())
    L = judge(lead, n_l, N_TARGET_LEAD)
    L["result"] = "supports" if L["lo"] > 0 else "does not support (interval below zero)" if L["hi"] < 0 else "continue (interval spans zero)"
    allg = defaultdict(list)
    for g in by.values():
        for k, v in g.items():
            allg[k] += v
    P = judge(allg, sum(len(v) for v in allg.values()), 3436)
    with open(safe_out(out), "w") as fh:
        json.dump({"cells": rows, "named_lead": L, "all_pooled": P}, fh, indent=1)
    print(json.dumps({"lead": L, "pooled": P}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
