"""W172.2 score: posts, fills under both queue bounds, markouts, taking. SPEC.md fixes every rule.
usage: python3 score.py            reads cache/pull.jsonl, writes posts.parquet and results.json
       python3 score.py --posts    reads the committed posts.parquet instead"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
from pull import POSTS, quote_at  # noqa: E402
from _fence import safe_out  # noqa: E402

EPS, DRAWS, SEED = 1e-9, 4000, 1722
# Fees from the 172.2 addendum (Kalshi series endpoint, 2026-12-23), per contract, unrounded. money.fee()'s table is stale
# (block 172.6 owns it). Taker 0.07 p(1-p) on every series; maker 0.0175 p(1-p) on these, zero on all others.
MAKER_FEE_SERIES = {"KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNHLGAME",
                    "KXMLBGAME"}


def fee(series, price, side):
    coef = 0.07 if side == "taker" else 0.0175 if series in MAKER_FEE_SERIES else 0.0
    return coef * price * (1 - price)


def mid_after(candles, t, k):
    q = quote_at(candles, math.ceil((t + k * 60) / 60) * 60)
    return None if q is None else (q[0] + q[1]) / 2


def posts_for(m):
    series = m["ticker"].split("-")[0]
    out = []
    for lead in POSTS:
        T = m["start"] - lead
        cancel = min(T + 1800, m["start"])
        q = quote_at(m["candles"], T)
        if lead not in m["complete"] or q is None:
            continue
        bid, ask = q
        spread = round(ask - bid, 4)
        for side in ("yes", "no"):
            yes = side == "yes"
            best_bid = round(bid if yes else 1 - ask, 4)
            value = m["value"] if yes else 1 - m["value"]
            touch = round(ask if yes else 1 - bid, 4)
            take_net = value - touch - fee(series, touch, "taker")
            for policy in ("join", "improve"):
                if policy == "improve" and spread < 0.03 - EPS:
                    continue
                b = round(best_bid + (0.01 if policy == "improve" else 0), 4)
                # prints where the taker sold into our side: [time, price of our side, contracts]
                hits = [(t, p if yes else 1 - p, n) for t, p, who, n in m["prints"]
                        if T < t <= cancel and who == ("no" if yes else "yes")]
                row = {"ticker": m["ticker"], "game": m["game"], "sport": m["sport"], "kind": m["kind"], "split": m["split"],
                       "lead_h": lead / 3600, "side": side, "policy": policy, "spread": spread, "price": b,
                       "net": value - b - fee(series, b, "maker"), "take_net": take_net,
                       "vol_below": sum(n for _, p, n in hits if p < b - EPS)}
                for bound, limit in (("best", b + EPS), ("worst", b - EPS)):
                    t_fill = next((t for t, p, _ in hits if p <= limit), None)
                    row[f"fill_{bound}"] = t_fill is not None
                    for k in (1, 5, 30):
                        mid = None if t_fill is None else mid_after(m["candles"], t_fill, k)
                        row[f"move{k}_{bound}"] = None if mid is None else (mid if yes else 1 - mid) - b
                for k in (1, 5, 30):  # from the post time, for filled and unfilled alike
                    mid = mid_after(m["candles"], T, k)
                    row[f"post_move{k}"] = None if mid is None else (mid if yes else 1 - mid) - b
                out.append(row)
    return out


def boot(d, num, den):
    """Game-clustered ratio sum(num)/sum(den): point, 90% interval, one-sided p (share of draws <= 0)."""
    g = pd.DataFrame({"g": d["game"].values, "n": num, "d": den}).groupby("g")[["n", "d"]].sum()
    if g["d"].sum() == 0:
        return None
    w = np.random.default_rng(SEED).multinomial(len(g), [1 / len(g)] * len(g), size=DRAWS)
    dd = w @ g["d"].values
    draws = (w @ g["n"].values)[dd > 0] / dd[dd > 0]
    return {"mean": float(g["n"].sum() / g["d"].sum()), "lo": float(np.quantile(draws, 0.05)),
            "hi": float(np.quantile(draws, 0.95)), "p": float((1 + (draws <= 0).sum()) / (1 + len(draws)))}


def summarize(d):
    out = {"posts": len(d), "games": int(d["game"].nunique()),
           "take_net": boot(d, d["take_net"], np.ones(len(d)))}
    for b in ("best", "worst"):
        f = d[f"fill_{b}"].values.astype(float)
        net = d["net"].values
        x = {"fills": int(f.sum()), "fill_games": int(d.loc[f > 0, "game"].nunique()), "fill_rate": float(f.mean()),
             "net_per_fill": boot(d, net * f, f), "net_unfilled": boot(d, net * (1 - f), 1 - f),
             "post_minus_take_per_post": boot(d, net * f - d["take_net"].values, np.ones(len(d))),
             "post_per_post": boot(d, net * f, np.ones(len(d)))}
        if x["fills"] and x["fills"] < len(d):
            # filled minus unfilled, resampling games
            g = pd.DataFrame({"g": d["game"].values, "a": net * f, "b": f, "c": net * (1 - f), "e": 1 - f})
            g = g.groupby("g")[["a", "b", "c", "e"]].sum().values
            w = np.random.default_rng(SEED).multinomial(len(g), [1 / len(g)] * len(g), size=DRAWS) @ g
            w = w[(w[:, 1] > 0) & (w[:, 3] > 0)]
            diff = w[:, 0] / w[:, 1] - w[:, 2] / w[:, 3]
            x["filled_minus_unfilled"] = {"mean": float((net * f).sum() / f.sum() - (net * (1 - f)).sum() / (1 - f).sum()),
                                          "lo": float(np.quantile(diff, 0.05)), "hi": float(np.quantile(diff, 0.95))}
        for k in (1, 5, 30):
            x[f"move{k}"] = float(d.loc[f > 0, f"move{k}_{b}"].astype(float).mean()) if f.sum() else None
            x[f"post_move{k}_filled"] = float(d.loc[f > 0, f"post_move{k}"].astype(float).mean()) if f.sum() else None
            x[f"post_move{k}_unfilled"] = float(d.loc[f == 0, f"post_move{k}"].astype(float).mean()) if (f == 0).any() else None
        if b == "worst":
            x["median_contracts_below_per_fill"] = float(d.loc[f > 0, "vol_below"].median()) if f.sum() else None
        out[b] = x
    return out


def bh(pvals, q=0.10):
    """Keys whose p passes Benjamini-Hochberg at q."""
    ranked = sorted(pvals.items(), key=lambda kv: kv[1])
    cut = max((i for i, (_, p) in enumerate(ranked, 1) if p <= q * i / len(ranked)), default=0)
    return {k for k, _ in ranked[:cut]}


def self_check():
    m = {"ticker": "KXNBATOTAL-X-1", "game": "g", "sport": "NBA", "kind": "TOTAL", "split": "fit", "start": 100000.0,
         "value": 1.0, "complete": [1800], "candles": [[98100, 0.40, 0.44]],
         "prints": [[98300, 0.40, "no", 3.0], [98400, 0.45, "yes", 1.0]]}
    r = {(x["side"], x["policy"]): x for x in posts_for(m)}
    j = r["yes", "join"]
    assert j["fill_best"] and not j["fill_worst"] and r["yes", "improve"]["fill_worst"]
    n = r["no", "join"]  # NO bid 0.56; a YES buyer at 0.45 is a NO seller at 0.55, through our price
    assert n["price"] == 0.56 and n["fill_best"] and n["fill_worst"] and n["net"] < 0


def main():
    self_check()
    if "--posts" in sys.argv:
        d = pd.read_parquet(HERE / "posts.parquet")
    else:
        rows = []
        for line in (HERE / "cache" / "pull.jsonl").open():
            m = json.loads(line)
            if not m.get("unquoted"):
                rows += posts_for(m)
        d = pd.DataFrame(rows)
        d.to_parquet(safe_out(HERE / "posts.parquet"), compression="zstd", index=False)
    res = {"cells": {}, "breakdowns": {}}
    for (pol, sp, kind, split), c in d.groupby(["policy", "sport", "kind", "split"]):
        res["cells"][f"{pol}|{sp}-{kind}|{split}"] = summarize(c)
    for (pol, split), c in d.groupby(["policy", "split"]):
        res["breakdowns"][f"{pol}|all|{split}"] = summarize(c)
        bins = pd.cut(c["spread"], [0, 0.015, 0.025, 0.055, 1], labels=["1c", "2c", "3-5c", "6c+"])
        for name, col in (("side", c["side"]), ("lead", c["lead_h"]), ("spread", bins)):
            for v, sub in c.groupby(col, observed=True):
                res["breakdowns"][f"{pol}|{name}={v}|{split}"] = summarize(sub)
    for bound in ("best", "worst"):
        judged = {k[:-6]: v[bound]["net_per_fill"]["p"] for k, v in res["cells"].items()
                  if k.endswith("|judge") and v[bound]["fill_games"] >= 20}
        res[f"bh_{bound}"] = {"judged": sorted(judged), "pass": sorted(bh(judged))}
    res["survivors"] = [k for k in res["bh_worst"]["pass"]
                        if (res["cells"].get(k + "|fit", {}).get("worst", {}).get("net_per_fill") or {}).get("mean", -1) > 0]
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    print("posts", len(d), "survivors", res["survivors"], "BH best", res["bh_best"]["pass"])
    f = lambda x: "   -   " if not x else f"{100 * x['mean']:+6.2f} [{100 * x['lo']:+6.2f},{100 * x['hi']:+6.2f}]"
    for group in ("cells", "breakdowns"):
        for k, v in res[group].items():
            b, w = v["best"], v["worst"]
            print(f"{k:34s} g{v['games']:4d} posts{v['posts']:5d} fill {b['fill_rate']:.2f}/{w['fill_rate']:.2f} "
                  f"best {f(b['net_per_fill'])} worst {f(w['net_per_fill'])} take {f(v['take_net'])}")


if __name__ == "__main__":
    main()
