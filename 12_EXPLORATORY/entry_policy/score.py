"""W173.4 score: six entry policies on the same router intents (SPEC.md). Price paid and price moves only, no outcome.
usage: python3 score.py   (reads cache/pull.jsonl, writes intents_scored.csv and results.json; with no cache, re-scores the CSV)"""
import json
import statistics
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(HERE), str(EXP), str(EXP.parent / "src")]
from _fence import safe_out  # noqa: E402
from intents import quote_at, route_at  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

POLICIES = ["take6", "take2", "last", "tight", "post6", "post2"]
BOUNDS = ("best", "worst")
H6, H2, M30, M10, M1 = 6 * 3600, 2 * 3600, 1800, 600, 60


def held(q, side):
    """(bid, ask) of the held side from the YES quote."""
    return (q[0], q[1]) if side == "yes" else (1 - q[1], 1 - q[0])


def mid_at(m, t, side, default=None):
    q = quote_at(m["candles"], t)
    return default if q is None else sum(held(q, side)) / 2


def fee(series, price, maker, t):
    return fee_rate(series, price, "maker" if maker else "taker", at=datetime.fromtimestamp(t, timezone.utc))


def take(m, t, side):
    q = quote_at(m["candles"], t)
    if q is None:
        return None
    bid, ask = held(q, side)
    f = fee(m["series"], ask, False, t)
    return {"price": ask, "fee": f, "cost": ask + f, "mid": (bid + ask) / 2, "t": t, "filled": False}


def tight(m, side):
    t0, t1 = m["start"] - H6, m["start"] - M1
    for t in [t0] + [c[0] for c in m["candles"] if t0 < c[0] <= t1]:
        q = quote_at(m["candles"], t)
        if q and q[1] - q[0] <= 0.02 + 1e-9:
            return take(m, t, side)
    return take(m, t1, side)


def first_fill(prints, side, bid, t0, t1, bound):
    """Time of the first opposite-side taker print at our bid or better (best) / strictly through it (worst)."""
    for t, yes_price, taker in prints:
        if not t0 < t <= t1 or taker == side:
            continue
        p = yes_price if side == "yes" else 1 - yes_price
        if p <= bid + 1e-9 if bound == "best" else p < bid - 1e-9:
            return t
    return None


def post(m, lead, cancel, side, bound):
    t0, t1 = m["start"] - lead, m["start"] - cancel
    q = quote_at(m["candles"], t0)
    if q is None or (m.get("cut_before") and m["cut_before"] > t0):
        return None
    bid = held(q, side)[0]
    t = first_fill(m["prints"], side, bid, t0, t1, bound)
    if t is None:
        return take(m, t1, side)
    f = fee(m["series"], bid, True, t)
    mid = mid_at(m, t, side, sum(held(q, side)) / 2)
    after = None if t + 300 > m["start"] else mid_at(m, t + 300, side)
    return {"price": bid, "fee": f, "cost": bid + f, "mid": mid, "t": t, "filled": True,
            "mark5": None if after is None else after - bid}


def policies(m, side):
    s = m["start"]
    one = {"take6": take(m, s - H6, side), "take2": take(m, s - H2, side), "last": take(m, s - M1, side),
           "tight": tight(m, side)}
    out = {}
    for b in BOUNDS:
        d = {**one, "post6": post(m, H6, M30, side, b), "post2": post(m, H2, M10, side, b)}
        if any(v is None for v in d.values()):
            return None
        out[b] = d
    return out


def build(path):
    rows, dropped = [], {}
    for line in path.open():
        m = json.loads(line)
        if "skip" in m:
            dropped[m["skip"]] = dropped.get(m["skip"], 0) + 1
            continue
        side = m["route"]["side"]
        pol = policies(m, side)
        if pol is None:
            dropped["missing_quote_or_prints"] = dropped.get("missing_quote_or_prints", 0) + 1
            continue
        mid6, mid1 = pol["worst"]["take6"]["mid"], mid_at(m, m["start"] - M1, side)
        r = {"ticker": m["ticker"], "sport": m["sport"], "family": m["family"], "game": m["game"], "start": m["start"],
             "side": side, "arm": m["route"]["arm"], "mid6": mid6, "mid_last": mid1,
             "half6": pol["worst"]["take6"]["price"] - mid6}
        for b in BOUNDS:
            for p, v in pol[b].items():
                k = f"{p}_{b}"
                r[k + "_cost"], r[k + "_fee"], r[k + "_price"], r[k + "_mid"] = v["cost"], v["fee"], v["price"], v["mid"]
                r[k + "_filled"], r[k + "_mark5"] = v["filled"], v.get("mark5")
        for tag, lead, band, prev in (("2h", H2, "T2", 13 * 3600), ("1h", 3600, "T3", H6), ("last", M1, "T3", H6)):
            x = route_at(m, m["candles"], lead, band, prev_lead_s=prev)
            r["route_" + tag] = None if x is None else ("no_bet" if x["side"] is None else
                                                        "same" if x["side"] == side else "flipped")
        rows.append(r)
    return pd.DataFrame(rows), dropped


def boot(d, col, draws=4000):
    """(mean cents, lo, hi, one-sided p, games): game-clustered ratio bootstrap, 90%."""
    g = d.groupby("game")[col].agg(["sum", "size"])
    s, n = g["sum"].to_numpy() * 100, g["size"].to_numpy()
    ix = np.random.default_rng(1734).integers(0, len(g), (draws, len(g)))
    bs = s[ix].sum(1) / n[ix].sum(1)
    lo, hi = np.percentile(bs, [5, 95])
    return [round(float(s.sum() / n.sum()), 2), round(float(lo), 2), round(float(hi), 2),
            round(float((bs <= 0).mean()), 4), int(len(g))]


def bh(ps, q=0.10):
    order = sorted(ps, key=ps.get)
    k = max([i + 1 for i, key in enumerate(order) if ps[key] <= q * (i + 1) / len(order)], default=0)
    return set(order[:k])


def table(d, pols=POLICIES[1:]):
    out = {}
    for p in pols:
        out[p] = {}
        for b in BOUNDS:
            out[p][b] = boot(d.assign(_d=d[f"take6_{b}_cost"] - d[f"{p}_{b}_cost"]), "_d")
    return out


def score(df):
    med = {s: statistics.median(g.drop_duplicates("game").start) for s, g in df.groupby("sport")}
    df = df.assign(half=np.where(df.start <= df.sport.map(med), "choose", "judge"))
    res = {"n": len(df), "games": int(df.game.nunique()),
           "split_utc": {s: datetime.fromtimestamp(t, timezone.utc).isoformat() for s, t in med.items()},
           "count": df.groupby(["sport", "family", "half"]).size().unstack(fill_value=0).to_dict("index"),
           "arms": df.groupby(["sport", "arm"]).size().to_dict()}
    res["count"] = {"|".join(k): v for k, v in res["count"].items()}
    res["arms"] = {"|".join(k): v for k, v in res["arms"].items()}
    scopes = {f"{s}|{f}": g for (s, f), g in df.groupby(["sport", "family"])}
    scopes.update({s: g for s, g in df.groupby("sport")})
    scopes["ALL"] = df
    res["scopes"] = {}
    for name, g in scopes.items():
        ch, ju = g[g.half == "choose"], g[g.half == "judge"]
        if ch.empty or ju.empty:
            continue
        t_ch, t_ju = table(ch), table(ju)
        pick = max(t_ch, key=lambda p: t_ch[p]["worst"][0])
        base = {h: {"cost_over_mid6": round(float((x.take6_worst_cost - x.mid6).mean() * 100), 2),
                    "half_spread6": round(float(x.half6.mean() * 100), 2)} for h, x in (("choose", ch), ("judge", ju))}
        res["scopes"][name] = {"n_choose": len(ch), "n_judge": len(ju), "pick": pick, "choose": t_ch, "judge": t_ju,
                               "take6": base,
                               "pick_cost_over_mid6_judge_worst": round(float((ju[f"{pick}_worst_cost"] - ju.mid6).mean() * 100), 2)}
    cells = {k: v["judge"][v["pick"]]["worst"][3] for k, v in res["scopes"].items() if "|" in k}
    passed = bh(cells)
    for k, v in res["scopes"].items():
        j = v["judge"][v["pick"]]["worst"]
        v["wins"] = bool(j[1] > 0)
        v["bh_pass"] = k in passed if "|" in k else None  # BH runs over the sport x family cells only
    res["route_change"] = {f"{s}|{t}": g["route_" + t].fillna("no_quote").value_counts(normalize=True).round(3).to_dict()
                           for s, g in df.groupby("sport") for t in ("2h", "1h", "last")}
    right = df[df.mid_last > df.mid6 + 1e-9]
    res["price_right"] = {}
    for s, g in right.groupby("sport"):
        cell = {"n": len(g), "share_of_intents": round(len(g) / (df.sport == s).sum(), 3),
                "move_cents": round(float((g.mid_last - g.mid6).mean() * 100), 2)}
        for p in POLICIES[1:]:
            for b in BOUNDS:
                k = f"{p}_{b}"
                drift = g.mid6 - g[k + "_mid"]
                spread = g.half6 - (g[k + "_price"] - g[k + "_mid"])
                feed = g[f"take6_{b}_fee"] - g[k + "_fee"]
                cell[k] = {x: round(float(v.mean() * 100), 2) for x, v in
                           (("total", drift + spread + feed), ("drift", drift), ("spread", spread), ("fee", feed))}
        res["price_right"][s] = cell
    res["split_all"] = {}
    for s, g in df.groupby("sport"):
        for p in POLICIES[1:]:
            k = f"{p}_worst"
            res["split_all"][f"{s}|{p}"] = {
                "drift": round(float((g.mid6 - g[k + "_mid"]).mean() * 100), 2),
                "spread": round(float((g.half6 - (g[k + "_price"] - g[k + "_mid"])).mean() * 100), 2),
                "fee": round(float((g.take6_worst_fee - g[k + "_fee"]).mean() * 100), 2)}
    res["posts"] = {}
    for s, g in df.groupby("sport"):
        for p in ("post6", "post2"):
            for b in BOUNDS:
                f = g[g[f"{p}_{b}_filled"]]
                res["posts"][f"{s}|{p}|{b}"] = {
                    "fill_rate": round(len(f) / len(g), 3),
                    "mark5_cents": None if f[f"{p}_{b}_mark5"].dropna().empty
                    else round(float(f[f"{p}_{b}_mark5"].astype(float).mean() * 100), 2)}
    return res


def self_check():
    assert held((0.40, 0.44), "no") == (1 - 0.44, 1 - 0.40)
    prints = [[10, 0.40, "no"], [20, 0.39, "no"]]
    assert first_fill(prints, "yes", 0.40, 0, 30, "best") == 10 and first_fill(prints, "yes", 0.40, 0, 30, "worst") == 20
    assert first_fill([[10, 0.61, "yes"]], "no", 0.40, 0, 30, "best") == 10  # YES taker at 0.61 = NO at 0.39
    assert first_fill([[10, 0.40, "yes"]], "yes", 0.40, 0, 30, "best") is None  # same-side taker never hits our bid


def main():
    self_check()
    raw, out = HERE / "cache" / "pull.jsonl", HERE / "intents_scored.csv"
    if raw.exists():
        df, dropped = build(raw)
        df.round(5).to_csv(safe_out(out), index=False)
        calls = int((HERE / "cache" / "calls.txt").read_text())
    else:
        old = json.loads((HERE / "results.json").read_text())
        df, dropped, calls = pd.read_csv(out), old["dropped"], old["calls"]
    res = {"calls": calls, "dropped": dropped, **score(df)}
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in ("calls", "dropped", "n", "games", "arms")}))
    for k, v in res["scopes"].items():
        j = v["judge"][v["pick"]]
        print(f"{k:16s} n {v['n_choose']}/{v['n_judge']} pick {v['pick']:6s} judge best {j['best'][:3]} worst {j['worst'][:3]}"
              f" wins {v['wins']} bh {v['bh_pass']} take6-over-mid {v['take6']['judge']['cost_over_mid6']}")


if __name__ == "__main__":
    main()
