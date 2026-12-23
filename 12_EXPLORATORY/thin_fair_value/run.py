"""W171.4: fair value for a thin rung from the liquid rungs beside it (see SPEC.md). EXPLORATORY. `python run.py` writes results.json."""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import blend, money  # noqa: E402
from prediction_market_bot.quant.ladder import fit_normal  # noqa: E402

CUT = "2026-12-01"
THIN, LIQ, B = 0.05, 0.02, 10000
NO_LADDER = ("2D", "3D", "GAME", "F3", "F5", "F7")


def clip(p):
    return min(max(float(p), 0.005), 0.995)


def load():
    d = pd.read_parquet(HERE.parent / "market_calibration" / "rows.parquet")
    d["spread"], d["mid"] = d.spread.round(4), d.mid.round(4)
    parts = d.ticker.str.split("-")
    ent, x = [], []
    for series, p in zip(d.series, parts):
        if series.endswith(NO_LADDER):
            ent.append(None), x.append(np.nan)
        elif len(p) == 4:  # player prop: entity, strike
            ent.append(p[2]), x.append(int(p[3]) - 0.5)
        else:  # TEAMn or n
            head = p[2].rstrip("0123456789")
            ent.append(head), x.append(int(p[2][len(head):]) - 0.5)
    d["ent"], d["x"] = ent, x
    d["train"] = d.start_ts < CUT
    return d.reset_index(drop=True)


def ladder_fair(x, pts):
    """pts: [(x, mid, stale)] liquid rungs excluding the target. Returns (fair, how, max neighbour stale) or None."""
    below = [p for p in pts if p[0] < x]
    above = [p for p in pts if p[0] > x]
    if below and above:
        a, b = max(below), min(above)
        za, zb = norm.ppf(clip(a[1])), norm.ppf(clip(b[1]))
        return clip(norm.cdf(za + (zb - za) * (x - a[0]) / (b[0] - a[0]))), "interp", max(a[2], b[2])
    used = [p for p in pts if 0.03 <= p[1] <= 0.97]
    f = fit_normal([(p[0], p[1]) for p in used])
    if f is None:
        return None
    s = 1 - norm.cdf((x - f["mu"]) / f["sigma"])
    if below:
        s = min(s, max(below)[1])
    if above:
        s = max(s, min(above)[1])
    return clip(s), "extrap", max(p[2] for p in used)


def fit_marginal(rungs, min_pts):
    used = [p for p in rungs if 0.03 <= p[1] <= 0.97]
    f = fit_normal([(p[0], p[1]) for p in used], min_pts=min_pts) if len(used) >= min_pts else None
    return None if f is None else (f["mu"], f["sigma"], max(p[2] for p in used))


def build(d):
    """One record per (row, method) that has a fair value; unfilled rows are counted."""
    recs, unfilled = [], Counter()
    liq = d[(d.spread <= LIQ) & d.ent.notna()]
    lad = defaultdict(list)
    for r in liq.itertuples():
        lad[(r.game, r.horizon, r.series, r.ent)].append((r.x, r.mid, r.stale_s))

    def kind(r):
        return "thin" if r.spread >= THIN else "liquid" if r.spread <= LIQ else None

    def add(i, method, k, got):
        recs.append((i, method, k, got[0], got[1], got[2]))

    for r in d.itertuples():
        k = kind(r)
        if k is None:
            continue
        pts = [p for p in lad.get((r.game, r.horizon, r.series, r.ent), []) if p[0] != r.x] if r.ent is not None else []
        got = ladder_fair(r.x, pts) if pts else None
        if got:
            add(r.Index, "ladder", k, got)
        else:
            unfilled[f"{r.series}|ladder|{k}"] += 1

    # team totals from the game total and the spread rungs
    teams = defaultdict(set)
    for r in d[d.series.str.endswith(("TEAMTOTAL", "SPREAD"))].itertuples():
        if "F5" not in r.series:
            teams[r.game].add(r.ent)
    tot, mar = defaultdict(list), defaultdict(list)
    for r in liq[liq.series.str.endswith(("NBATOTAL", "NFLTOTAL", "NHLTOTAL", "MLBTOTAL"))
                 & ~liq.series.str.endswith("TEAMTOTAL")].itertuples():
        tot[(r.game, r.horizon)].append((r.x, r.mid, r.stale_s))
    for r in liq[liq.series.isin(["KXNBASPREAD", "KXNFLSPREAD", "KXNHLSPREAD", "KXMLBSPREAD"])].itertuples():
        ref = min(teams[r.game])
        mar[(r.game, r.horizon)].append((r.x, r.mid, r.stale_s) if r.ent == ref else (-r.x, 1 - r.mid, r.stale_s))
    fits = {}
    for r in d[d.series.str.endswith("TEAMTOTAL")].itertuples():
        k = kind(r)
        if k is None:
            continue
        key = (r.game, r.horizon)
        if key not in fits:
            fits[key] = (fit_marginal(tot.get(key, []), 3), fit_marginal(mar.get(key, []), 3))
        t, m = fits[key]
        if t is None or m is None or len(teams[r.game]) != 2:
            unfilled[f"{r.series}|tt_cross|{k}"] += 1
            continue
        mu = (t[0] + (m[0] if r.ent == min(teams[r.game]) else -m[0])) / 2
        sd = np.hypot(t[1], m[1]) / 2
        add(r.Index, "tt_cross", k, (clip(1 - norm.cdf((r.x - mu) / sd)), "cross", max(t[2], m[2])))

    # points+rebounds+assists from the three ladders
    parts = {}
    pra, idx = d[(d.series == "KXNBAPRA") & ((d.spread >= THIN) | (d.spread <= LIQ))], []
    for r in pra.itertuples():
        key = (r.game, r.horizon, r.ent)
        if key not in parts:
            parts[key] = [fit_marginal(lad.get((r.game, r.horizon, s, r.ent), []), 2) for s in ("KXNBAPTS", "KXNBAREB", "KXNBAAST")]
        f = parts[key]
        if None in f:
            unfilled[f"KXNBAPRA|pra_parts|{kind(r)}"] += 1
            continue
        sds = [a[1] for a in f]
        v = sum(s * s for s in sds)
        cross = sum(sds) ** 2 - v  # 2 * sum of pairwise products
        idx.append((r.Index, kind(r), sum(a[0] for a in f), v, cross, max(a[2] for a in f), r.x, r.mid, r.train))
    tr = [q for q in idx if q[1] == "liquid" and q[8]]
    mu, v, cross, x, mid = (np.array([q[j] for q in tr]) for j in (2, 3, 4, 6, 7))
    grid = np.arange(-0.30, 0.801, 0.01)
    sse = [((1 - norm.cdf((x - mu) / np.sqrt(np.maximum(v + rho * cross, 1.0))) - mid) ** 2).sum() for rho in grid]
    rho = float(grid[int(np.argmin(sse))])
    for i, k, m_, v_, c_, st, x_, _, _ in idx:
        add(i, "pra_parts", k, (clip(1 - norm.cdf((x_ - m_) / np.sqrt(max(v_ + rho * c_, 1.0)))), "parts", st))
    f = pd.DataFrame(recs, columns=["i", "method", "kind", "fair", "how", "nb_stale"])
    f = f.join(d, on="i")
    return f, unfilled, {"rho": round(rho, 2), "rho_rows": len(tr)}


def boot(values, games, seed=171):
    """Game bootstrap of a per-row mean: (mean, lo5, hi95, share of resamples <= 0)."""
    g = pd.DataFrame({"g": games, "v": values}).groupby("g").v.agg(["sum", "size"])
    s, n = g["sum"].to_numpy(), g["size"].to_numpy()
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for a in range(0, B, 500):
        pick = rng.integers(0, len(s), size=(min(500, B - a), len(s)))
        out[a:a + len(pick)] = s[pick].sum(1) / n[pick].sum(1)
    lo, hi = np.quantile(out, [0.05, 0.95])
    return float(s.sum() / n.sum()), float(lo), float(hi), float((1 + (out <= 0).sum()) / (B + 1))


def ll(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def blend_cell(c):
    tr, ju = c[c.train], c[~c.train]
    out = {"train_n": len(tr), "train_games": tr.game.nunique(), "judge_n": len(ju), "judge_games": ju.game.nunique()}
    if out["train_games"] < 15 or out["judge_games"] < 15:
        return out
    w = blend.fit_w(zip(tr.game, tr.mid, tr.fair, tr.y))
    p = ju.mid + w * (ju.fair - ju.mid)
    gain = (ll(ju.mid.to_numpy(), ju.y.to_numpy()) - ll(p.to_numpy(), ju.y.to_numpy()))
    m, lo, hi, pv = boot(gain, ju.game.to_numpy())
    out.update(w=w, gain=m, lo=lo, hi=hi, p=pv if w > 0 else 1.0)
    return out


def trades(c):
    """Judge-set trades: one per ticker, earliest horizon that qualifies."""
    ju = c[~c.train].copy()
    if not len(ju):
        return ju
    ju["yes"] = ju.fair > ju.mid
    ju["touch"] = np.where(ju.yes, ju.mid + ju.spread / 2, 1 - ju.mid + ju.spread / 2).round(4)
    ju = ju[(ju.touch > 0) & (ju.touch < 1)]
    ju["fee"] = [money.fee(s, float(q), 100) / 100 for s, q in zip(ju.series, ju.touch)]
    ju = ju[(ju.fair - ju.mid).abs() > ju.spread / 2 + ju.fee]
    ju["order"] = ju.horizon.map({"24h": 0, "6h": 1, "2h": 2, "30m": 3})
    ju = ju.sort_values("order").drop_duplicates("ticker")
    pay = np.where(ju.yes, ju.y, 1 - ju.y)
    q = np.where(ju.yes, ju.mid, 1 - ju.mid)
    ju["net"] = pay - ju.touch - ju.fee
    ju["net_mid"] = pay - q - [money.fee(s, float(v), 100, side="maker") / 100 for s, v in zip(ju.series, q)]
    ju["night"] = (pd.to_datetime(ju.start_ts) - pd.Timedelta(hours=10)).dt.date
    return ju


def money_cell(c, sport_nights):
    t = trades(c)
    if not len(t):
        return {"trades": 0}
    out = {"trades": len(t), "games": int(t.game.nunique()), "per_night": round(len(t) / sport_nights, 1), "yes_share": round(float(t.yes.mean()), 2)}
    for name in ("net", "net_mid"):
        m, lo, hi, _ = boot(t[name].to_numpy(), t.game.to_numpy())
        out[name] = [m, lo, hi]
    return out


def bh(cells, q=0.10):
    tested = sorted((c["blend"]["p"], k) for k, c in cells.items() if "p" in c["blend"])
    cut = max([i for i, (p, _) in enumerate(tested, 1) if p <= q * i / len(tested)], default=0)
    return {k for _, k in tested[:cut]}, len(tested)


def main():
    d = load()
    f, unfilled, meta = build(d)
    nights = {s: (pd.to_datetime(g.start_ts) - pd.Timedelta(hours=10)).dt.date.nunique() for s, g in d[~d.train].groupby("sport")}
    thin_total = d[d.spread >= THIN].groupby("series").size().to_dict()
    fresh = f[(f.stale_s < 300) & (f.nb_stale < 300)]
    views = {"all": f, "fresh": fresh, "h2_30": f[f.horizon.isin(["2h", "30m"])], "cap10": f[(f.kind != "thin") | (f.spread <= 0.10)]}
    res = {"meta": meta | {"nights": nights}, "unfilled": dict(unfilled), "thin_total": thin_total, "views": {}}
    for vname, v in views.items():
        cells = {}
        for (series, method), c in v[v.kind == "thin"].groupby(["series", "method"]):
            cells[f"{series}|{method}"] = {"blend": blend_cell(c), "money": money_cell(c, nights.get(c.sport.iloc[0], 1)),
                                           "filled": len(c), "how": c[~c.train].how.value_counts().to_dict()}
        control = {}
        if vname in ("all", "fresh"):
            for (series, method), c in v[v.kind == "liquid"].groupby(["series", "method"]):
                control[f"{series}|{method}"] = blend_cell(c)
        passed, m = bh(cells)
        for k, c in cells.items():
            b, mo = c["blend"], c["money"]
            c["bh"] = k in passed
            c["survives"] = bool(c["bh"] and b.get("lo", -1) > 0 and "net" in mo and mo["net"][0] > 0 and mo["net"][1] > 0)
        res["views"][vname] = {"tested": m, "cells": cells, "control": control}
        print(vname, "tested", m, "bh", len(passed), "survive", [k for k, c in cells.items() if c["survives"]], flush=True)
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1, default=float))


def hand(cell, n=20):
    """Print n judge trades of a cell with the rung's quotes at every horizon and the liquid neighbours used."""
    d = load()
    f, _, _ = build(d)
    series, method = cell.split("|")
    t = trades(f[(f.kind == "thin") & (f.series == series) & (f.method == method)])
    for r in t.loc[random.Random(171).sample(list(t.index), min(n, len(t)))].sort_values("ticker").itertuples():
        own = d[d.ticker == r.ticker].set_index("horizon")
        path = " ".join(f"{h}:{own.mid[h]:.3f}/{own.spread[h]:.2f}" for h in ("24h", "6h", "2h", "30m") if h in own.index)
        nb = d[(d.game == r.game) & (d.horizon == r.horizon) & (d.series == r.series) & (d.ent == r.ent)].sort_values("x")
        near = " ".join(f"{int(x + .5)}:{m:.3f}{'*' if s > LIQ else ''}" for x, m, s in zip(nb.x, nb.mid, nb.spread) if x != r.x)
        print(f"{r.ticker.split('-', 1)[1]} @{r.horizon} {'YES' if r.yes else 'NO'} mid {r.mid:.3f} sp {r.spread:.2f} fair {r.fair:.3f} {r.how} "
              f"y={r.y} net {r.net:+.3f}\n    own {path}\n    nbrs {near}")


if __name__ == "__main__":
    hand(sys.argv[1]) if len(sys.argv) > 1 else main()
