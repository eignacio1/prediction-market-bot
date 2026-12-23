"""W173.2: overs test and routed tree. usage: analyze.py <NHL_EVENTS dir> prices|overs|tree   (writes *.json beside this file)

`prices` reads no outcome (it gives the price-only detectable effect). `overs` and `tree` follow SPEC.md."""
import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent.parent / "src"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.decision_trees.leaf_map import LeafMap  # noqa: E402
from prediction_market_bot.quant.money import fee  # noqa: E402
import rows as R  # noqa: E402

NOW = datetime.now(timezone.utc)
SEED, DRAWS, Z80 = 1732, 2000, 0.8416
ARMS = ("RIDE", "FADE", "FOLLOW")


def dump(name, doc):
    safe_out(HERE / name).write_text(json.dumps(doc, indent=1, default=float))


def cost(series, price):
    return price + fee(series, price, 1, at=NOW)


def boot(df, col, q=(0.05, 0.95)):
    """Mean of col over rows, games resampled with replacement."""
    if not len(df):
        return {"n": 0, "games": 0}
    g = df.groupby("game_id")[col].agg(["sum", "count"])
    w = np.random.default_rng(SEED).multinomial(len(g), np.ones(len(g)) / len(g), size=DRAWS)
    d = (w @ g["sum"].values) / np.maximum(w @ g["count"].values, 1)
    lo, hi = np.quantile(d, q)
    return {"n": int(len(df)), "games": int(len(g)), "mean": float(df[col].mean()), "lo": float(lo), "hi": float(hi),
            "se": float(d.std()), "p_le0": float((d <= 0).mean())}


def overs_rows(t):
    m = (t.h == 0) & (((t.family == "total") & t.mid.between(0.02, 0.25)) | ((t.family == "goal") & t.mid.between(0.02, 0.20)))
    o = t[m].copy()
    o["cost_touch"] = [cost(s, 1 - b) for s, b in zip(o.series, o.bid)]
    o["cost_mid"] = [cost(s, 1 - x) for s, x in zip(o.series, o.mid)]
    return o


def price_only_mde(df, p_win):
    """2.49 x sd of the pooled mean when outcomes are drawn from the quoted mids (totals in one game move together)."""
    rng = np.random.default_rng(SEED)
    games, gi = np.unique(df.game_id.values, return_inverse=True)
    shared = (df.family == "total").values
    out = []
    for _ in range(DRAWS):
        u = np.where(shared, rng.random(len(games))[gi], rng.random(len(df)))
        yes = (u < df.mid.values).astype(float)
        out.append(np.mean(np.where(p_win, yes, 1 - yes)))
    return float(2.49 * np.std(out))


def prices(t, counts, fx):
    o = overs_rows(t)
    o["fit"] = [fx[g]["fit"] for g in o.game_id]
    res = {"counts": counts, "games_fit": int(sum(fx[g]["fit"] for g in t.game_id.unique())),
           "games_judge": int(sum(not fx[g]["fit"] for g in t.game_id.unique()))}
    for name, part in (("fit", o[o.fit]), ("judge", o[~o.fit])):
        res["overs_" + name] = {"rows": len(part), "games": int(part.game_id.nunique()),
                                "mde": price_only_mde(part, np.ones(len(part), bool)),
                                "half_spread_plus_fee": float((part.cost_touch - (1 - part.mid)).mean()),
                                "by_family": part.family.value_counts().to_dict()}
    return res


def overs(t, fx, y):
    o = overs_rows(t)
    o["fit"] = [fx[g]["fit"] for g in o.game_id]
    o["v"] = o.ticker.map(y)
    missing = int(o.v.isna().sum())
    o = o.dropna(subset=["v"])
    o["touch"] = (1 - o.v) - o.cost_touch
    o["midnet"] = (1 - o.v) - o.cost_mid
    o["gross_mid"] = o.mid - o.v
    o["price"] = pd.cut(o.mid, [0.0, 0.05, 0.10, 0.15, 0.25], labels=["2-5", "5-10", "10-15", "15-25"])
    res = {"no_result": missing}
    for split, part in (("judge", o[~o.fit]), ("fit", o[o.fit])):
        cuts = {"all": part, "total": part[part.family == "total"], "goal": part[part.family == "goal"]}
        cuts.update({f"price {k}": v for k, v in part.groupby("price", observed=True)})
        res[split] = {k: {c: boot(v, c) for c in ("touch", "midnet", "gross_mid")} | {"mean_mid": float(v.mid.mean()) if len(v) else None,
                      "yes_rate": float(v.v.mean()) if len(v) else None} for k, v in cuts.items()}
    early = t[(((t.family == "total") & t.mid.between(0.02, 0.25)) | ((t.family == "goal") & t.mid.between(0.02, 0.20))) & (t.h > 0)].copy()
    early["v"] = early.ticker.map(y)
    early = early.dropna(subset=["v"])
    early["touch"] = [(1 - v) - cost(s, 1 - b) for v, s, b in zip(early.v, early.series, early.bid)]
    early["midnet"] = [(1 - v) - cost(s, 1 - x) for v, s, x in zip(early.v, early.series, early.mid)]
    early["fit"] = [fx[g]["fit"] for g in early.game_id]
    res["hours"] = {f"{'fit' if f else 'judge'} h={h}": {c: boot(v, c) for c in ("touch", "midnet")} for (f, h), v in early.groupby(["fit", "h"])}
    nights = defaultdict(int)
    for g in o[~o.fit].game_id:
        nights[fx[g]["date"]] += 1
    res["judge_rows_per_game"] = len(o[~o.fit]) / max(o[~o.fit].game_id.nunique(), 1)
    j = o[~o.fit]
    res["judge_touch_tradable"] = boot(j[(j.age <= 3600) & (j.vol > 0)], "touch")
    best3 = j.groupby("game_id").touch.sum().nlargest(3).index
    res["judge_touch_without_best_3_games"] = boot(j[~j.game_id.isin(best3)], "touch")
    res["judge_median_last_hour_volume"] = float(o[~o.fit].vol.median())
    low = o.ticker.str.startswith("KXNHLTOTAL") & o.ticker.str.rsplit("-", n=1).str[1].isin(["6", "7"])  # 5.5 / 6.5 strikes
    res["judge_rows_at_5.5_or_6.5"] = int((low & ~o.fit).sum())
    res["judge_touch_without_5.5_6.5"] = boot(o[~o.fit & ~low], "touch")
    return res


# ---------------------------------------------------------------- tree
def arm_table(t, y):
    t = t[t.bin.notna()].copy()
    t["v"] = t.ticker.map(y)
    t = t.dropna(subset=["v"])
    ride, fade, follow = [], [], []
    for r in t.itertuples():
        fav_cost = cost(r.series, r.ask if r.fav_yes else 1 - r.bid)
        oth_cost = cost(r.series, 1 - r.bid if r.fav_yes else r.ask)
        fav_pay = r.v if r.fav_yes else 1 - r.v
        ride.append(fav_pay - fav_cost)
        fade.append((1 - fav_pay) - oth_cost)
        follow.append(ride[-1] if r.move == "up" else fade[-1] if r.move == "down" else np.nan)
    t["RIDE"], t["FADE"], t["FOLLOW"] = ride, fade, follow
    return t


def stats(df, arm):
    """(mean, clustered se, games)"""
    d = df[["game_id", arm]].dropna()
    g = d.game_id.nunique()
    if g < 2:
        return None
    mean = d[arm].mean()
    res = (d[arm] - mean).groupby(d.game_id).sum()
    se = float(np.sqrt((res ** 2).sum() * g / (g - 1)) / len(d))
    mid = df.loc[d.index, "mid"]
    return float(mean), max(se, float(np.sqrt((mid * (1 - mid)).mean() / g))), g  # floor: SPEC expert sheet line 7


def choose(child, parent, min_games=10):
    """Partial pooling toward the parent; best arm whose pooled lower 80% bound is positive."""
    best = None
    for a in ARMS:
        c, p = stats(child, a), stats(parent, a)
        if c is None or p is None or c[2] < min_games:
            continue
        w = c[2] / (c[2] + 50)
        val = w * c[0] + (1 - w) * p[0]
        sd = np.sqrt(w ** 2 * c[1] ** 2 + (1 - w) ** 2 * p[1] ** 2)
        if val - Z80 * sd > 0 and (best is None or val > best[1]):
            best = (a, float(val), float(sd), int(c[2]))
    return best


def side_of(arm, fav_yes, move):
    fav = "yes" if fav_yes else "no"
    oth = "no" if fav_yes else "yes"
    if arm == "FOLLOW":
        return fav if move == "up" else oth if move == "down" else None
    return fav if arm == "RIDE" else oth


def serving(t, y):
    """Net per row under the serving leaf_map.json on the same rows (NaN = no bet)."""
    lm = LeafMap.load()
    market = {"total": "NHL_GAME_TOTAL", "spread": "NHL_PUCK_LINE", "winner": "NHL_MONEYLINE"}
    band = {24: "T1", 6: "T2", 0: "T3"}
    out, why = [], defaultdict(int)
    for r in t.itertuples():
        if r.family not in market or r.h not in band:
            out.append(np.nan)
            why["no serving cell"] += 1
            continue
        mirror = r.family == "winner" and r.mid < 0.5  # the map's moneyline row is the favoured team's ticker
        mid = 1 - r.mid if mirror else r.mid
        prev = None if pd.isna(r.prev_mid) else (1 - r.prev_mid if mirror else r.prev_mid)
        d = lm.decide(lm.row_for("NHL", market[r.family], band[r.h], mid, prev, r.ticker, r.bid, r.ask))
        why[d.arm if d.side else d.reason] += 1
        if not d.side:
            out.append(np.nan)
            continue
        side = d.side if not mirror else {"yes": "no", "no": "yes"}[d.side]
        q = r.ask if side == "yes" else 1 - r.bid
        out.append((r.v if side == "yes" else 1 - r.v) - cost(r.series, q))
    return out, dict(why)


def tree(t, fx, y):
    t = arm_table(t, y)
    t["fit"] = [fx[g]["fit"] for g in t.game_id]
    fit, judge = t[t.fit], t[~t.fit].copy()
    parents = {k: v for k, v in fit.groupby(["family", "bin"])}
    leaves = {}
    for k, v in fit.groupby(["family", "h", "bin", "move"]):
        best = choose(v, parents[(k[0], k[2])])
        leaves["|".join(map(str, k))] = {"arm": best[0] if best else "NO_BET", "pooled": best[1] if best else None,
                                        "sd": best[2] if best else None, "fit_games": int(v.game_id.nunique()), "fit_rows": int(len(v))}
    judge["leaf"] = [f"{a}|{b}|{c}|{d}" for a, b, c, d in zip(judge.family, judge.h, judge.bin, judge.move)]
    judge["arm"] = [leaves.get(k, {}).get("arm", "NO_BET") for k in judge.leaf]
    judge["net"] = [np.nan if a == "NO_BET" else row[a] for a, (_, row) in zip(judge.arm, judge.iterrows())]
    routed = judge.dropna(subset=["net"])
    sides = [side_of(a, f, m) == "yes" for a, f, m in zip(routed.arm, routed.fav_yes, routed.move)]
    res = {"fit_games": int(fit.game_id.nunique()), "judge_games": int(judge.game_id.nunique()), "fit_rows": len(fit), "judge_rows": len(judge),
           "leaves_seen": len(leaves), "leaves_routed": sum(v["arm"] != "NO_BET" for v in leaves.values()),
           "judge_mde_price_only": price_only_mde(routed, np.array(sides)) if len(routed) else None,
           "primary": boot(routed, "net"),
           "by_family": {k: boot(v, "net") for k, v in routed.groupby("family")},
           "by_arm": {k: boot(v, "net") for k, v in routed.assign(
               name=["sell longshot" if a == "RIDE" and b in ("85-92", "92-98") else "pot of gold" if a == "FADE" and b in ("85-92", "92-98") else a
                     for a, b in zip(routed.arm, routed["bin"])]).groupby("name")}}
    judge["serve"], res["serving_why"] = serving(judge, y)
    res["serving"] = boot(judge.dropna(subset=["serve"]), "serve")
    either = judge[judge.net.notna() | judge.serve.notna()].copy()
    either["diff"] = either.net.fillna(0) - either.serve.fillna(0)
    res["paired_tree_minus_serving"] = boot(either, "diff")
    bh = []
    for k, v in routed.groupby("leaf"):
        if v.game_id.nunique() >= 10:
            bh.append((k, leaves[k]["arm"], boot(v, "net")))
    bh.sort(key=lambda x: x[2]["p_le0"])
    passed = max([i for i, x in enumerate(bh) if x[2]["p_le0"] <= 0.10 * (i + 1) / len(bh)], default=-1)
    res["leaf_tests"] = len(bh)
    res["leaves_pass_bh"] = [{"leaf": k, "arm": a, **s} for k, a, s in bh[: passed + 1]]
    res["routed_leaves"] = [{"leaf": k, **v, "judge": boot(routed[routed.leaf == k], "net")} for k, v in leaves.items() if v["arm"] != "NO_BET"]
    res["flips"] = flips(t, fx, leaves)
    dump("leaf_map_challenger_w173_nhl.json", {
        "source": "12_EXPLORATORY/tree_refit_nhl/RESULT_W173_2.md (EXP-W173.2, EXPLORATORY challenger, never serving)",
        "key": "family|hours_to_start|favprice_bin|favoured_side_move", "fit_games": res["fit_games"], "test_games": res["judge_games"],
        "note": "arm chosen on games before 2026-02-01 only", "leaves": leaves})
    return res


def flips(t, fx, leaves):
    t = t.copy()
    vmed = t[t.fit].groupby("family").vol.median().to_dict()
    xmed = np.median([v["xg_total"] for v in fx.values() if v["fit"] and v["xg_total"] is not None])
    lev = defaultdict(list)
    for r in t.itertuples():
        f = fx[r.game_id]
        lev["back_to_back"].append("yes" if f["b2b"] else "no")
        lev["backup_goalie"].append(None if r.h > 2 or f["backup"] is None else "yes" if f["backup"] else "no")
        if r.family in ("total", "goal"):
            x = None if f["xg_total"] is None else "high" if f["xg_total"] >= xmed else "low"
        else:
            tail = r.ticker.rsplit("-", 1)[1].rstrip("0123456789")
            other = [c for c in f["teams"] if c != tail]
            fav, opp = (tail, other[0]) if r.fav_yes else (other[0], tail)
            x = None if fav not in f["share"] or opp not in f["share"] else "fav better" if f["share"][fav] >= f["share"][opp] else "fav worse"
        lev["xg_form"].append(x)
        lev["spread"].append("tight" if r.spread <= 0.03 + 1e-9 else "wide")
        lev["volume"].append("high" if r.vol > vmed.get(r.family, 0) else "low")
    for k, v in lev.items():
        t[k] = v
    t["leaf"] = [f"{a}|{b}|{c}|{d}" for a, b, c, d in zip(t.family, t.h, t.bin, t.move)]
    cells = [(k, "leaf", k, v["arm"]) for k, v in leaves.items() if v["arm"] != "NO_BET"]
    for (fam, b), v in t[t.fit].groupby(["family", "bin"]):
        best = choose(v, v)
        cells.append((f"{fam}|{b}", "parent", (fam, b), best[0] if best else "NO_BET"))
    tried, out = 0, []
    for name, kind, key, arm in cells:
        cell = t[t.leaf == key] if kind == "leaf" else t[(t.family == key[0]) & (t["bin"] == key[1])]
        cfit, cj = cell[cell.fit], cell[~cell.fit]
        for factor in lev:
            for level, child in cfit.groupby(factor):
                if child.game_id.nunique() < 10:
                    continue
                tried += 1
                best = choose(child, cfit)
                new = best[0] if best else "NO_BET"
                if new == arm:
                    continue
                check = new if new != "NO_BET" else arm
                a, b = stats(child, check), stats(cj[cj[factor] == level], check)
                if a is None or b is None or b[2] < 10:
                    continue
                out.append({"cell": name, "factor": factor, "level": level, "from": arm, "to": new, "scored_arm": check,
                            "fit_net": a[0], "judge_net": b[0], "judge_games": b[2], "agrees": bool(np.sign(a[0]) == np.sign(b[0]))})
    return {"tried": tried, "flips": len(out), "agree": sum(x["agrees"] for x in out), "list": out}


if __name__ == "__main__":
    store, stage = sys.argv[1], sys.argv[2]
    t, counts = R.load(extra=stage != "tree")  # the TREE keeps the drawn games
    fx = R.factors(store)
    if stage == "prices":
        res = prices(t, counts, fx)
    else:
        y = R.outcomes()
        res = overs(t, fx, y) if stage == "overs" else tree(t, fx, y)
    dump(f"{stage}.json", res)
    print(json.dumps({k: v for k, v in res.items() if k not in ("routed_leaves", "flips")}, indent=1, default=float))
