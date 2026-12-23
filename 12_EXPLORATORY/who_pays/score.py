"""W172.1 score: settle every sampled print (taker and maker), then the cells of SPEC.md.

  score.py build   cache/trades.jsonl -> games.parquet (compact, committed) and accounting.json
  score.py cells   games.parquet -> cells.csv and the ranked pools
Run `score.py` alone for both.
"""
import json
import sys
from collections import Counter
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from pull import SERIES, ts  # noqa: E402

CACHE = HERE / "cache"
DRAWS, SEED, Q = 2000, 172, 0.10
PRICE_EDGES = [0.10, 0.25, 0.40, 0.50, 0.60, 0.75, 0.90]
PRICE_NAMES = ["0-10c", "10-25c", "25-40c", "40-50c", "50-60c", "60-75c", "75-90c", "90-100c"]
SIZE_NAMES = ["under $10", "$10-100", "$100-1,000", "over $1,000"]
TIME_NAMES = ["over 6h", "0-6h", "in game"]
KEY = ["series", "split", "cluster", "time", "side", "price", "size"]
SUMS = ["w_contracts", "w_dollars", "w_maker_net", "w_taker_net", "w_maker_gross", "prints", "contracts"]


TAKER_COEF, MAKER_COEF = 0.07, 0.0175
# W172 fee addendum (Kalshi series endpoint, read 12-23): every series pays the full taker fee; only these pay a maker fee.
MAKER_FEE_SERIES = {"KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNHLGAME",
                    "KXMLBGAME"}


def vec_fee(series, price, contracts, side):
    """Dollars per order, rounded up to $0.0001 (the rounding money.fee uses)."""
    coef = TAKER_COEF if side == "taker" else (MAKER_COEF if series in MAKER_FEE_SERIES else 0.0)
    return np.ceil(coef * contracts * price * (1.0 - price) * 10000 - 1e-6) / 10000


def exact_fee(series, price, contracts, side):
    coef = "0.07" if side == "taker" else ("0.0175" if series in MAKER_FEE_SERIES else "0")
    p = Decimal(repr(price))
    return float((Decimal(coef) * Decimal(contracts) * p * (1 - p) * 10000).to_integral_value(rounding=ROUND_CEILING) / 10000)


def build():
    frame = json.loads((CACHE / "frame.json").read_text())
    recs = [json.loads(x) for x in (CACHE / "trades.jsonl").open() if x.endswith("\n")]
    sampled = Counter((r["series"], r["split"]) for r in recs)
    rng = np.random.default_rng(SEED)
    out, acc = [], Counter()
    worst = 0.0
    fee_checked = fee_bad = 0
    for r in recs:
        seen, rows = set(), []
        for bw, trades in r["blocks"]:
            for tid, when, yes, count, side, is_block in trades:
                if tid in seen:
                    acc["duplicate prints dropped"] += 1
                    continue
                seen.add(tid)
                if is_block:
                    acc["block prints excluded"] += 1
                    acc["block contracts excluded"] += float(count)
                    continue
                rows.append((bw, ts(when), float(yes), float(count), side == "yes"))
        if not rows:
            acc["games with no print in the sampled windows"] += 1
            continue
        bw, t, yes, c, ty = (np.array(x) for x in zip(*rows))
        ty = ty.astype(bool)
        v_yes = float(r["sv"]) if r["sv"] not in (None, "") else {"yes": 1.0, "no": 0.0}[r["result"]]
        if r["result"] == "scalar":
            acc["scalar markets"] += 1
        # the two sides of each print, settled independently
        tp = np.round(np.where(ty, yes, 1 - yes), 4)
        mp = np.round(np.where(ty, 1 - yes, yes), 4)
        tv = np.where(ty, v_yes, 1 - v_yes)
        mv = np.where(ty, 1 - v_yes, v_yes)
        tg, mg = (tv - tp) * c, (mv - mp) * c
        worst = max(worst, float(np.abs(tg + mg).max()))
        live = t >= r["start"]
        s = r["series"]
        tfee = vec_fee(s, tp, c, "taker")
        mfee = vec_fee(s, mp, c, "maker")
        for i in rng.choice(len(c), min(3, len(c)), replace=False):
            if c[i] == int(c[i]):
                fee_checked += 1
                fee_bad += abs(exact_fee(s, float(tp[i]), int(c[i]), "taker") - tfee[i]) > 1e-9
                fee_bad += abs(exact_fee(s, float(mp[i]), int(c[i]), "maker") - mfee[i]) > 1e-9
        acc["prints scored"] += len(c)
        acc["contracts scored"] += float(c.sum())
        w = bw * r["vw"] * frame[s][r["split"]]["games"] / sampled[(s, r["split"])]
        dollars = tp * c
        before = r["start"] - t
        d = pd.DataFrame({
            "time": np.where(live, 2, np.where(before <= 6 * 3600, 1, 0)),
            "side": ty.astype(int),
            "price": np.searchsorted(PRICE_EDGES, tp, side="right"),
            "size": np.searchsorted([10, 100, 1000], dollars, side="right"),
            "w_contracts": w * c, "w_dollars": w * dollars, "w_maker_net": w * (mg - mfee),
            "w_taker_net": w * (tg - tfee), "w_maker_gross": w * mg, "prints": 1, "contracts": c,
        }).groupby(["time", "side", "price", "size"], as_index=False).sum()
        d["series"], d["split"], d["cluster"] = s, r["split"], s[2:5] + ":" + r["event"].split("-", 1)[1]
        out.append(d)
    g = pd.concat(out, ignore_index=True)[KEY + SUMS]
    g.to_parquet(safe_out(HERE / "games.parquet"), index=False, compression="zstd")
    acc.update({"games sampled": len(recs), "fee checks against exact decimal": fee_checked, "fee mismatches": int(fee_bad)})
    info = dict(acc)
    info["largest |taker gross + maker gross| on a print"] = worst
    info["sampled"] = {s: [sampled[(s, "fit")], sampled[(s, "judge")]] for s in SERIES}
    info["frame"] = frame
    info["api calls"] = int((CACHE / "calls.txt").read_text())
    safe_out(HERE / "accounting.json").write_text(json.dumps(info, indent=1))
    print(json.dumps({k: v for k, v in info.items() if k != "frame"}, indent=1))


def kind_of(s):
    if s.endswith("TEAMTOTAL"):
        return "team total"
    if s.endswith("TOTAL"):
        return "total"
    return "winner" if s.endswith("GAME") else "player prop"


def one_cell(d, days, boot):
    """d: rows of one cell. Returns the two splits' estimates."""
    out = {}
    for split in ("fit", "judge"):
        x = d[d["split"] == split]
        if x.empty:
            out.update({f"{split}_games": 0})
            continue
        # dollars per night: each series' total over its own number of game dates, then summed
        per_day = x["series"].map(lambda s: days[s][split]["days"]).to_numpy()
        a = pd.DataFrame({"cluster": x["cluster"], "num": x["w_maker_net"], "den": x["w_contracts"],
                          "night": x["w_maker_net"] / per_day, "tn": x["w_taker_net"],
                          "dol": x["w_dollars"]}).groupby("cluster").sum()
        num, den, night = a["num"].to_numpy(), a["den"].to_numpy(), a["night"].to_numpy()
        G = len(a)
        r = num.sum() / den.sum()
        out.update({f"{split}_games": G, f"{split}_prints": int(x["prints"].sum()), f"{split}_maker_c": 100 * r,
                    f"{split}_taker_c": 100 * a["tn"].sum() / den.sum(), f"{split}_night": night.sum(),
                    f"{split}_contracts_night": float((x["w_contracts"] / per_day).sum()),
                    f"{split}_w_contracts": den.sum()})
        if G < 2:
            continue
        counts = boot.multinomial(G, np.full(G, 1 / G), size=DRAWS)
        with np.errstate(invalid="ignore", divide="ignore"):
            rs = (counts @ num) / (counts @ den)
        out[f"{split}_lo_c"], out[f"{split}_hi_c"] = (100 * np.nanpercentile(rs, [5, 95])).tolist()
        out[f"{split}_night_lo"], out[f"{split}_night_hi"] = np.percentile(counts @ night, [5, 95]).tolist()
        e = num - r * den
        se = np.sqrt(G / (G - 1) * (e ** 2).sum()) / den.sum()
        out[f"{split}_p"] = float(stats.t.sf(r / se, G - 1)) if se > 0 else np.nan
    return out


def cells():
    g = pd.read_parquet(HERE / "games.parquet")
    info = json.loads((HERE / "accounting.json").read_text())
    days = info["frame"]
    total = g.groupby(["series", "split"])["w_contracts"].sum()
    g["kind"] = g["series"].map(kind_of)
    g["fav"] = np.where(g["price"] >= 4, "favourite", "longshot")
    g["price_b"] = g["price"].map(dict(enumerate(PRICE_NAMES)))
    g["size_b"] = g["size"].map(dict(enumerate(SIZE_NAMES)))
    g["time_b"] = g["time"].map(dict(enumerate(TIME_NAMES)))
    g["side_b"] = g["side"].map({1: "taker YES", 0: "taker NO"})
    cuts = [("all", None), ("price", "price_b"), ("side", "side_b"), ("fav", "fav"), ("size", "size_b"), ("time", "time_b")]
    pooled = g[~g["series"].str.startswith("KXMLB")]
    scopes = [(s, g[g["series"] == s]) for s in SERIES] + [("POOL", pooled)]
    scopes += [(f"POOL {k}", pooled[pooled["kind"] == k]) for k in ("winner", "total", "team total", "player prop")]
    boot = np.random.default_rng(SEED)
    rows = []
    for scope, d in scopes:
        for cut, col in cuts:
            if col is None:
                groups = [("all", d)]
            elif scope.startswith("POOL "):
                continue  # pooled by kind is a total only
            else:
                groups = list(d.groupby(col, sort=True))
            for value, x in groups:
                if x.empty:
                    continue
                row = {"scope": scope, "cut": cut, "value": value, **one_cell(x, days, boot)}
                for split in ("fit", "judge"):
                    if row.get(f"{split}_games"):
                        base = sum(total.get((s, split), 0) for s in x["series"].unique()) if scope.startswith("KX") \
                            else d[d["split"] == split]["w_contracts"].sum()
                        row[f"{split}_share"] = row[f"{split}_w_contracts"] / base
                rows.append(row)
    c = pd.DataFrame(rows)
    c["testable"] = (c["fit_games"] >= 20) & (c["judge_games"] >= 20) & c["judge_p"].notna()
    p = c.loc[c["testable"], "judge_p"].sort_values()
    m = len(p)
    ok = np.nonzero(p.to_numpy() <= Q * np.arange(1, m + 1) / m)[0]
    cut_p = p.iloc[ok.max()] if len(ok) else -1.0
    c["bh"] = c["testable"] & (c["judge_p"] <= cut_p)
    c["fit_pos"] = c["fit_maker_c"] > 0
    c["passes"] = c["testable"] & c["fit_pos"] & (c["judge_maker_c"] > 0) & (c["judge_lo_c"] > 0) & c["bh"]
    c.drop(columns=[x for x in ("fit_w_contracts", "judge_w_contracts") if x in c]).to_csv(
        safe_out(HERE / "cells.csv"), index=False, float_format="%.6g")
    print("cells", len(c), "testable", m, "BH cut p", cut_p, "pass", int(c["passes"].sum()))
    cols = ["scope", "cut", "value", "fit_games", "judge_games", "fit_maker_c", "judge_maker_c", "judge_lo_c",
            "judge_hi_c", "judge_p", "judge_night", "judge_night_lo", "judge_night_hi", "judge_share"]
    pd.set_option("display.width", 250)
    print("\nPASSING, by judge dollars per night\n", c[c["passes"]].sort_values("judge_night", ascending=False)[cols].to_string(index=False))
    print("\nFAMILY TOTALS\n", c[c["cut"] == "all"][cols].to_string(index=False))
    held = c[c["testable"] & c["fit_pos"] & ~c["passes"]].sort_values("fit_night", ascending=False)
    print("\nHELD ON FIT, FAILED ON JUDGE:", len(held), "\n", held.head(25)[cols + ["fit_night"]].to_string(index=False))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    if what in ("build", "all"):
        build()
    if what in ("cells", "all"):
        cells()
