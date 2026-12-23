"""W173.3 score (SPEC.md). Stages, run in this order:
  build <raw_dir>   join quotes to the engine; writes quotes.csv.gz (the committed compact table)
  fit               engine correction + tree on fit games only; writes fit_frozen.json and leaf_map_mlb_challenger.json
  judge             one look; writes results.json
"""
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant import money, retro_route as rr  # noqa: E402
from prediction_market_bot.quant.inference import benjamini_hochberg  # noqa: E402

ENGINE = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees/w800-mlb-board-draws/"
              "12_EXPLORATORY/mlb_engine/w160_3/_cache/w160_3_base_2000.parquet")
STORE = Path.home() / "mlb_store/tables/games.parquet"
SPLIT, NOW = "2026-07-15", datetime(2026, 12, 23, tzinfo=timezone.utc)
RNG = np.random.default_rng(1733)
ARMS = ("RIDE", "FADE", "FOLLOW", "MODEL")
KINDS = {"winner": ("p_home_ml", "KXMLBGAME", "MLB_MONEYLINE", "winner"),
         **{f"total_{k}": (f"ge_total_{k}", "KXMLBTOTAL", "MLB_GAME_TOTAL", "total") for k in (8, 9, 10)},
         **{f"team_{s}": (f"{s}_runs_ge_4", "KXMLBTEAMTOTAL", "MLB_TEAM_TOTAL", "team") for s in ("home", "away")},
         **{f"spread_{s}": (f"{s}_by_ge_2", "KXMLBSPREAD", "MLB_RUN_LINE", "spread") for s in ("home", "away")}}


def statcast_y(kind, h, a):
    if kind == "winner":
        return int(h > a)
    if kind.startswith("total_"):
        return int(h + a >= int(kind[6:]))
    if kind.startswith("team_"):
        return int((h if kind.endswith("home") else a) >= 4)
    return int((h - a if kind.endswith("home") else a - h) >= 2)


def fee(series, price):
    return money.fee(series, float(price), 100, at=NOW) / 100


def logit(p):
    p = np.clip(p, 0.001, 0.999)
    return np.log(p / (1 - p))


def sig(x):
    return 1 / (1 + np.exp(-x))


def logloss(y, p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def boot(values, games, n=4000):
    """Mean of rows with a game-clustered 90% bootstrap interval."""
    d = pd.DataFrame({"v": values, "g": games}).dropna()
    if d.empty:
        return {"mean": None, "lo90": None, "hi90": None, "rows": 0, "games": 0}
    a = d.groupby("g").v.agg(["sum", "count"]).to_numpy()
    idx = RNG.integers(0, len(a), (n, len(a)))
    m = a[idx, 0].sum(1) / a[idx, 1].sum(1)
    return {"mean": round(float(d.v.mean()), 5), "lo90": round(float(np.quantile(m, .05)), 5),
            "hi90": round(float(np.quantile(m, .95)), 5), "rows": int(len(d)), "games": int(len(a))}


# ---------------------------------------------------------------- build
def build(raw):
    games = json.loads((raw / "games.json").read_text())
    res = {m["ticker"]: m["result"] for f in raw.glob("markets_*.json") for m in json.loads(f.read_text())}
    candles = {}
    for f in ("candles.jsonl", "candles_extra.jsonl"):
        for line in (raw / f).open():
            r = json.loads(line)
            candles[r["ticker"]] = r["c"]
    added = set(json.loads((raw / "extra_games.json").read_text()))
    eng = pd.read_parquet(ENGINE).set_index("game_pk")
    st = pd.read_parquet(STORE).set_index("game_pk")
    rows, c = [], {"games_pulled": 0, "doubleheader_dropped": 0, "no_engine": 0, "no_result": 0, "settle_disagree": 0, "contracts": 0, "quotes_missing": 0}
    for g in games["order"]:
        if not any(t in candles for _, t, _r in g["contracts"]):
            continue
        c["games_pulled"] += 1
        if re.search(r"G\d$", g["suffix"]):  # game_pk order is not play order, and the store has no start time
            c["doubleheader_dropped"] += 1
            continue
        if g["game_pk"] not in eng.index:
            c["no_engine"] += 1
            continue
        s = st.loc[g["game_pk"]]
        for kind, t, _r in g["contracts"]:
            if t not in candles:
                continue
            if res.get(t) not in ("yes", "no"):
                c["no_result"] += 1
                continue
            y = int(res[t] == "yes")
            c["settle_disagree"] += int(y != statcast_y(kind, s.home_runs, s.away_runs))
            c["contracts"] += 1
            for hrs in (24, 6, 2, 0):
                at = g["start"] - hrs * 3600
                q = next((x for x in reversed(candles[t]) if x[0] <= at), None)
                if not q or at - q[0] > 3 * 3600 or q[1] is None or q[2] is None:
                    c["quotes_missing"] += 1
                    continue
                bid, ask = float(q[1]), float(q[2])
                if not (0 < bid <= ask < 1):
                    c["quotes_missing"] += 1
                    continue
                rows.append((g["game_pk"], g["date"], t, kind, hrs, bid, ask, y, float(eng.loc[g["game_pk"], KINDS[kind][0]]),
                             "added" if g["game_pk"] in added else "main", round((at - q[0]) / 3600, 2)))
    d = pd.DataFrame(rows, columns="game_pk date ticker kind hrs bid ask y p_raw draw age_h".split())
    d.to_csv(safe_out(HERE / "quotes.csv.gz"), index=False, float_format="%.4f")
    c["dropped_at_match"] = games["dropped"]
    c["matched_games"] = games["matched"]
    safe_out(HERE / "build_counts.json").write_text(json.dumps(c, indent=1))
    print(c, len(d))


# ---------------------------------------------------------------- shared
def correction():
    """One logit shift per family, fit on every fit-period store game at the traded strikes (no prices)."""
    eng = pd.read_parquet(ENGINE).set_index("game_pk")
    st = pd.read_parquet(STORE)
    st = st[(st.game_date >= "2026-01-01") & (st.game_date <= SPLIT) & st.game_pk.isin(eng.index)]
    e = eng.loc[st.game_pk]
    out = {}
    for fam in ("total", "team", "spread", "winner"):
        ps, ys = [], []
        for kind, v in KINDS.items():
            if v[3] != fam:
                continue
            ps.append(e[v[0]].to_numpy())
            ys.append(np.array([statcast_y(kind, h, a) for h, a in zip(st.home_runs, st.away_runs)]))
        p, y = np.concatenate(ps), np.concatenate(ys)
        d = float(minimize(lambda x: logloss(y, sig(logit(p) + x[0])).sum(), [0.0]).x[0])
        out[fam] = {"shift": round(d, 4), "games": len(st), "mean_engine": round(float(p.mean()), 4),
                    "mean_real": round(float(y.mean()), 4)}
    return out


def rows_for(d, corr):
    """One row per contract x time with leaf fields and each arm's net (NaN = the arm takes nothing)."""
    d = d.copy()
    d["fam"] = d.kind.map(lambda k: KINDS[k][3])
    d["series"] = d.kind.map(lambda k: KINDS[k][1])
    d["mtype"] = d.kind.map(lambda k: KINDS[k][2])
    d["p"] = sig(logit(d.p_raw) + d.fam.map(lambda f: corr[f]["shift"]))
    d["mid"] = (d.bid + d.ask) / 2
    d = d.sort_values(["ticker", "hrs"], ascending=[True, False]).reset_index(drop=True)
    d["move"] = d.groupby("ticker").mid.diff().round(4)
    fy = [fee(s, a) for s, a in zip(d.series, d.ask)]
    fn = [fee(s, 1 - b) for s, b in zip(d.series, d.bid)]
    d["net_yes"] = d.y - d.ask - fy
    d["net_no"] = (1 - d.y) - (1 - d.bid) - fn
    d["edge_yes"] = d.p - d.ask - fy
    d["edge_no"] = (1 - d.p) - (1 - d.bid) - fn
    fav_yes = d.mid >= 0.5
    d["fav"] = np.where(fav_yes, d.mid, 1 - d.mid)
    d["RIDE"] = np.where(fav_yes, d.net_yes, d.net_no)
    d["FADE"] = np.where(fav_yes, d.net_no, d.net_yes)
    d["FOLLOW"] = np.where(d.move >= rr.FLAT_BAND, d.net_yes, np.where(d.move <= -rr.FLAT_BAND, d.net_no, np.nan))
    model = np.where((d.edge_yes > 0) & (d.edge_yes >= d.edge_no), d.net_yes, np.where(d.edge_no > 0, d.net_no, np.nan))
    d["MODEL"] = np.where(d.hrs <= 2, model, np.nan)
    d["price_bin"] = np.select([d.fav < .65, d.fav < .80, d.fav < .85, d.fav < .92], ["50-65", "65-80", "80-85", "85-92"], "92-98")
    d["time"] = d.hrs.map({24: "24h", 6: "6h", 2: "2h", 0: "last"})
    d["spread_bin"] = np.where((d.ask - d.bid).round(4) <= 0.03, "tight", "wide")
    d["move_bin"] = [rr.move_bin({"move": None if pd.isna(m) else m}) for m in d.move]
    d["half"] = np.where(d.date <= SPLIT, "fit", "judge")
    return d


LEVELS = (["price_bin"], ["price_bin", "mtype"], ["price_bin", "mtype", "time"], ["price_bin", "mtype", "time", "spread_bin"],
          ["price_bin", "mtype", "time", "spread_bin", "move_bin"])


def pooled(fit, arm):
    """Partial pooling down LEVELS: {full leaf tuple: (mean, sd, rows)} for one arm."""
    d = fit.dropna(subset=[arm])
    post = {}
    for i, cols in enumerate(LEVELS):
        stats = []
        for key, g in d.groupby(cols):
            key = key if isinstance(key, tuple) else (key,)
            m = g[arm].mean()
            res = (g[arm] - m).groupby(g.game_pk).sum()
            k = len(res)
            se2 = float((res ** 2).sum()) / len(g) ** 2 * (k / (k - 1) if k > 1 else 1)
            if k < 5:  # too few games to estimate its own error: use the contract variance
                se2 = 0.25 / max(k, 1)
            stats.append((key, float(m), se2, len(g)))
        if i == 0:
            cur = {k: (m, se2, n) for k, m, se2, n in stats}
        else:
            par = [post[k[:-1]] for k, *_ in stats]
            num = sum(n * ((m - p[0]) ** 2 - se2) for (k, m, se2, n), p in zip(stats, par))
            tau2 = max(0.0, num / sum(n for *_, n in stats))
            cur = {}
            for (k, m, se2, n), p in zip(stats, par):
                w = tau2 / (tau2 + se2) if tau2 + se2 > 0 else 0.0
                cur[k] = (w * m + (1 - w) * p[0], w * se2 + (1 - w) ** 2 * p[1], n)
        post.update(cur)
    n_leaf = d.groupby(LEVELS[-1]).size()
    return {k: (post[k][0], math.sqrt(post[k][1]), int(n)) for k, n in n_leaf.items()}


def fit():
    corr = correction()
    d = rows_for(pd.read_csv(HERE / "quotes.csv.gz"), corr)
    d = d[d.fav < 0.98]
    f = d[d.half == "fit"]
    tables = {a: pooled(f, a) for a in ARMS}
    leaves = {}
    for key in f.groupby(LEVELS[-1]).size().index:
        cand = {a: tables[a][key] for a in ARMS if key in tables[a]}
        lb = {a: m - 0.8416 * s for a, (m, s, _) in cand.items()}
        best = max(lb, key=lb.get)
        leaves["|".join(key)] = {"arm": best if lb[best] > 0 else "NO_BET", "lower80": round(lb[best], 4),
                                 "arms": {a: [round(m, 4), round(s, 4), n] for a, (m, s, n) in cand.items()}}
    routed = route(f, leaves)
    pg = routed.dropna(subset=["net"]).groupby("game_pk").net.mean()
    judge_games = int(d[(d.half == "judge") & (d.draw == "main")].game_pk.nunique())
    frozen = {"correction": corr, "fit_games": int(f.game_pk.nunique()), "judge_games": judge_games, "fit_rows": len(f),
              "leaves": len(leaves), "arms_kept": pd.Series([v["arm"] for v in leaves.values()]).value_counts().to_dict(),
              "fit_routed_rows": int(routed.net.notna().sum()), "fit_per_game_sd": round(float(pg.std()), 4) if len(pg) > 1 else None,
              "mde_tree_before_judge": round(float(2.49 * pg.std() / math.sqrt(judge_games)), 4) if len(pg) > 1 else None}
    safe_out(HERE / "fit_frozen.json").write_text(json.dumps(frozen, indent=1))
    safe_out(HERE / "leaf_map_mlb_challenger.json").write_text(json.dumps(
        {"note": "W173.3 CHALLENGER, not served. Key: price_bin|market_type|time|spread|move.", "fit_games": frozen["fit_games"],
         "leaves": leaves}, separators=(",", ":")))
    print(json.dumps(frozen, indent=1))


def route(d, leaves):
    d = d.copy()
    arm = [leaves.get("|".join(k), {}).get("arm", "NO_BET") for k in zip(*(d[c] for c in LEVELS[-1]))]
    d["arm"] = arm
    d["net"] = [np.nan if a == "NO_BET" else v[ARMS.index(a)] for a, v in zip(arm, d[list(ARMS)].to_numpy())]
    return d


def serving_net(d):
    doc = json.loads((ROOT / "src/prediction_market_bot/decision_trees/leaf_map.json").read_text())["leaves"]
    out, arms = [], []
    for r in d.itertuples():
        band = {24: "T1", 6: "T2", 2: "T3", 0: "T3"}[r.hrs]
        key = f"MLB|{r.mtype}|{band}|{rr._bin(r.fav)}|{r.move_bin}"
        arm = doc.get(key, {}).get("arm", "NO_BET")
        if arm == "RIDE":
            v = r.RIDE
        elif arm == "FADE":
            v = r.FADE
        elif arm == "MODEL_FADE":
            v = r.net_yes if r.edge_yes > 0 else r.net_no if r.edge_no > 0 else np.nan
        else:
            assert arm == "NO_BET", arm
            v = np.nan
        out.append(v)
        arms.append(arm)
    return np.array(out, dtype=float), arms


def judge():
    assert not (HERE / "results.json").exists(), "one look: results.json exists"
    frozen = json.loads((HERE / "fit_frozen.json").read_text())
    leaves = json.loads((HERE / "leaf_map_mlb_challenger.json").read_text())["leaves"]
    d = rows_for(pd.read_csv(HERE / "quotes.csv.gz"), frozen["correction"])
    R = {"frozen": {k: frozen[k] for k in ("fit_games", "judge_games", "mde_tree_before_judge")}}
    # (a) model fade at the last quote
    for tag, col in (("corrected", "p"), ("raw", "p_raw")):
        for half, draws in (("judge", ("main", "added")), ("judge_original_draw", ("main",)), ("fit", ("main",))):
            x = d[(d.hrs == 0) & (d.half == half.split("_")[0]) & d.draw.isin(draws)].copy()
            fy = x.y - x.ask - x.net_yes
            fn = (1 - x.y) - (1 - x.bid) - x.net_no
            ey, en = x[col] - x.ask - fy, 1 - x[col] - (1 - x.bid) - fn
            x["net"] = np.where((ey > 0) & (ey >= en), x.net_yes, np.where(en > 0, x.net_no, np.nan))
            t = x.dropna(subset=["net"])
            pg = t.groupby("game_pk").net.mean()
            R[f"fade_{tag}_{half}"] = {"per_game": boot(pg.to_numpy(), pg.index), "per_contract": boot(t.net, t.game_pk),
                                       "contracts_offered": len(x), "taken_yes": int((t.net == t.net_yes).sum()),
                                       "by_family": {f: boot(g.net, g.game_pk) for f, g in t.groupby("fam")}}
    # does the price know less than the engine?
    w = d[d.half == "judge"].pivot_table(index=["ticker", "game_pk", "draw", "fam"], columns="hrs", values="mid").reset_index()
    p = d.drop_duplicates("ticker").set_index("ticker")[["p", "p_raw"]]
    w = w.join(p, on="ticker")
    for a in (24, 6, 2):
        for tag, col in (("corrected", "p"), ("raw", "p_raw")):
            x = w.dropna(subset=[a, 0])
            om = x.draw == "main"
            og = (x[col] - x[a])[om].to_numpy(), (x[0] - x[a])[om].to_numpy()
            gap, move = (x[col] - x[a]).to_numpy(), (x[0] - x[a]).to_numpy()
            gi = pd.factorize(x.game_pk)[0]
            G = gi.max() + 1
            sums = np.zeros((G, 5))
            np.add.at(sums, gi, np.c_[np.ones_like(gap), gap, move, gap * gap, gap * move])

            def slope(s):
                n, sx, sy, sxx, sxy = s.T
                return (sxy - sx * sy / n) / (sxx - sx * sx / n)
            bs = slope(sums[RNG.integers(0, G, (4000, G))].sum(1))
            R[f"slope_{a}h_to_last_{tag}"] = {"slope": round(float(slope(sums.sum(0))), 4), "lo90": round(float(np.quantile(bs, .05)), 4),
                                              "hi90": round(float(np.quantile(bs, .95)), 4), "contracts": len(x), "games": int(G),
                                              "mean_abs_gap": round(float(np.abs(gap).mean()), 4),
                                              "slope_original_draw": round(float(np.polyfit(*og, 1)[0]), 4)}
    # encompassing
    x = d[d.hrs == 0]
    tr, te = x[x.half == "fit"], x[x.half == "judge"]
    enc = {}
    for tag, col in (("corrected", "p"), ("raw", "p_raw")):
        def X(z, k):
            return np.c_[np.ones(len(z)), logit(z.mid), logit(z[col]) - logit(z.mid)][:, :k]

        coefs, ll = {}, {}
        for k in (2, 3):
            A, y = X(tr, k), tr.y.to_numpy()
            b = minimize(lambda b: logloss(y, sig(A @ b)).sum(), np.r_[0.0, 1.0, 0.0][:k], method="BFGS").x
            coefs[k], ll[k] = b, logloss(te.y.to_numpy(), sig(X(te, k) @ b))
        by = {}
        for fam in ("total", "team", "spread", "winner"):
            m = (te.fam == fam).to_numpy()
            by[fam] = boot((ll[3] - ll[2])[m], te.game_pk.to_numpy()[m])
        # game-clustered bootstrap of c on the fit games
        ids = tr.game_pk.unique()
        parts = {g: z for g, z in tr.groupby("game_pk")}
        cs = []
        for _ in range(300):
            z = pd.concat([parts[g] for g in RNG.choice(ids, len(ids))])
            A, y = X(z, 3), z.y.to_numpy()
            cs.append(minimize(lambda b: logloss(y, sig(A @ b)).sum(), coefs[3], method="BFGS").x[2])
        enc[tag] = {"c": round(float(coefs[3][2]), 4), "c_lo90": round(float(np.quantile(cs, .05)), 4),
                    "c_hi90": round(float(np.quantile(cs, .95)), 4), "b_price": round(float(coefs[3][1]), 4),
                    "judge_logloss_with_minus_without": boot(ll[3] - ll[2], te.game_pk), "by_family": by,
                    "original_draw": boot((ll[3] - ll[2])[(te.draw == "main").to_numpy()], te.game_pk[te.draw == "main"])}
    R["encompassing"] = enc
    R["calibration_judge_last"] = {
        fam: {"contracts": len(z), "rate": round(float(z.y.mean()), 4), "mid": round(float(z.mid.mean()), 4),
              "engine_raw": round(float(z.p_raw.mean()), 4), "engine_corr": round(float(z.p.mean()), 4),
              "brier_mid": round(float(((z.mid - z.y) ** 2).mean()), 5),
              "brier_raw": round(float(((z.p_raw - z.y) ** 2).mean()), 5),
              "brier_corr": round(float(((z.p - z.y) ** 2).mean()), 5),
              "corr_engine_mid": round(float(np.corrcoef(z.p, z.mid)[0, 1]), 3)}
        for fam, z in te.groupby("fam")}
    # (b) the tree, one look
    full, d = d, d[d.draw == "main"]
    t = route(d[(d.half == "judge") & (d.fav < 0.98)], leaves)
    t["serv"], t["serv_arm"] = serving_net(t)
    R["tree_primary"] = boot(t.net, t.game_pk)
    R["tree_by_arm"] = {a: boot(g.net, g.game_pk) for a, g in t[t.arm != "NO_BET"].groupby("arm")}
    R["tree_by_time"] = {a: boot(g.net, g.game_pk) for a, g in t[t.arm != "NO_BET"].groupby("time")}
    R["serving_on_same_rows"] = {**boot(t.serv, t.game_pk), "arms": t.serv_arm.value_counts().to_dict()}
    R["paired_tree_minus_serving_per_opportunity"] = boot(t.net.fillna(0) - t.serv.fillna(0), t.game_pk)
    R["opportunities_judge"] = len(t)
    ls = []
    for key, g in t.dropna(subset=["net"]).groupby(LEVELS[-1]):
        res = (g.net - g.net.mean()).groupby(g.game_pk).sum()
        k = len(res)
        se = math.sqrt(float((res ** 2).sum()) / len(g) ** 2 * k / (k - 1)) if k > 1 else float("nan")
        pv = float(norm.sf(g.net.mean() / se)) if k >= 5 and se > 0 else 1.0
        ls.append({"leaf": "|".join(key), "arm": g.arm.iloc[0], "net": round(float(g.net.mean()), 4), "rows": len(g), "games": k, "p": pv})
    ls.sort(key=lambda z: z["p"])
    keep = benjamini_hochberg([z["p"] for z in ls], q=0.10)
    R["leaves_tested"], R["leaves_bh_pass"] = len(ls), [z for z, k in zip(ls, keep) if k]
    R["leaves_top5"] = ls[:5]
    # described only (L01-L04 live here): flat arms by price bin, fit and judge
    a = d[d.fav < 0.98]
    R["described_arm_by_price_bin"] = {h: {pb: {arm: boot(g[arm], g.game_pk) for arm in ("RIDE", "FADE")}
                                           for pb, g in a[(a.half == h) & (a.hrs == 0)].groupby("price_bin")}
                                       for h in ("fit", "judge")}
    R["described_totals_ride_late_by_spread"] = {
        h: {s: boot(g.RIDE, g.game_pk) for s, g in a[(a.half == h) & (a.hrs <= 2) & (a.fam == "total")].groupby("spread_bin")}
        for h in ("fit", "judge")}
    last = full[full.hrs == 0]
    R["last_quote_age_hours"] = {"median": round(float(last.age_h.median()), 2), "share_over_1h": round(float((last.age_h > 1).mean()), 4)}
    R["slope_evidence"] = "2h is the reading that counts; 6h and 24h are lineup-contaminated (SPEC Amendment 2)"
    R["judge_games_pooled"] = int(full[full.half == "judge"].game_pk.nunique())
    R["spread_median_by_time"] = {k: round(float(v), 4) for k, v in (d.ask - d.bid).groupby(d.time).median().items()}
    safe_out(HERE / "results.json").write_text(json.dumps(R, indent=1))
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(Path(sys.argv[2]))
    else:
        {"fit": fit, "judge": judge}[sys.argv[1]]()
