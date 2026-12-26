"""W182.1 steps 4-7 (SPEC): the ruler, the one judged weight, the tree with its shuffle and plant checks, the resting price.
Reads quotes.json.gz only. Writes RESULT.json, ruler.csv and leaves.csv beside this file. Usage: analyze.py"""
from __future__ import annotations

import gzip
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", HERE.parent, HERE):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402
import build  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

STATS = ("points", "rebounds", "assists", "threes")
SERIES = {"points": "KXNBAPTS", "rebounds": "KXNBAREB", "assists": "KXNBAAST", "threes": "KXNBA3PT"}
SEED, B, Z = 1821, 5000, 1.645
LEVELS = ("side", "stat", "tier", "move", "gap", "role", "star")
MIN_LEAF = 20


def blocks(df):
    """Six contiguous date blocks of about equal game counts; a date is never split."""
    n = df.groupby("date").game.nunique().sort_index()
    start = n.cumsum() - n
    return df.date.map((start * 6 // n.sum()).clip(upper=5))


def tier(x):
    return np.select([x < .35, x < .45, x < .55, x < .65], ["<.35", ".35-.45", ".45-.55", ".55-.65"], ">=.65")


def mean_ci(d, col, alpha=0.05):
    """Mean over rows, 95% (or 1-alpha) interval from resampling games."""
    m, lo, hi = cluster_bootstrap({g: t[col].tolist() for g, t in d.groupby("game")}, alpha=alpha)
    return {"mean": round(m, 5), "lo": round(lo, 5), "hi": round(hi, 5), "rows": len(d), "games": int(d.game.nunique())}


def weight(d, t=240, by_stat=True):
    """y = a[stat] + b*mid_t + w*(v2 - mid_t); w with a 95% interval from resampling games."""
    d = d[d[f"mid{t}"].notna() & d.settle.isin([0.0, 1.0])]
    cols = [(d.stat == s).to_numpy(float) for s in STATS if (d.stat == s).any()]
    X = np.column_stack(cols + [d[f"mid{t}"].to_numpy(float), (d.v2 - d[f"mid{t}"]).to_numpy(float)])
    y = d.settle.to_numpy(float)
    codes = pd.factorize(d.game)[0]
    G, k = codes.max() + 1, X.shape[1]
    XX, Xy = np.zeros((G, k, k)), np.zeros((G, k))
    np.add.at(XX, codes, X[:, :, None] * X[:, None, :])
    np.add.at(Xy, codes, X * y[:, None])
    coef = np.linalg.solve(XX.sum(0), Xy.sum(0))
    rng = np.random.default_rng(SEED)
    boot = np.empty(B)
    for i in range(B):
        c = np.bincount(rng.integers(0, G, G), minlength=G)
        boot[i] = np.linalg.solve(np.tensordot(c, XX, 1), c @ Xy)[-1]
    se = float(boot.std(ddof=1))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"w": round(float(coef[-1]), 4), "lo": round(float(lo), 4), "hi": round(float(hi), 4), "se": round(se, 4),
            "p": float(math.erfc(abs(coef[-1]) / se / math.sqrt(2))), "b_mid": round(float(coef[-2]), 4),
            "quotes": len(d), "games": int(G)}


def blend(d):
    d = d[d.mid240.notna() & d.settle.isin([0.0, 1.0])].copy()
    g, r = d.v2 - d.mid240, d.settle - d.mid240
    ws = {}
    for k in sorted(d.block.unique()):
        fit = d.block != k
        ws[int(k)] = float((g[fit] * r[fit]).sum() / (g[fit] ** 2).sum())
    p = (d.mid240 + d.block.map(ws) * g).clip(.01, .99)

    def loss(q):
        return -(d.settle * np.log(q) + (1 - d.settle) * np.log1p(-q))

    d["ll_mid"], d["ll_blend"], d["ll_v2"] = loss(d.mid240), loss(p), loss(d.v2.clip(.01, .99))
    d["diff"] = d.ll_blend - d.ll_mid
    return {"weights_by_block": {k: round(v, 4) for k, v in ws.items()},
            "logloss_mid": round(float(d.ll_mid.mean()), 5), "logloss_blend": round(float(d.ll_blend.mean()), 5),
            "logloss_v2_alone": round(float(d.ll_v2.mean()), 5), "blend_minus_mid": mean_ci(d, "diff"),
            "weight_for_logging": round(float((g * r).sum() / (g ** 2).sum()), 4)}


def ruler(d):
    d = d[d.mid240.notna()].copy()
    d["month"] = d.date.str[:7]
    d["role"] = np.select([d.role_min >= 30, d.role_min >= 20], ["30+ min", "20-30"], "<20")
    d["line_tier"] = tier(d.mid240)
    d["sq"] = (d.v2 - d.mid240) ** 2
    d["gap"] = d.v2 - d.mid240
    d["over_minus_mid"] = d.settle - d.mid240
    d["all"] = "all"
    out = []
    for by in ("all", "stat", "month", "role", "line_tier", "season_type"):
        for k, t in d.groupby(by):
            s = t[t.settle.notna()]
            m = mean_ci(s, "over_minus_mid")
            out.append(dict(cut=by, value=k, quotes=len(t), games=t.game.nunique(), rms_v2_to_mid=round(float(np.sqrt(t.sq.mean())), 4),
                            v2_minus_mid=round(float(t.gap.mean()), 4), mid=round(float(t.mid240.mean()), 4),
                            over_hit_minus_mid=m["mean"], lo=m["lo"], hi=m["hi"],
                            spread=round(float((t.ask240 - t.bid240).median()), 3)))
    return pd.DataFrame(out)


# ---- tree -------------------------------------------------------------------------------------------------------------

def side_rows(d):
    """Two rows per quote (over, under) priced at tip-60, with the leaf fields."""
    d = d[d.mid240.notna() & d.mid60.notna() & d.settle.notna()].reset_index(drop=True)
    d["qid"] = np.arange(len(d))
    out = []
    for side in ("over", "under"):
        over = side == "over"
        x = d[["qid", "game", "date", "block", "stat"]].copy()
        x["side"] = side
        m240, m60 = (d.mid240, d.mid60) if over else (1 - d.mid240, 1 - d.mid60)
        x["price"] = (d.ask60 if over else 1 - d.bid60).round(4)
        x["fee"] = [fee(SERIES[s], float(p), 100) / 100 for s, p in zip(d.stat, x.price)]
        x["mid"] = m60
        x["tier"] = tier(m60)
        move = (m60 - m240).round(4)
        x["move"] = np.select([move >= .02, move <= -.02], ["toward", "against"], "flat")
        gap = ((d.v2 if over else 1 - d.v2) - m60).round(4)
        x["gap"] = np.select([gap >= .05, gap <= -.05], ["above", "below"], "near")
        x["role"] = np.select([d.role_min >= 30, d.role_min >= 20], ["30+", "20-30"], "<20")
        x["star"] = np.where(d.stars_out > 0, "out", "none")
        x["payout"] = d.settle if over else 1 - d.settle
        out.append(x)
    x = pd.concat(out, ignore_index=True)
    x["net"] = x.payout - x.price - x.fee
    return x


def fit(train, levels):
    """Leaf table: pooled mean, variance and games, shrunk level by level toward the parent (method of moments)."""
    def stats(keys):
        per = train.groupby(keys + ["game"], observed=True)[["net", "price"]].mean()
        g = per.groupby(level=keys)
        s = g.agg(m=("net", "mean"), sd=("net", "std"), q=("price", "mean"), G=("net", "size"))
        s["se"] = np.maximum(s.sd / np.sqrt(s.G), np.sqrt(s.q * (1 - s.q) / s.G))
        return s.reset_index()

    train = train.assign(root="root")
    parent = stats(["root"])
    parent = parent.assign(pm=parent.m, pv=parent.se ** 2)[["root", "pm", "pv"]]
    keys = ["root"]
    for level in levels:
        s = stats(keys + [level]).merge(parent, on=keys)
        ok = s.G >= 2
        w = s.G[ok]
        t2 = max(0.0, float((w * ((s.m[ok] - s.pm[ok]) ** 2 - s.se[ok] ** 2)).sum() / w.sum())) if ok.any() else 0.0
        k = s.se ** 2 / (s.se ** 2 + t2)
        s["mean"] = np.where(ok, k * s.pm + (1 - k) * s.m, s.pm)
        s["var"] = np.where(ok, (1 - k) * s.se ** 2 + k ** 2 * s.pv, s.pv + t2)
        keys = keys + [level]
        parent = s[keys + ["mean", "var"]].rename(columns={"mean": "pm", "var": "pv"})
    s["lo"] = s["mean"] - Z * np.sqrt(s["var"])
    return s[keys + ["mean", "var", "lo", "G", "m"]]


def graded(x, levels):
    """Each date block graded by a tree fitted on the other five -> (the rows bet, leaves armed per block)."""
    bets, armed = [], []
    for k in sorted(x.block.unique()):
        leaf = fit(x[x.block != k], levels)
        arm = leaf[(leaf.G >= MIN_LEAF) & (leaf.lo > 0)]
        armed.append(len(arm))
        bets.append(x[x.block == k].merge(arm[list(levels)], on=list(levels)))
    return pd.concat(bets, ignore_index=True), armed


def net_line(bets, armed, x):
    out = {"leaves_armed_by_block": armed, "bets": len(bets)}
    if len(bets):
        out["net_per_bet"] = mean_ci(bets, "net", alpha=0.10)
        labels = {"ride": bets.mid >= .5, "fade": bets.mid < .5, "follow": bets.move == "toward"}
        out["by_label"] = {k: {"bets": int(v.sum()), "net": round(float(bets.net[v].mean()), 4) if v.any() else None}
                           for k, v in labels.items()}
    return out


def shuffled(x, levels, runs=20):
    """Permute settlement among quotes of the same night, stat and price tier (of the over's mid at tip-60)."""
    over = x[x.side == "over"].set_index("qid").sort_index()
    y = over.payout.to_numpy()
    groups = list(over.reset_index(drop=True).groupby(["date", "stat", "tier"]).indices.values())
    rng, out = np.random.default_rng(SEED), []
    for _ in range(runs):
        new = y.copy()
        for i in groups:
            new[i] = y[rng.permutation(i)]
        pay = new[x.qid.to_numpy()]
        z = x.assign(payout=np.where(x.side == "over", pay, 1 - pay))
        z["net"] = z.payout - z.price - z.fee
        bets, armed = graded(z, levels)
        out.append(dict(leaves=sum(armed), bets=len(bets), net=float(bets.net.mean()) if len(bets) else None))
    return {"runs": runs, "leaf_count_mean": round(float(np.mean([r["leaves"] for r in out])), 2),
            "runs_with_no_leaf": sum(r["leaves"] == 0 for r in out),
            "bets_mean": round(float(np.mean([r["bets"] for r in out])), 1),
            "graded_net_mean": None if all(r["net"] is None for r in out)
            else round(float(np.mean([r["net"] for r in out if r["net"] is not None])), 4)}


def planted(x, levels, seeds=50, edge=0.03):
    """Flip losing results until (under, our price below) earns +3c a bet; how often does the method arm inside it."""
    cell = (x.side == "under") & (x.gap == "below")
    have = float(x.net[cell].mean())
    losers = x.qid[cell & (x.payout == 0)].to_numpy()
    need = int(round(max(0.0, edge - have) * int(cell.sum())))
    found, nets, nbets = 0, [], []
    for seed in range(seeds):
        pick = np.random.default_rng(SEED + seed).choice(losers, size=need, replace=False)
        hit = x.qid.isin(pick)
        z = x.assign(payout=np.where(hit, np.where(x.side == "under", 1.0, 0.0), x.payout))
        z["net"] = z.payout - z.price - z.fee
        bets, _ = graded(z, levels)
        inside = bets[(bets.side == "under") & (bets.gap == "below")] if len(bets) else bets
        found += bool(len(inside))
        nbets.append(len(inside))
        if len(inside):
            nets.append(float(inside.net.mean()))
    return {"slice_quotes": int(cell.sum()), "net_before": round(have, 4), "results_flipped": need, "seeds": seeds,
            "seeds_that_bet_inside": found, "bets_inside_mean": round(float(np.mean(nbets)), 1),
            "net_inside_when_bet": round(float(np.mean(nets)), 4) if nets else None}


def resting(d):
    """A bid 1c over the best bid at tip-240, filled only if a trade prints strictly through it within the hour."""
    d = d[d.bid240.notna() & d.settle.notna() & ((d.ask240 - d.bid240).round(4) >= .02)]
    out = []
    for side in ("over", "under"):
        over = side == "over"
        price = ((d.bid240 if over else 1 - d.ask240) + .01).round(4)
        if over:
            filled = d.low_next_hour.notna() & (d.low_next_hour < price - 1e-9)
        else:
            filled = d.high_next_hour.notna() & (d.high_next_hour > 1 - price + 1e-9)
        pay = d.settle if over else 1 - d.settle
        fees = np.array([fee(SERIES[s], float(p), 100, side="maker") / 100 for s, p in zip(d.stat, price)])
        out.append(pd.DataFrame(dict(game=d.game, side=side, filled=filled, net=pay - price - fees)))
    x = pd.concat(out, ignore_index=True)
    res = {}
    for k, t in [("both", x)] + list(x.groupby("side")):
        f = t[t.filled]
        res[k] = {"orders": len(t), "fill_rate": round(float(t.filled.mean()), 4), "net_on_fills": mean_ci(f, "net") if len(f) else None,
                  "net_on_unfilled_had_they_filled": round(float(t.net[~t.filled].mean()), 4)}
    return res


def main() -> None:
    d = build.read()
    d["mid240"] = (d.bid240 + d.ask240) / 2
    for t in (60, 30):
        d[f"mid{t}"] = (d[f"bid{t}"] + d[f"ask{t}"]) / 2
    d["block"] = blocks(d)
    old = json.loads(gzip.open(HERE.parent / "nba_props_179" / "quotes.json.gz", "rt").read())["quotes"]
    seen = {q["game"].lstrip("0") for q in old}
    d["read_in_179"] = d.game.str.lstrip("0").isin(seen)

    res = {"counts": {"rows": len(d), "games": int(d.game.nunique()), **{f"quoted_{t}": int(d[f"mid{t}"].notna().sum()) for t in (240, 60, 30)},
                      "settle_missing": int(d.settle.isna().sum()), "settle_fraction": int((d.settle.notna() & ~d.settle.isin([0., 1.])).sum()),
                      "quoted_by_block": d[d.mid240.notna()].groupby("block").size().to_dict()},
           "strike_distance_from_50c": {q: round(float((d.mid240 - .5).abs().quantile(float(q))), 3) for q in ("0.5", "0.75", "0.9")}}
    ruler(d).to_csv(safe_out(HERE / "ruler.csv"), index=False)

    res["weight"] = {"judged": weight(d), "without_179_games": weight(d[~d.read_in_179]), "games_179_only": weight(d[d.read_in_179]),
                     "regular": weight(d[d.season_type != "playoffs"]), "playoffs": weight(d[d.season_type == "playoffs"]),
                     "mid_at_60": weight(d, 60), "mid_at_30": weight(d, 30),
                     "by_stat": {s: weight(d[d.stat == s]) for s in STATS}}
    for s, adj in zip(STATS, holm([res["weight"]["by_stat"][s]["p"] for s in STATS])):
        res["weight"]["by_stat"][s]["p_holm"] = round(float(adj["p_adj"]), 5)
    res["blend"] = blend(d)
    # cut added after the first look: does the weight live where Kalshi's middle is a price you can get
    sp = (d.ask240 - d.bid240).round(4)
    res["by_spread"] = {}
    for name, m in (("2c_or_less", sp <= .025), ("4c_or_less", sp <= .045), ("6c_or_less", sp <= .065), ("7c_or_more", sp > .065)):
        cell = {"weight": weight(d[m]), "blend_minus_mid": blend(d[m])["blend_minus_mid"]}
        if name == "4c_or_less":
            cell["by_stat"] = {s: weight(d[m & (d.stat == s)]) for s in STATS}
        res["by_spread"][name] = cell
    j = res["weight"]["judged"]
    res["bar_met"] = bool(j["lo"] > 0 and res["blend"]["logloss_blend"] < res["blend"]["logloss_mid"])

    x = side_rows(d)
    res["tree"] = {"rows": len(x), "quotes": int(x.qid.nunique())}
    for name, levels in (("declared", LEVELS), ("without_our_price", tuple(k for k in LEVELS if k != "gap"))):
        bets, armed = graded(x, levels)
        res["tree"][name] = net_line(bets, armed, x)
    for side in ("over", "under"):
        res["tree"][f"always_{side}"] = mean_ci(x[x.side == side], "net", alpha=0.10)
    res["tree"]["shuffled"] = shuffled(x, LEVELS)
    res["tree"]["planted_3c"] = planted(x, LEVELS)
    leaf = fit(x, LEVELS)
    leaf["armed_on_all"] = (leaf.G >= MIN_LEAF) & (leaf.lo > 0)
    leaf = leaf[leaf.G >= MIN_LEAF].drop(columns=["root", "var"]).rename(columns={"G": "games", "m": "raw_mean", "mean": "pooled_mean"})
    leaf.sort_values("lo", ascending=False).round(4).to_csv(safe_out(HERE / "leaves.csv"), index=False)
    res["tree"]["leaves_with_20_games"] = len(leaf)
    res["tree"]["leaves_armed_on_all_rows"] = int(leaf.armed_on_all.sum())
    res["resting"] = resting(d)
    safe_out(HERE / "RESULT.json").write_text(json.dumps(res, indent=1, default=float) + "\n")
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
