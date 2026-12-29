"""W184.3 (SPEC.md): replay resting orders we did not send over one-minute NBA prop quotes and prints, judged once per order.
Run from the repo root:  python3.11 12_EXPLORATORY/resting_184/resting.py <raw dir of nba_props_tree_182/pull.py>"""
from __future__ import annotations

import gzip
import hashlib
import json
import math
import sys
from bisect import bisect_right
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "nba_props_tree_182")]

from _fence import safe_out  # noqa: E402
import analyze  # noqa: E402
import build  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs.choice_cost import price_range  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

OFFERS = ("join", "inside1", "mid")
STARTS = (240, 120, 60)                       # minutes before tip
END = 30                                      # the data ends at tip - 30
EPS = 1e-9
ALPHA = 0.10                                  # one-sided: the 90% lower bound of the bar
Z = NormalDist()


def windows() -> list[tuple[int, int]]:
    """(start, wait) pairs: 30, 60, to tip-30; duplicates once; never past tip-30."""
    return [(s, w) for s in STARTS for w in sorted({30, 60, s - END}) if w <= s - END]


def two_sided(c) -> bool:
    return c[1] is not None and c[2] is not None and 0 < c[1] < c[2] < 1


def quote(candles, ts, t):
    """The last candle ending at or before t, when its book is two-sided."""
    i = bisect_right(ts, t)
    return (candles[i - 1][1], candles[i - 1][2]) if i and two_sided(candles[i - 1]) else None


def limit_price(offer: str, side: str, bid: float, ask: float):
    """Our own-side resting price, or None when this offer places no order. Always under our own ask."""
    own_bid, own_ask = (bid, ask) if side == "over" else (round(1 - ask, 4), round(1 - bid, 4))
    if offer == "join":
        p = own_bid
    elif offer == "inside1":
        if round(own_ask - own_bid, 4) < .02:
            return None
        p = own_bid + .01
    else:
        p = math.floor((own_bid + own_ask) / 2 * 100 + 1e-6) / 100
    p = round(p, 4)
    return p if 0 < p < own_ask - EPS else None


def first_fill(candles, ts, t, end, side, price):
    """(worst_ts, best_ts): the first later candle that trades through our price, and the first that touches it."""
    worst = best = None
    for c in candles[bisect_right(ts, t):bisect_right(ts, end)]:
        low, high = c[3], c[4]
        if side == "over":
            touch = low is not None and low <= price + EPS
            through = low is not None and low < price - EPS
        else:
            touch = high is not None and high >= 1 - price - EPS
            through = high is not None and high > 1 - price + EPS
        if touch and best is None:
            best = c[0]
        if through:
            worst = c[0]
            break
    return worst, best


def replay(candles, tip, settle, series):
    """Every order of the grid on one market."""
    ts = [c[0] for c in candles]
    for start, wait in windows():
        t = tip - 60 * start
        end = t + 60 * wait
        q = quote(candles, ts, t)
        if q is None:
            continue
        q_end = quote(candles, ts, end)
        for side in ("over", "under"):
            over = side == "over"
            pay = settle if over else 1 - settle
            take = lambda b, a: pay - (a if over else 1 - b) - fee_rate(series, round(a if over else 1 - b, 4), "taker")  # noqa: E731
            now, late = take(*q), take(*q_end) if q_end else 0.0
            mid = (q[0] + q[1]) / 2
            for offer in OFFERS:
                price = limit_price(offer, side, *q)
                if price is None:
                    continue
                worst, best = first_fill(candles, ts, t, end, side, price)
                net = pay - price - fee_rate(series, price, "maker")
                row = dict(offer=offer, start=start, wait=wait, side=side, price=price, range=price_range(mid), net=net,
                           worst=worst is not None, best=best is not None, take_now=now, take_late=late)
                row["contracts"] = 0.0 if worst is None else sum(c[5] for c in candles[bisect_right(ts, worst - 1):bisect_right(ts, end)])
                for k, f in (("worst", worst), ("best", best)):
                    m = quote(candles, ts, f + 300) if f is not None else None
                    row[f"move_{k}"] = None if m is None else ((m[0] + m[1]) / 2 if over else 1 - (m[0] + m[1]) / 2) - price
                yield row


def load(raw: Path) -> tuple[pd.DataFrame, str]:
    """Orders for the player-stats of 182.1's quotes file (same population), with a hash of the inputs read."""
    pop = build.read()
    pop = pop[pop.settle.notna()]
    keep = {(str(g), t) for g, t in zip(pop.game, pop.ticker)}
    digest, rows = hashlib.sha256(), []
    for f in sorted(raw.glob("g*.json.gz")):
        blob = f.read_bytes()
        digest.update(f.name.encode() + hashlib.sha256(blob).digest())
        g = json.loads(gzip.decompress(blob))
        for m in g["markets"]:
            if (str(g["game"]), m["ticker"]) not in keep:
                continue
            for r in replay(m["candles"], g["tip"], float(m["settle"]), m["ticker"].split("-")[0]):
                r.update(game=str(g["game"]), date=g["date"], stat=m["stat"], ticker=m["ticker"])
                rows.append(r)
    d = pd.DataFrame(rows)
    d["w_worst"] = np.where(d.worst, d.net, 0.0)
    d["w_best"] = np.where(d.best, d.net, 0.0)
    d["post_take"] = np.where(d.worst, d.net, d.take_late)
    games = d[["game", "date"]].drop_duplicates()
    d["block"] = d.game.map(dict(zip(games.game, analyze.blocks(games))))
    return d, digest.hexdigest()


def ci(d: pd.DataFrame, col: str, alpha: float = 2 * ALPHA, b: int = 2000, seed: int = 20261002) -> dict:
    """Mean over rows with a two-sided (1 - alpha) interval from resampling whole games (``quant.inference.cluster_bootstrap``'s method,
    on per-game sums because that one rebuilds every row on every draw). The default's low end is the 90% one-sided bound."""
    d = d[d[col].notna()]
    if not len(d):
        return {"mean": None, "lo": None, "hi": None, "rows": 0, "games": 0}
    g = d.groupby("game")[col].agg(["sum", "size"])
    s, n = g["sum"].to_numpy(float), g["size"].to_numpy(float)
    i = np.random.default_rng(seed).integers(0, len(g), size=(b, len(g)))
    lo, hi = np.quantile(s[i].sum(1) / n[i].sum(1), [alpha / 2, 1 - alpha / 2])
    return {"mean": round(float(s.sum() / n.sum()), 5), "lo": round(float(lo), 5), "hi": round(float(hi), 5), "rows": len(d), "games": len(g)}


def se_clustered(d: pd.DataFrame, col: str) -> float:
    """Standard error of a mean over rows, games independent (ratio estimator)."""
    g = d.groupby("game")[col].agg(["sum", "size"])
    n = len(g)
    if n < 2:
        return float("nan")
    resid = g["sum"] - g["sum"].sum() / g["size"].sum() * g["size"]
    return float(math.sqrt(n / (n - 1) * (resid ** 2).sum()) / g["size"].sum())


def games_needed(d: pd.DataFrame, col: str, effect: float = .02) -> int:
    """Games to see ``effect`` per order at 80% power, one-sided ALPHA, from the clustered error seen here."""
    se, n = se_clustered(d, col), d.game.nunique()
    return int(math.ceil(((Z.inv_cdf(1 - ALPHA) + Z.inv_cdf(.8)) * se * math.sqrt(n) / effect) ** 2))


KEY = ["offer", "start", "wait"]


def held_out(d: pd.DataFrame) -> tuple[pd.DataFrame, list]:
    """Each date block scored with the setting (one per side, stats pooled) that had the best worst-place worth on the other five."""
    out, chosen = [], []
    for side, s in d.groupby("side"):
        for b in range(6):
            fit = s[s.block != b].groupby(KEY).w_worst.mean()
            offer, start, wait = fit.idxmax()
            chosen.append({"side": side, "block": b, "offer": offer, "start": int(start), "wait": int(wait), "fit_worth": round(float(fit.max()), 5)})
            out.append(s[(s.block == b) & (s.offer == offer) & (s.start == start) & (s.wait == wait)])
    return pd.concat(out, ignore_index=True), chosen


def describe(t: pd.DataFrame) -> dict:
    """One group of orders: what an order is worth at both places in line, what the unfilled ones would have made, the alternatives."""
    w, b = t[t.worst], t[t.best]
    return {"orders": len(t), "games": int(t.game.nunique()), "price": round(float(t.price.mean()), 4),
            "fill_worst": round(float(t.worst.mean()), 4), "fill_best": round(float(t.best.mean()), 4),
            "worth_worst": ci(t, "w_worst"), "worth_best": ci(t, "w_best"),
            "net_per_fill_worst": ci(w, "net"), "net_per_fill_best": ci(b, "net"),
            "unfilled_would_have_made": ci(t[~t.worst], "net"),
            "contracts_after_fill_median": None if not len(w) else round(float(w.contracts.median()), 1),
            "fill_100_contracts": round(float((t.contracts >= 100).mean()), 4),
            "worth_100_contracts": ci(t.assign(x=np.where(t.contracts >= 100, t.net, 0.0)), "x"),
            "take_now": ci(t, "take_now"), "rest_minus_take_now": ci(t.assign(x=t.w_worst - t.take_now), "x"),
            "wait_and_take": ci(t, "take_late"), "rest_then_take": ci(t, "post_take"),
            "late_take_on_unfilled": ci(t[~t.worst], "take_late"),
            "move5_worst": ci(w, "move_worst"), "move5_best": ci(b, "move_best")}


def judge(h: pd.DataFrame) -> dict:
    kinds = {}
    for (stat, side), t in h.groupby(["stat", "side"]):
        r = describe(t)
        se = se_clustered(t, "w_worst")
        r["p_one_sided"] = float(1 - Z.cdf(r["worth_worst"]["mean"] / se))
        r["halves"] = [round(float(t.w_worst[t.block < 3].mean()), 5), round(float(t.w_worst[t.block >= 3].mean()), 5)]
        r["games_needed_for_2c"] = games_needed(t, "w_worst")
        kinds[f"{stat}:{side}"] = r
    for r, adj in zip(kinds.values(), holm([r["p_one_sided"] for r in kinds.values()], alpha=ALPHA)):
        r["p_holm"] = round(float(adj["p_adj"]), 5)
        r["pass"] = bool(adj["reject"] and r["worth_worst"]["lo"] > 0 and min(r["halves"]) > 0)
    return kinds


def main(raw: Path) -> None:
    d, digest = load(raw)
    h, chosen = held_out(d)
    res = {"inputs_sha256": digest, "orders": len(d), "games": int(d.game.nunique()), "through": str(d.date.max())[:10], "settings": int(d[KEY].drop_duplicates().shape[0]),
           "chosen": chosen, "kinds": judge(h),
           "sides": {s: describe(t) for s, t in h.groupby("side")}, "all": describe(h)}
    res["ladder"] = {f"{o}-{s}-{w}": {side: describe(t) for side, t in
                                      [("both", x)] + list(x.groupby("side"))}
                     for o, s, w in [("inside1", 240, 60), ("join", 240, 60), ("join", 240, 30), ("join", 120, 30), ("join", 60, 30)]
                     for x in [d[(d.offer == o) & (d.start == s) & (d.wait == w)]]}
    grid = []
    for key, t in d.groupby(KEY + ["stat", "side"]):
        grid.append(dict(zip(KEY + ["stat", "side"], key), orders=len(t), games=t.game.nunique(), fill_worst=t.worst.mean(), fill_best=t.best.mean(),
                         worth_worst=t.w_worst.mean(), se_worst=se_clustered(t, "w_worst"), worth_best=t.w_best.mean(), take_now=t.take_now.mean(),
                         net_fill=t.net[t.worst].mean(), net_unfilled=t.net[~t.worst].mean(), rest_then_take=t.post_take.mean(),
                         wait_and_take=t.take_late.mean()))
    pd.DataFrame(grid).to_csv(safe_out(HERE / "grid.csv"), index=False, float_format="%.5f")
    res["ranges"] = {f"{stat}:{side}:{rg}": describe(t) for (stat, side, rg), t in h.groupby(["stat", "side", "range"])}
    safe_out(HERE / "RESULT.json").write_text(json.dumps(res, indent=1) + "\n")
    for k, r in res["kinds"].items():
        w = r["worth_worst"]
        print(f"{k:16s} n={r['orders']:5d} fill {r['fill_worst']:.3f}/{r['fill_best']:.3f} worth {100*w['mean']:+.2f}c ({100*w['lo']:+.2f}) "
              f"best {100*r['worth_best']['mean']:+.2f}c take {100*r['take_now']['mean']:+.2f}c p_holm {r['p_holm']} halves {r['halves']} pass {r['pass']}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
