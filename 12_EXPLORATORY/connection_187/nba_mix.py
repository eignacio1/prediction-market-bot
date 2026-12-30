"""Pilot for 187.1 (window, 12-30): does a weight on our own NBA player price beat Kalshi's mid? 2025-26 quotes of 182.1 (read before for distance and trees, not for this mix),
with 180.1's player price as it was then (no trim fix, no volume term). Weight fitted on the first half by date, scored on the second (a first run cut at 01-20 had only 1,068 quotes to fit on: same answer). Usage: python nba_mix.py"""
import gzip
import json
from pathlib import Path

import numpy as np
import pandas as pd

d = json.load(gzip.open(Path(__file__).resolve().parents[1] / "nba_props_tree_182/quotes.json.gz"))
q = pd.DataFrame(d["rows"], columns=d["columns"])
q = q[(q.ask60 - q.bid60 <= .05) & q.played.astype(bool)].dropna(subset=["mid60", "v2", "over"])
G, S, D, P = "game", "stat", "date", "v2"
q["mid"], q["y"], q["d"] = q.mid60, q.over.astype(float), q.v2 - q.mid60
CUT = sorted(q[D].astype(str))[len(q) // 2]                       # first half of the quotes by date fits, second half scores
a, b = q[q[D].astype(str) < CUT], q[q[D].astype(str) >= CUT]
rng = np.random.default_rng(187)
print(len(a), "quotes to fit,", len(b), "to score,", b[G].nunique(), "games")
for st in ["all"] + sorted(q[S].unique()):
    x, z = (a, b) if st == "all" else (a[a[S] == st], b[b[S] == st])
    w = float((x.d * (x.y - x.mid)).sum() / (x.d ** 2).sum())
    k = min(max(w, 0), 1)
    e = (z.y - z.mid - k * z.d) ** 2 - (z.y - z.mid) ** 2
    c = z.assign(e=e).groupby(G).e.agg(["sum", "size"]).values
    bs = [(lambda t: t[:, 0].sum() / t[:, 1].sum())(c[rng.integers(0, len(c), len(c))]) for _ in range(3000)]
    print(f"{st}: weight {w:+.3f}; ours {1000 * ((z.y - z[P]) ** 2).mean():.1f}, Kalshi {1000 * ((z.y - z.mid) ** 2).mean():.1f}, mix minus Kalshi {1000 * e.mean():+.3f}",
          f"90% [{1000 * np.quantile(bs, .05):+.3f}, {1000 * np.quantile(bs, .95):+.3f}] x1000, n {len(z)}")
