"""W180.5: the judge. Log loss of the four events, each version minus base, paired by skater-game, clustered by game, Holm over the four.

    python3 score.py OUT.md BASE.pkl NAME=OTHER.pkl [...]
"""
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

EVENTS = (("1+ goal", "p_g1", lambda d: d.goals >= 1), ("1+ assist", "p_a1", lambda d: d.assists >= 1),
          ("1+ point", "p_p1", lambda d: d.goals + d.assists >= 1), ("2+ points", "p_p2", lambda d: d.goals + d.assists >= 2))
KEY = ["gid", "team", "pid"]


def loss(d):
    out = {}
    for name, col, y in EVENTS:
        p = np.clip(d[col].to_numpy(), 1e-4, 1 - 1e-4)
        t = y(d).to_numpy()
        out[name] = -np.where(t, np.log(p), np.log1p(-p))
    return pd.DataFrame(out, index=d.index)


def compare(base, other):
    """One row per event: difference in log loss x1000 (negative = better), 90% game-clustered interval, one-sided p (cluster-robust z)."""
    base, other = base.set_index(KEY).sort_index(), other.set_index(KEY).sort_index()
    if not base.index.equals(other.index):
        raise ValueError("versions scored different skater-games")
    a, b, gid = loss(base), loss(other), base.index.get_level_values("gid")
    rows = []
    for name, col, y in EVENTS:
        diff = (b[name] - a[name]) * 1000
        by = diff.groupby(gid)
        s, n = by.sum(), by.size()
        mean = float(diff.mean())
        se = float(np.sqrt(((s - n * mean) ** 2).sum()) / len(diff))
        _m, lo, hi = cluster_bootstrap({g: v.tolist() for g, v in by}, b=1000, seed=0, alpha=0.10)
        rows.append(dict(event=name, base=float(a[name].mean()), new=float(b[name].mean()), diff=mean, lo=lo, hi=hi,
                         p=1 - NormalDist().cdf(-mean / se) if se else 1.0, got=float(y(base).mean()),
                         exp_base=float(base[col].mean()), exp_new=float(other[col].mean())))
    for r, h in zip(rows, holm([r["p"] for r in rows])):
        r["p_holm"] = h["p_adj"]
    return rows


if __name__ == "__main__":
    out, base = sys.argv[1], pd.read_pickle(sys.argv[2])
    lines = []
    for arg in sys.argv[3:]:
        name, f = arg.split("=", 1)
        other = pd.read_pickle(f)
        parts = [("all judged", base, other)] + [(f"season {s}", base[base.season == s], other[other.season == s]) for s in sorted(base.season.unique())]
        for label, b, o in parts:
            lines.append(f"\n**{name} — {label}: {len(b)} skater-games, {b.gid.nunique()} games** (difference x1000, below zero = better than base)\n")
            lines.append("| event | base log loss | new | diff | 90% interval | Holm p | happened | base expects | new expects |\n|---|---|---|---|---|---|---|---|---|")
            for r in compare(b, o):
                lines.append(f"| {r['event']} | {r['base']:.5f} | {r['new']:.5f} | {r['diff']:+.3f} | [{r['lo']:+.3f}, {r['hi']:+.3f}] | {r['p_holm']:.4f} | "
                             f"{r['got']:.4f} | {r['exp_base']:.4f} | {r['exp_new']:.4f} |")
    safe_out(Path(out).resolve()).write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
