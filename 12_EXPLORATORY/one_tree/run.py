"""W174.1: pool the NBA, MLB and NFL game-line rows into 12 state leaves and test each at three entry prices. SPEC.md.
    python3 12_EXPLORATORY/one_tree/run.py            (writes pooled.csv.gz and results.json beside this file)
"""
import hashlib
import json
import math
import random
import sys
from datetime import datetime, timezone
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path[:0] = [str(EXP.parent / "src"), str(EXP / "bet_selectivity"), str(EXP)]
import bet_rules as br  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import money  # noqa: E402
from prediction_market_bot.quant.inference import benjamini_hochberg  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

SOURCES = {"NBA": EXP / "tree_refit_nba/rows_w173_1.csv.gz", "MLB": EXP / "tree_refit_mlb/quotes.csv.gz",
           "NFL": EXP / "tree_refit_nfl/nfl_rows.csv.gz"}
TIMES = ("24h", "6h", "last")
BINS = ((0.50, "50-65"), (0.65, "65-80"), (0.80, "80-92"), (0.92, "92-98"))
ARMS = ("ride", "fade", "follow")
PRICES = ("touch", "resting", "mid")
SAVING, SEED, FEE_AT = 0.005, 1741, datetime(2026, 12, 23, tzinfo=timezone.utc)
SPORTS = ("NBA", "MLB", "NFL")
Z = NormalDist().inv_cdf


def load(sport):
    """(rows with sport, game, date, ticker, time, bid, ask, y; drop counts). Factor columns are never read."""
    p = SOURCES[sport]
    if sport == "NBA":
        d = pd.read_csv(p, usecols=["game", "date", "ticker", "band", "bid", "ask", "y"])
        d["time"] = d.band.map({"T1": "24h", "T2": "6h", "T3": "last"})
    elif sport == "MLB":
        d = pd.read_csv(p, usecols=["game_pk", "date", "ticker", "hrs", "bid", "ask", "y"]).rename(columns={"game_pk": "game"})
        d["time"] = d.hrs.map({24: "24h", 6: "6h", 0: "last"})
    else:
        d = pd.read_csv(p, usecols=["game_id", "gameday", "market_ticker", "band", "yes_bid", "yes_ask", "y"]).rename(
            columns={"game_id": "game", "gameday": "date", "market_ticker": "ticker", "yes_bid": "bid", "yes_ask": "ask"})
        d["time"] = d.band.map({"T1": "24h", "T2": "6h", "T3": "last"})
    funnel = {"source_rows": len(d), "source_games": int(d.game.nunique())}
    d["sport"], d["game"] = sport, sport + ":" + d.game.astype(str)

    def drop(name, bad):
        funnel[name] = int(bad.sum())
        return d[~bad]

    d = drop("time_not_in_spec", d.time.isna())
    d = drop("bad_quote", ~((d.bid > 0) & (d.ask < 1) & (d.bid <= d.ask + 1e-9)))
    d = drop("spread_over_10c", d.ask - d.bid > 0.10 + 1e-9)
    d = d.assign(mid=((d.bid + d.ask) / 2).round(6))
    d = drop("favourite_over_98c", np.maximum(d.mid, 1 - d.mid) > 0.98 + 1e-9)
    d = drop("result_not_0_or_1", ~d.y.isin([0, 1]))
    funnel["duplicate_contract_time"] = int(d.duplicated(["ticker", "time"]).sum())
    d = d.drop_duplicates(["ticker", "time"])
    funnel.update(rows=len(d), games=int(d.game.nunique()))
    return d[["sport", "game", "date", "ticker", "time", "bid", "ask", "mid", "y"]].reset_index(drop=True), funnel


def add_moves(d):
    """move = mid less the mid at the previous SPEC time on the same ticker, in this row's frame. NBA winner rows are
    stored from the favourite's side, so an earlier row whose result differs was stored from the other side."""
    cur = d.set_index(["ticker", "time"])[["mid", "y"]].to_dict("index")
    prev_of = {"6h": "24h", "last": "6h"}
    out = []
    for t, tm, mid, y in zip(d.ticker, d.time, d.mid, d.y):
        q = cur.get((t, prev_of.get(tm)))
        if q is None:
            out.append(np.nan)
            continue
        out.append(round(mid - (q["mid"] if q["y"] == y else 1 - q["mid"]), 6))
    return d.assign(move=out)


def score(d):
    """One net column per (price, arm); NaN = the arm takes no position."""
    fav_yes = (d.mid >= 0.5).to_numpy()
    fav = np.where(fav_yes, d.mid, 1 - d.mid)
    d = d.assign(fav=fav, band=[[n for lo, n in BINS if f >= lo - 1e-9][-1] for f in fav])
    d["leaf"] = d.band + "|" + d.time
    move = d.move.to_numpy()
    side = {"ride": fav_yes, "fade": ~fav_yes, "follow": move > 0}
    on = {"ride": np.ones(len(d), bool), "fade": np.ones(len(d), bool), "follow": np.abs(np.nan_to_num(move)) >= 0.005 - 1e-9}
    cache = {}

    def fee(ticker, q):
        key = (ticker.split("-")[0], round(float(q), 4))
        if key not in cache:
            cache[key] = money.fee(key[0], key[1], 100, at=FEE_AT) / 100
        return cache[key]

    for arm in ARMS:
        yes = side[arm]
        pay = np.where(yes, d.y, 1 - d.y)
        q = np.where(yes, d.ask, 1 - d.bid)
        touch = pay - q - np.array([fee(t, x) for t, x in zip(d.ticker, q)])
        for price, v in (("touch", touch), ("resting", touch + SAVING), ("mid", pay - np.where(yes, d.mid, 1 - d.mid))):
            d[f"{price}_{arm}"] = np.where(on[arm], v, np.nan)
        d[f"q_{arm}"] = np.where(on[arm], q, np.nan)
    return d


def split(d):
    """Within each sport, games in date order are paired and a seeded coin sends one of each pair to fit."""
    rng, part = random.Random(SEED), {}
    for s in SPORTS:
        games = [g for _, g in sorted(set(zip(d[d.sport == s].date, d[d.sport == s].game)))]
        for i in range(0, len(games), 2):
            pair = games[i:i + 2]
            first = rng.random() < 0.5
            for j, g in enumerate(pair):
                part[g] = "fit" if (j == 0) == first else "judge"
    return d.assign(part=d.game.map(part))


def stat(d, col, arm, floor=True):
    """Game-clustered mean of one net column, SE floored at sqrt(q(1-q)/games)."""
    x = d[col].to_numpy()
    ok = ~np.isnan(x)
    if not ok.any():
        return None
    games = d.game.to_numpy()[ok]
    c = clustered_mean(x[ok], games)
    q = float(np.mean(d[f"q_{arm}"].to_numpy()[ok]))
    se = c["se"]
    low = math.sqrt(max(q * (1 - q), 0) / c["n_clusters"])
    floored = se is None or math.isnan(se) or se < low
    if floor and floored:
        se = low
    return {"mean": c["mean"], "se": se, "rows": c["n_rows"], "games": c["n_clusters"], "q": q, "floor_binds": bool(floored),
            "se_unfloored": c["se"]}


def usable(s):
    return bool(s) and s["games"] >= br.MIN_GAMES and s["rows"] >= br.MIN_ROWS and s["se"] is not None and s["se"] > 0


def gate_fit(stats, leaves):
    """bet_rules BH10 over (leaf x arm). {leaf: arm} for the leaves that pass on fit."""
    arr = {k: np.full((len(leaves), len(ARMS)), np.nan) for k in ("mean", "se", "rows", "games")}
    for i, leaf in enumerate(leaves):
        for a, arm in enumerate(ARMS):
            s = stats.get((leaf, arm))
            if s:
                for k in arr:
                    arr[k][i, a] = s[k]
    pick, _ = br.apply_rule("BH10", arr["mean"], arr["se"], np.nan_to_num(arr["rows"]), np.nan_to_num(arr["games"]), None)
    return {leaves[i]: ARMS[a] for i, a in enumerate(pick) if a >= 0}


def mid_fit(stats):
    """Two-sided BH 10% over ride and follow leaf-arms at the mid. {(leaf, arm)} that show a bias on fit."""
    keys = [k for k, s in stats.items() if k[1] != "fade" and usable(s)]
    p = [2 * (1 - NormalDist().cdf(abs(stats[k]["mean"] / stats[k]["se"]))) for k in keys]
    return {k for k, keep in zip(keys, benjamini_hochberg(p, q=0.10) if keys else []) if keep}


def chi2_sf(x, df):
    if df == 1:
        return math.erfc(math.sqrt(x / 2))
    if df == 2:
        return math.exp(-x / 2)
    raise ValueError(df)


def agreement(fit, col, arm, floor=True):
    """Cochran's Q across the sports with enough games, and the sport furthest from the inverse-variance pool of the others."""
    per = {s: stat(fit[fit.sport == s], col, arm, floor) for s in SPORTS}
    per = {s: v for s, v in per.items() if v and v["games"] >= br.MIN_GAMES}
    if len(per) < 2:
        return {"per": per, "p": None, "apart": None}

    def pool(keys):
        w = {k: 1 / per[k]["se"] ** 2 for k in keys}
        return sum(w[k] * per[k]["mean"] for k in keys) / sum(w.values()), 1 / sum(w.values())

    mean, _ = pool(per)
    q = sum((v["mean"] - mean) ** 2 / v["se"] ** 2 for v in per.values())
    gap = {}
    for k in per:
        m, var = pool([j for j in per if j != k])
        gap[k] = abs(per[k]["mean"] - m) / math.sqrt(per[k]["se"] ** 2 + var)
    return {"per": per, "p": chi2_sf(q, len(per) - 1), "apart": max(gap, key=gap.get)}


def main():
    frames, funnels, hashes = [], {}, {}
    for s in SPORTS:
        d, funnels[s] = load(s)
        frames.append(d)
        hashes[s] = hashlib.sha256(SOURCES[s].read_bytes()).hexdigest()[:16]
    d = split(score(add_moves(pd.concat(frames, ignore_index=True))))
    keep = ["sport", "game", "date", "part", "ticker", "time", "bid", "ask", "mid", "y", "move", "leaf"]
    d[keep].to_csv(safe_out(HERE / "pooled.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    leaves = [f"{n}|{t}" for t in TIMES for _, n in BINS]
    fit, judge = d[d.part == "fit"], d[d.part == "judge"]
    out = {"seed": SEED, "input_sha256_16": hashes, "funnel": funnels,
           "games": {p: d[d.part == p].groupby("sport").game.nunique().to_dict() for p in ("fit", "judge")},
           "leaves": {}, "yardstick": {}, "survivors": {}}
    agree = {}
    for price in PRICES:
        for floor in (True, False):
            sf = {(lf, a): stat(fit[fit.leaf == lf], f"{price}_{a}", a, floor) for lf in leaves for a in ARMS}
            sf = {k: v for k, v in sf.items() if v}
            tag = price + ("" if floor else "_unfloored")
            passed = mid_fit(sf) if price == "mid" else set(gate_fit(sf, leaves).items())
            res = []
            for lf, a in sorted(passed):
                j = stat(judge[judge.leaf == lf], f"{price}_{a}", a, floor)
                ok = bool(j) and (j["mean"] * sf[(lf, a)]["mean"] > 0 if price == "mid" else j["mean"] > 0)
                res.append({"leaf": lf, "arm": a, "fit": sf[(lf, a)], "judge": j, "survives": ok})
            out["survivors"][tag] = res
        for lf in leaves:
            for a in ARMS:
                col = f"{price}_{a}"
                cell = out["leaves"].setdefault(lf, {}).setdefault(a, {})
                cell[price] = {p: stat(x[x.leaf == lf], col, a) for p, x in (("fit", fit), ("judge", judge), ("all", d))}
                agree[(price, lf, a)] = agreement(fit[fit.leaf == lf], col, a)
        keys = [k for k in agree if k[0] == price and agree[k]["p"] is not None]
        rej = benjamini_hochberg([agree[k]["p"] for k in keys], q=0.10)
        for k, r in zip(keys, rej):
            agree[k]["sports_differ"] = bool(r)
        for a in ARMS:
            out["yardstick"].setdefault(a, {})[price] = {n: stat(x, f"{price}_{a}", a) for n, x in
                                                        [("pooled", d), *[(s, d[d.sport == s]) for s in SPORTS]]}
    for (price, lf, a), v in agree.items():
        if v.get("sports_differ"):
            rest = d[(d.leaf == lf) & (d.sport != v["apart"])]
            v["without_apart"] = {p: stat(rest[rest.part == p], f"{price}_{a}", a) for p in ("fit", "judge")}
        out["leaves"][lf][a][price]["sports"] = v
    # variant: the same agreement test and detectable effect with the clustered SE alone (the floor binds on most leaves)
    free = {(lf, a): agreement(fit[fit.leaf == lf], f"mid_{a}", a, False) for lf in leaves for a in ARMS}
    keys = [k for k in free if free[k]["p"] is not None]
    out["sports_unfloored"] = {f"{k[0]}|{k[1]}": {"p": free[k]["p"], "apart": free[k]["apart"], "differ": bool(r)}
                               for k, r in zip(keys, benjamini_hochberg([free[k]["p"] for k in keys], q=0.10))}
    for tag, floor in (("mde_bh_first_step", True), ("mde_bh_first_step_unfloored", False)):
        out[tag] = {}
        for lf in leaves:
            for a in ARMS:
                s = stat(fit[fit.leaf == lf], f"touch_{a}", a, floor)
                if usable(s):
                    out[tag][f"{lf}|{a}"] = (Z(1 - 0.10 / 12) + Z(0.80)) * s["se"]
    safe_out(HERE / "results.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"funnel": funnels, "games": out["games"]}))
    report(out, leaves)


def report(out, leaves):
    c = lambda s: "-" if not s else f"{100 * s['mean']:+.2f} ({100 * (s['se'] or 0):.2f}{'*' if s['floor_binds'] else ''}) g{s['games']}"
    for price in PRICES:
        print(f"\n== {price}: leaf arm | fit | judge | all | sports all-fit (p, differ, apart)")
        for lf in leaves:
            for a in ARMS:
                v = out["leaves"][lf][a][price]
                if v["all"]:
                    g = v["sports"]
                    per = " ".join(f"{k} {100 * x['mean']:+.1f}" for k, x in g["per"].items())
                    tail = "" if g["p"] is None else f" p={g['p']:.3f} {g.get('sports_differ')} {g['apart'] if g.get('sports_differ') else ''}"
                    print(f"{lf:11} {a:6} | {c(v['fit'])} | {c(v['judge'])} | {c(v['all'])} | {per}{tail}")
    print("\n== survivors")
    for tag, res in out["survivors"].items():
        print(tag, [(r["leaf"], r["arm"], round(100 * r["fit"]["mean"], 2), r["judge"] and round(100 * r["judge"]["mean"], 2), r["survives"]) for r in res])
    print("\n== yardstick")
    for a, v in out["yardstick"].items():
        for price, x in v.items():
            print(a, price, " | ".join(f"{k} {c(s)}" for k, s in x.items()))
    for tag in ("mde_bh_first_step", "mde_bh_first_step_unfloored"):
        mde = [100 * x for x in out[tag].values()]
        print(tag, "c: min %.2f median %.2f max %.2f" % (min(mde), float(np.median(mde)), max(mde)))
        print({k: round(100 * x, 2) for k, x in out[tag].items()})
    print("sports differ, unfloored:", {k: v for k, v in out["sports_unfloored"].items() if v["differ"] or v["p"] < 0.1})


if __name__ == "__main__":
    main()
