"""W185.2: the step table, the shuffle and the leaves. ``python3.11 steps.py <raw dir>`` from the repo root (SPEC.md)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from table import HERE, table
import resting
from _fence import safe_out
from prediction_market_bot.quant.variance import partial_pool

FLOOR = 400
STEPS = {"S1": ["stat", "spread"], "S2": ["stat", "spread", "gap"], "S3": ["stat", "spread", "gap", "sure", "hours"],
         "price": ["stat", "spread", "price"], "star": ["stat", "spread", "star"]}


def bins(d: pd.DataFrame, level: str, medians: dict) -> pd.Series:
    if level == "stat":
        return d.stat
    if level == "spread":
        return pd.Series(np.where(d.spread < .04 - 1e-9, "<4c", ">=4c"), d.index)
    if level == "gap":
        return pd.Series(np.select([d.gap <= -.03, d.gap >= .03], ["under", "over"], "within"), d.index)
    if level == "sure":
        return pd.Series(np.where(d.sure <= d.stat.map(medians), "sure", "unsure"), d.index)
    if level == "hours":
        return pd.Series(np.where(d.hours < 4.45, "<4.45", ">=4.45"), d.index)
    if level == "price":
        return pd.Series(np.where(d.mid < .35, "<35", ">=35"), d.index)
    return pd.Series(np.where(d.star, "star out", "no star out"), d.index)


def node_se(t: pd.DataFrame) -> float:
    """Clustered by game, never under the independent-rows error (W183.3's floor)."""
    return max(resting.se_clustered(t, "worth"), float(t.worth.std(ddof=1)) / math.sqrt(len(t)))


def fit(train: pd.DataFrame, levels: list) -> dict:
    """{path: {value, se, orders, games, leaf}} for the orders in ``train``; every child of a split holds FLOOR orders."""
    medians = train.groupby("stat").sure.median().to_dict()
    keys = {lv: bins(train, lv, medians) for lv in levels}
    root = dict(value=float(train.worth.mean()), se=node_se(train), orders=len(train), games=int(train.game.nunique()), leaf=True, raw=float(train.worth.mean()))
    tree, open_ = {(): root}, [((), train)]
    for lv in levels:
        kids = []
        for path, t in open_:
            parts = [(path + (str(k),), c) for k, c in t.groupby(keys[lv].loc[t.index])]
            if len(parts) > 1 and min(len(c) for _, c in parts) >= FLOOR:
                tree[path]["leaf"] = False
                tree[path]["split"] = lv
                kids += parts
        if not kids:
            open_ = []
            continue
        resid = {p: (float(c.worth.mean()) - tree[p[:-1]]["value"], node_se(c)) for p, c in kids}
        pooled = {c["cell"]: c for c in partial_pool(resid)["cells"]}
        for p, c in kids:
            up, got = tree[p[:-1]], pooled[p]
            tree[p] = dict(value=up["value"] + got["shrunk"], se=math.hypot(got["post_se"], got["B"] * up["se"]), orders=len(c),
                           games=int(c.game.nunique()), leaf=True, raw=float(c.worth.mean()))
        open_ = kids
    tree["medians"] = medians
    return tree


def answer(tree: dict, d: pd.DataFrame, levels: list) -> np.ndarray:
    """Whether each row's leaf rests: pooled worth minus one standard error above zero."""
    keys = {lv: bins(d, lv, tree["medians"]).to_numpy() for lv in levels}
    out = np.zeros(len(d), bool)
    order = d.order.to_numpy(bool)
    for i in np.flatnonzero(order):
        path = ()
        while not tree[path]["leaf"]:
            nxt = path + (str(keys[tree[path]["split"]][i]),)
            if nxt not in tree:
                break
            path = nxt
        out[i] = tree[path]["value"] - tree[path]["se"] > 0
    return out


def held_out(d: pd.DataFrame, levels: list) -> np.ndarray:
    out = np.zeros(len(d), bool)
    for b in range(6):
        train, test = d[(d.block != b) & d.order], d.block == b
        out[test.to_numpy()] = answer(fit(train, levels), d[test], levels)
    return out


def simple(d: pd.DataFrame) -> np.ndarray:
    return (d.order & d.stat.isin(["points", "threes"])).to_numpy()


def score(d: pd.DataFrame, rest: np.ndarray) -> dict:
    t = d[rest]
    halves = [round(100 * float((d.worth * rest)[d.block.lt(3) == h].mean()), 4) for h in (True, False)]
    return {"orders": int(rest.sum()), "per_order_c": round(100 * float(t.worth.mean()), 3) if len(t) else None,
            "per_listed_c": round(100 * float((d.worth * rest).mean()), 4), "halves_per_listed_c": halves,
            "fill": round(float(t.filled.astype(float).mean()), 3) if len(t) else None}


def paired(d: pd.DataFrame, new: np.ndarray, old: np.ndarray) -> dict:
    x = d.assign(x=100 * d.worth * (new.astype(float) - old.astype(float)))
    r = resting.ci(x, "x", alpha=.2, b=4000)
    differ = new != old
    return {"per_listed_c": r["mean"], "lo80": r["lo"], "hi80": r["hi"], "orders_differ": int(differ.sum()),
            "added": int((new & ~old).sum()), "dropped": int((old & ~new).sum()),
            "halves_c": [round(float(x.x[x.block.lt(3) == h].mean()), 4) for h in (True, False)]}


def shuffle(d: pd.DataFrame, col: str, base: np.ndarray, runs: int = 200) -> list:
    """S2 minus S1 per listed market with the gap (or v2) permuted within night and stat."""
    rng, out = np.random.default_rng(20261228), []
    groups = list(d[d.order].groupby(["date", "stat"]).indices.values())
    at = np.flatnonzero(d.order.to_numpy())
    for _ in range(runs):
        vals = d[col].to_numpy().copy()
        for g in groups:
            rows = at[g]
            vals[rows] = vals[rng.permutation(rows)]
        s = d.assign(**{col: vals})
        if col == "v2":
            s["gap"] = s.v2 - s.mid
        out.append(float((100 * d.worth * (held_out(s, STEPS["S2"]).astype(float) - base)).mean()))
    return out


def main(raw: Path) -> None:
    d = table(raw)
    assert str(d.date.max())[:10] < "2026-11-01"
    res = {"listed": len(d), "orders": int(d.order.sum()), "games": int(d.game.nunique()), "through": str(d.date.max())[:10],
           "orders_by_stat": d[d.order].stat.value_counts().to_dict(), "steps": {}, "paired": {}, "in_sample": {}}
    got = {"S0": simple(d), **{k: held_out(d, lv) for k, lv in STEPS.items()}}
    for k, rest in got.items():
        res["steps"][k] = score(d, rest)
        if k != "S0":
            tree = fit(d[d.order], STEPS[k])
            res["in_sample"][k] = score(d, answer(tree, d, STEPS[k]))
    for a, b in (("S1", "S0"), ("S2", "S1"), ("S3", "S2"), ("S3", "S0"), ("S2", "S0"), ("price", "S1"), ("star", "S1")):
        res["paired"][f"{a}-{b}"] = paired(d, got[a], got[b])
    for col in ("gap", "v2"):
        sh = shuffle(d, col, got["S1"].astype(float))
        res[f"shuffle_{col}"] = {"runs": len(sh), "median_c": round(float(np.median(sh)), 4), "p90_c": round(float(np.quantile(sh, .9)), 4),
                                 "share_at_or_above_real": round(float(np.mean(np.array(sh) >= res["paired"]["S2-S1"]["per_listed_c"] - 1e-9)), 3)}
    for k in ("S2", "S3"):
        tree = fit(d[d.order], STEPS[k])
        res[f"leaves_{k}"] = [dict(path=list(p), **{a: (round(100 * v, 3) if a in ("value", "se", "raw") else v) for a, v in n.items() if a != "split"})
                              for p, n in tree.items() if p != "medians" and n["leaf"]]
    res["overs"] = {}
    o = d[d.o_order]
    for name, t in [("all", o), ("gap>=3c", o[o.gap >= .03]), ("gap>=8c", o[o.gap >= .08]), ("gap<3c", o[o.gap < .03])]:
        r = resting.ci(t.assign(x=100 * t.o_worth), "x", alpha=.2)
        res["overs"][name] = {"orders": len(t), "fill": round(float(t.o_filled.astype(float).mean()), 3), "per_order_c": r["mean"], "lo80": r["lo"], "hi80": r["hi"],
                              "halves_c": [round(100 * float(t.o_worth[t.block.lt(3) == h].mean()), 3) for h in (True, False)]}
    safe_out(HERE / "steps.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
