"""W186.1 step 5: the judged version (SPEC.md) walked forward. Reads _cache/games.csv and changes.csv (change_data.py)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parents[1] / "src"), str(HERE.parents[0])]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

g = pd.read_csv(HERE / "_cache" / "games.csv")
c = pd.read_csv(HERE / "_cache" / "changes.csv")
k_c = c[c.is_known == 1].assign(n=1).groupby("game_id").sign.sum()
g["flat_x"] = g.game_id.map(k_c).fillna(0)


def walk(x):
    """price = known - k*x, k fitted on earlier seasons' games with x != 0."""
    out, ks = g.known.copy(), {}
    for s in range(2018, 2027):
        f = g[(g.season < s) & (x != 0)]
        xf = x[f.index]
        ks[s] = float(-(xf * (f.y - f.known)).sum() / (xf ** 2).sum())
        out[g.season == s] = g.known[g.season == s] - ks[s] * x[g.season == s]
    return out, ks


g["judged"], ks = walk(g.drop_known)
g["flat"], kf = walk(g.flat_x)
w = g[g.season >= 2018]
rmse = lambda s, k: float(np.sqrt(np.mean((s.y - s[k]) ** 2)))


def diff(s, k, base="today"):
    """Mean difference in squared miss, k minus base, with the 90% interval over season-weeks."""
    d = ((s.y - s[k]) ** 2 - (s.y - s[base]) ** 2).to_numpy()
    by_week = {}
    for key, v in zip((s.season * 100 + s.week).to_numpy(), d):
        by_week.setdefault(int(key), []).append(float(v))
    m, lo, hi = cluster_bootstrap(by_week, b=10000, seed=186, alpha=0.10)
    return m, f"[{lo:+.3f}, {hi:+.3f}]"


print("k by season (multiple of the drop):", {s: round(v, 3) for s, v in ks.items()})
print("flat points by season:", {s: round(v, 3) for s, v in kf.items()})
ch = w[w.changes > 0]
sets = {"change games 2018-26": ch, "all games": w, "change, to 10-31-2026": ch[ch.gameday < "2026-11-01"],
        "change 2024-26": ch[ch.season >= 2024], "change 2018-23": ch[ch.season < 2024], "with a dated change": ch[ch.known_changes > 0],
        "change 2022-26": ch[ch.season >= 2022]}
for name, s in sets.items():
    print(f"\n{name} n={len(s)}  miss: " + "  ".join(f"{k} {rmse(s, k):.3f}" for k in ("today", "known", "judged", "flat", "close")))
    for k in ("judged", "known", "flat"):
        m, r = diff(s, k)
        print(f"  {k:7s} - today, squared: {m:+.3f}  90% {r}")
if "--save" in sys.argv:
    g.to_csv(safe_out(HERE / "_cache" / "scored.csv"), index=False, float_format="%.4f")
