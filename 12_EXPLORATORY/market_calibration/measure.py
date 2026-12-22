"""W170.1 steps 2-3: calibration and net-at-touch per family x price bucket x horizon, BH q=0.10, game-clustered. EXPLORATORY.

usage: measure.py            reads rows.parquet, writes results.json, charts/*.png
Two family levels are tested in ONE BH pass: sport_series-kind (NBA_PTS, NFL_SPREAD) and kind pooled over NFL/NBA/NHL
(ALL_PROP, ALL_SPREAD; sport x kind for props, e.g. NBA_PROP). MLB 2026 postseason stays in its own MLB_ families.
"""
import json
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "exec_backfill"), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from backfill import fee_of  # noqa: E402

EDGES = [0.0, 0.1, 0.25, 0.4, 0.6, 0.75, 0.9, 1.0]
LABELS = [f"{a:g}-{b:g}" for a, b in zip(EDGES, EDGES[1:])]
HORIZONS = ["24h", "6h", "2h", "30m"]
MAX_SPREAD = 0.10   # a wider book's mid is not a price (same rule as H-EDGE-5); excluded rows are counted
MIN_GAMES, MIN_EXPECTED = 20, 5.0   # outcome-independent: sum(mid) and sum(1-mid) both >= 5
CONTRACTS, BOOT, Q = 100, 4000, 0.10


@lru_cache(maxsize=None)
def fee_pc(series: str, price: float) -> float:
    f = fee_of(series, price, CONTRACTS, "taker")
    if f is None:
        raise ValueError(f"no fee for {series} {price}")
    return f / CONTRACTS


def load():
    rows, wide = [], 0
    for r in pq.read_table(HERE / "rows.parquet").to_pylist():
        if r["spread"] > MAX_SPREAD + 1e-9:
            wide += 1
            continue
        mid, half = r["mid"], r["spread"] / 2
        ask, bid = round(mid + half, 4), round(mid - half, 4)
        r["bucket"] = min(int(np.searchsorted(EDGES, mid, side="right")) - 1, len(LABELS) - 1)
        r["diff"] = r["y"] - mid
        r["yes"] = r["y"] - ask - fee_pc(r["series"], ask)
        r["no"] = bid - r["y"] - fee_pc(r["series"], round(1 - bid, 4))
        r["yes_mid"] = r["y"] - mid - fee_pc(r["series"], mid)
        r["no_mid"] = mid - r["y"] - fee_pc(r["series"], round(1 - mid, 4))
        r["month"] = r["start_ts"][:7]
        rows.append(r)
    return rows, wide


def family_names(r) -> list:
    sport, kind, stem = r["sport"], r["family"], r["series"][2 + len(r["sport"]):]
    if sport == "MLB":
        return [f"MLB_{kind}"]
    if kind == "PROP":
        return [f"{sport}_{stem}", f"{sport}_PROP", "ALL_PROP"]
    return [f"{sport}_{kind}", f"ALL_{kind}"]


class Cell:
    def __init__(self, rows):
        _, self.g = np.unique([r["game"] for r in rows], return_inverse=True)
        self.G = int(self.g.max()) + 1
        self.n = np.bincount(self.g).astype(float)
        self.N = len(rows)
        self.rows = rows

    def col(self, k):
        return np.array([r[k] for r in self.rows], float)

    def est(self, k):
        """(mean, cluster-robust se) of column k, clusters = games."""
        s = np.bincount(self.g, weights=self.col(k))
        mean = s.sum() / self.N
        if self.G < 2:
            return mean, float("nan")
        se = float(np.sqrt(self.G / (self.G - 1) * ((s - mean * self.n) ** 2).sum()) / self.N)
        return mean, se

    def boot(self, k, rng):
        s = np.bincount(self.g, weights=self.col(k))
        i = rng.integers(0, self.G, (BOOT, self.G))
        b = s[i].sum(1) / self.n[i].sum(1)
        return [float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]


def bh(pvals: list) -> list:
    """Benjamini-Hochberg at Q; returns a reject flag per input p."""
    order = np.argsort(pvals)
    m = len(pvals)
    k = 0
    for rank, i in enumerate(order, 1):
        if pvals[i] <= Q * rank / m:
            k = rank
    out = [False] * m
    for i in order[:k]:
        out[i] = True
    return out


def measure(rows):
    groups = defaultdict(list)
    for r in rows:
        for f in family_names(r):
            groups[(f, r["bucket"], r["horizon"])].append(r)
    rng = np.random.default_rng(1701)
    cells = []
    for (fam, b, h), rs in sorted(groups.items()):
        c = Cell(rs)
        mids = c.col("mid")
        d = {"family": fam, "bucket": LABELS[b], "b": b, "horizon": h, "n": c.N, "games": c.G,
             "mid": float(mids.mean()), "realized": float(c.col("y").mean()), "spread": float(c.col("spread").mean()),
             "testable": bool(c.G >= MIN_GAMES and mids.sum() >= MIN_EXPECTED and (1 - mids).sum() >= MIN_EXPECTED)}
        for k in ("diff", "yes", "no", "yes_mid", "no_mid"):
            d[k], se = c.est(k)
            if d["testable"] and se > 0 and k in ("diff", "yes", "no"):
                t = d[k] / se
                d[f"p_{k}"] = float(2 * stats.t.sf(abs(t), c.G - 1) if k == "diff" else stats.t.sf(t, c.G - 1))
        if d["testable"]:
            d["ci_diff"] = c.boot("diff", rng)
            d["ci_yes"] = c.boot("yes", rng)
            d["ci_no"] = c.boot("no", rng)
        cells.append(d)
    cal = [d for d in cells if "p_diff" in d]
    for d, rej in zip(cal, bh([d["p_diff"] for d in cal])):
        d["bh_cal"] = rej
    net = [(d, s) for d in cells for s in ("yes", "no") if f"p_{s}" in d]
    for (d, s), rej in zip(net, bh([d[f"p_{s}"] for d, s in net])):
        d[f"bh_{s}"] = bool(rej and d[f"ci_{s}"][0] > 0)
    return cells, groups, len(cal), len(net)


def murphy(rows):
    """Brier of the mid and its Murphy decomposition on the seven buckets (within-bucket term left as the remainder)."""
    out = []
    groups = defaultdict(list)
    for r in rows:
        for f in family_names(r):
            groups[(f, r["horizon"])].append(r)
    for (f, h), rs in sorted(groups.items()):
        y = np.array([r["y"] for r in rs], float)
        p = np.array([r["mid"] for r in rs], float)
        b = np.array([r["bucket"] for r in rs])
        rel = res = 0.0
        for k in np.unique(b):
            m = b == k
            rel += m.mean() * (p[m].mean() - y[m].mean()) ** 2
            res += m.mean() * (y[m].mean() - y.mean()) ** 2
        out.append({"family": f, "horizon": h, "n": len(rs), "games": len({r["game"] for r in rs}),
                    "brier": float(((p - y) ** 2).mean()), "reliability": float(rel), "resolution": float(res),
                    "uncertainty": float(y.mean() * (1 - y.mean()))})
    return out


def splits(rs, side):
    out = {}
    for name, key in (("month", "month"), ("sport", "sport"), ("series", "series")):
        g = defaultdict(list)
        for r in rs:
            g[r[key]].append(r)
        out[name] = {}
        for k, v in sorted(g.items()):
            c = Cell(v)
            out[name][k] = {"n": c.N, "games": c.G, "net": c.est(side)[0], "diff": c.est("diff")[0]}
    return out


def charts(cells):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fams = sorted({d["family"] for d in cells if d["family"].split("_")[1] in ("GAME", "SPREAD", "TOTAL", "TEAMTOTAL", "PROP", "PERIOD")})
    ink, grid, blue = "#52514e", "#e4e3df", "#2a78d6"
    made = []
    for f in fams:
        sub = [d for d in cells if d["family"] == f and d["testable"]]
        if not sub:
            continue
        top = max(max(abs(x) for x in d["ci_diff"]) for d in sub)
        top = min(max(0.1, round(top + 0.02, 2)), 0.6)
        fig, axes = plt.subplots(1, 4, figsize=(13, 3.4), sharey=True)
        for ax, h in zip(axes, HORIZONS):
            pts = [d for d in sub if d["horizon"] == h]
            ax.axhline(0, color=ink, lw=1)
            for d in pts:
                ax.plot([d["mid"]] * 2, d["ci_diff"], color=blue, lw=2)
                ax.plot(d["mid"], d["diff"], "o", ms=8, color=blue, mec="white", mew=1.5)
            if not pts:
                ax.text(0.5, 0, "too few games", ha="center", va="bottom", color=ink, fontsize=9)
            ax.set_title(f"{h} before start" + (f"  (games {max(d['games'] for d in pts)})" if pts else ""), fontsize=10, color=ink)
            ax.set_xlim(0, 1)
            ax.set_ylim(-top, top)
            ax.set_xlabel("mean mid price", color=ink, fontsize=9)
            ax.grid(color=grid, lw=0.8)
            ax.tick_params(colors=ink, labelsize=8)
            for s in ax.spines.values():
                s.set_visible(False)
        axes[0].set_ylabel("realized rate minus mid (95% CI)", color=ink, fontsize=9)
        fig.suptitle(f"{f}: market calibration (0 = calibrated; above 0 = YES underpriced). EXPLORATORY", fontsize=11, color="#0b0b0b")
        fig.tight_layout()
        p = safe_out(HERE / "charts" / f"reliability_{f}.png")
        fig.savefig(p, dpi=100)
        plt.close(fig)
        made.append(p.name)
    return made


def main():
    rows, wide = load()
    cells, groups, m_cal, m_net = measure(rows)
    surv = []
    for d in cells:
        for s in ("yes", "no"):
            if d.get(f"bh_{s}"):
                surv.append({**{k: d[k] for k in ("family", "bucket", "horizon", "n", "games", "mid", "realized", "spread", "diff", "ci_diff")},
                             "side": s.upper(), "net": d[s], "ci": d[f"ci_{s}"], "p": d[f"p_{s}"], "net_at_mid": d[f"{s}_mid"],
                             "splits": splits(groups[(d["family"], d["b"], d["horizon"])], s)})
    res = {"label": "EXPLORATORY", "rows_used": len(rows), "rows_wide_spread_excluded": wide, "cells": len(cells),
           "tests_calibration": m_cal, "tests_net": m_net, "survivors_net": surv,
           "survivors_calibration": [d for d in cells if d.get("bh_cal")], "all_cells": cells, "murphy": murphy(rows)}
    safe_out(HERE / "results.json").write_text(json.dumps(res, separators=(",", ":")))
    print("rows", len(rows), "wide", wide, "cells", len(cells), "tests", m_cal, m_net)
    print("charts", len(charts(cells)))
    print("NET survivors", len(surv))
    for x in surv:
        print(f"{x['family']:16} {x['bucket']:9} {x['horizon']:4} {x['side']:3} n={x['n']:6} G={x['games']:4} mid={x['mid']:.3f} real={x['realized']:.3f} "
              f"net={x['net']:+.4f} [{x['ci'][0]:+.4f},{x['ci'][1]:+.4f}] mid_net={x['net_at_mid']:+.4f} p={x['p']:.2g}")
    print("CAL survivors", len(res["survivors_calibration"]))
    for x in res["survivors_calibration"]:
        print(f"{x['family']:16} {x['bucket']:9} {x['horizon']:4} n={x['n']:6} G={x['games']:4} mid={x['mid']:.3f} diff={x['diff']:+.4f} "
              f"[{x['ci_diff'][0]:+.4f},{x['ci_diff'][1]:+.4f}] yes={x['yes']:+.4f} no={x['no']:+.4f} p={x['p_diff']:.2g}")


if __name__ == "__main__":
    main()
