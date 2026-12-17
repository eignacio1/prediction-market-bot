"""W160.3-A: 2026 regular-season backtest of the MLB engine, three configs on common random numbers. REPORT ONLY.

usage: PYTHONPATH=src python 12_EXPLORATORY/mlb_engine/w160_3/run_w160_3_backtest.py [store_root] [n_draws] [workers]
  base  = W126.3 engine (no park, no fatigue)           park = + ParkHistory factors          full = park + bullpen fatigue
Training window: PA before 2026-01-01 (league rates, fatigue shift). Held out: every 2026 game in the local Statcast store.
Outcomes come from the Statcast store only (no ledger row, no forward row, no Kalshi row is read), so no frozen test owns any
row used here. Calibration per family with n and power: bias = mean(p - y) over a game's rungs, game-clustered; MDE = the
smallest |bias| the game count can see at 80% power (one-sided 0.05) = 2.5 * sd / sqrt(G). Config differences are game-clustered
bootstrap CIs on mean log-loss. Brier / log-loss here are model diagnostics, never the verdict (DOCTRINE: the verdict is net per arm).
Writes RESULTS_W160_3.json beside this file; caches (not committed) under ./_cache."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.mlb_engine import bullpen as bp  # noqa: E402
from prediction_market_bot.mlb_engine import joint_board as jb  # noqa: E402
from prediction_market_bot.mlb_engine import pa_model as pm  # noqa: E402
from prediction_market_bot.mlb_engine.sim import simulate  # noqa: E402

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "mlb_store"
NDRAW = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
WORKERS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
T = ROOT / "tables"
SPLIT = "2026-01-01"
CONFIGS = ("base", "park", "full")
SP_K = (3, 4, 5, 6, 7)
F5_TOT = (3, 4, 5, 6)


def price_ext(d, starters):
    """Everything `joint_board.price_draws` prices, plus batter TB / HR / K, starter K and first-five totals, from one draw set."""
    out = jb.price_draws(d)
    for s, side in enumerate(("away", "home")):
        for slot in range(9):
            tag = f"{side}_slot{slot + 1}"
            out[f"{tag}_tb_ge_2"] = float(np.mean(d["tb"][:, s, slot] >= 2))
            out[f"{tag}_hr_ge_1"] = float(np.mean(d["hrs"][:, s, slot] >= 1))
            out[f"{tag}_k_ge_1"] = float(np.mean(d["ks"][:, s, slot] >= 1))
            out[f"{tag}_k_ge_2"] = float(np.mean(d["ks"][:, s, slot] >= 2))
    for pit_side, bat_s in (("home", 0), ("away", 1)):
        for k in SP_K:
            out[f"{pit_side}_sp_k_ge_{k}"] = float(np.mean(d["starter_ks"][:, bat_s] >= k))
    f5 = d["runs_f5"].sum(1)
    for k in F5_TOT:
        out[f"f5_total_ge_{k}"] = float(np.mean(f5 >= k))
    out["f5_home_lead"] = float(np.mean(d["runs_f5"][:, 1] > d["runs_f5"][:, 0]))
    return out


def _job(args):
    P, bf, pk, n, pen_u, P_tired = args
    d = simulate(P, bf, n, 1000 + int(pk), pen_u=pen_u, P_tired=P_tired)
    return price_ext(d, None)


def run_config(name, inp, pen_u, P_tired):
    cache = safe_out(HERE / "_cache" / f"w160_3_{name}_{NDRAW}.parquet")
    if cache.exists():
        return pd.read_parquet(cache)
    G = len(inp["game_pk"])
    jobs = [(inp["P"][i], inp["bf_mean"][i], inp["game_pk"][i], NDRAW, None if pen_u is None else pen_u[i],
             None if P_tired is None else P_tired[i]) for i in range(G)]
    t0 = time.time()
    with ProcessPoolExecutor(WORKERS) as ex:
        rows = list(ex.map(_job, jobs, chunksize=16))
    b = pd.DataFrame(rows)
    b.insert(0, "game_pk", inp["game_pk"])
    b.to_parquet(cache)
    print(f"{name}: {G} games in {time.time() - t0:.0f}s", flush=True)
    return b


# ------------------------------------------------------------------ outcomes (Statcast store only)
def outcomes(games, pa, pitches):
    """(game table with runs and F5, batter table hits/tb/hr/k per (game, batter), starter-K table)."""
    d = pm.prep(pa)
    d["tb"] = d["cls"].map({2: 1, 3: 2, 4: 3, 5: 4}).fillna(0)
    d["hit"] = d["cls"].isin([2, 3, 4, 5]).astype(int)
    d["hr"] = (d["cls"] == 5).astype(int)
    d["k"] = (d["cls"] == 0).astype(int)
    bat = d.groupby(["game_pk", "batter"])[["hit", "tb", "hr", "k"]].sum().reset_index()
    sp = d.groupby(["game_pk", "pitcher"])["k"].sum().rename("sp_k").reset_index()
    p5 = pitches[pitches["inning"] <= 5].sort_values(["game_pk", "at_bat_number", "pitch_number"]).groupby("game_pk").tail(1)
    f5 = p5[["game_pk", "post_home_score", "post_away_score"]].rename(columns={"post_home_score": "f5_home", "post_away_score": "f5_away"})
    return games.merge(f5, on="game_pk", how="left"), bat, sp


def long_rows(b, inp, g, bat, sp):
    """Long (game_pk, family, key, p, y) rows from a board frame; y from the outcome tables."""
    g = g.set_index("game_pk")
    b = b.set_index("game_pk")
    rows = []

    def add(fam, key, p, y, gk):
        rows.append(pd.DataFrame({"game_pk": gk, "family": fam, "key": key, "p": p, "y": y}))
    gk = b.index.to_numpy()
    hr_, ar_ = g.loc[gk, "home_runs"].to_numpy(), g.loc[gk, "away_runs"].to_numpy()
    add("moneyline", "home_ml", b["p_home_ml"].to_numpy(), (hr_ > ar_).astype(float), gk)
    for k in range(5, 13):
        add("total", f"ge_{k}", b[f"ge_total_{k}"].to_numpy(), ((hr_ + ar_) >= k).astype(float), gk)
    for k in (1, 2, 3):
        add("run_line", f"home_by_{k}", b[f"home_by_ge_{k}"].to_numpy(), ((hr_ - ar_) >= k).astype(float), gk)
        add("run_line", f"away_by_{k}", b[f"away_by_ge_{k}"].to_numpy(), ((ar_ - hr_) >= k).astype(float), gk)
    for k in range(2, 8):
        add("team_total", f"home_ge_{k}", b[f"home_runs_ge_{k}"].to_numpy(), (hr_ >= k).astype(float), gk)
        add("team_total", f"away_ge_{k}", b[f"away_runs_ge_{k}"].to_numpy(), (ar_ >= k).astype(float), gk)
    f5h, f5a = g.loc[gk, "f5_home"].to_numpy(), g.loc[gk, "f5_away"].to_numpy()
    ok = ~(np.isnan(f5h) | np.isnan(f5a))
    for k in F5_TOT:
        add("first5_total", f"ge_{k}", b[f"f5_total_ge_{k}"].to_numpy()[ok], ((f5h + f5a)[ok] >= k).astype(float), gk[ok])
    for side, sidx, pcol in (("home", 1, "home_starter"), ("away", 0, "away_starter")):
        for k in SP_K:
            pid = g.loc[gk, pcol].to_numpy()
            m = pd.DataFrame({"game_pk": gk, "pitcher": pid}).merge(sp, on=["game_pk", "pitcher"], how="left")
            add("starter_k", f"{side}_ge_{k}", b[f"{side}_sp_k_ge_{k}"].to_numpy(), (m["sp_k"].fillna(0).to_numpy() >= k).astype(float), gk)
    pos = {pk: i for i, pk in enumerate(inp["game_pk"])}
    ix = np.array([pos[x] for x in gk])
    for s, side in enumerate(("away", "home")):
        for slot in range(9):
            m = pd.DataFrame({"game_pk": gk, "batter": inp["batter_id"][ix, s, slot]}).merge(bat, on=["game_pk", "batter"], how="left").fillna(0)
            tag = f"{side}_slot{slot + 1}"
            for fam, col, k, stat in (("batter_hits", f"{tag}_hits_ge_1", 1, "hit"), ("batter_hits", f"{tag}_hits_ge_2", 2, "hit"),
                                       ("batter_tb", f"{tag}_tb_ge_2", 2, "tb"), ("batter_hr", f"{tag}_hr_ge_1", 1, "hr"),
                                       ("batter_k", f"{tag}_k_ge_1", 1, "k"), ("batter_k", f"{tag}_k_ge_2", 2, "k")):
                add(fam, col, b[col].to_numpy(), (m[stat].to_numpy() >= k).astype(float), gk)
    return pd.concat(rows, ignore_index=True)


def ll(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def family_stats(L):
    out = {}
    for fam, s in L.groupby("family"):
        G = s.game_pk.nunique()
        s = s.assign(r=s.p - s.y, ll=ll(s.p.to_numpy(), s.y.to_numpy()), br=(s.p - s.y) ** 2)
        gm = s.groupby("game_pk")[["r", "ll", "br"]].mean()
        sd = float(gm.r.std(ddof=1))
        q = pd.qcut(s.p, 5, duplicates="drop")
        rel = s.groupby(q, observed=True).agg(p=("p", "mean"), y=("y", "mean"), n=("p", "size")).round(4).reset_index(drop=True)
        out[fam] = {"games": int(G), "obs": int(len(s)), "mean_p": round(float(s.p.mean()), 4), "mean_y": round(float(s.y.mean()), 4),
                    "bias": round(float(gm.r.mean()), 4), "bias_se": round(sd / np.sqrt(G), 4), "mde_bias_80pct": round(2.5 * sd / np.sqrt(G), 4),
                    "brier": round(float(gm.br.mean()), 4), "logloss": round(float(gm.ll.mean()), 4), "reliability_quintiles": rel.to_dict("records")}
    return out


def diff_stats(La, Lb, reps=400, seed=7):
    """Mean log-loss (b - a) per family, game-clustered bootstrap 95% CI, and the MDE of the difference at 80% power."""
    out = {}
    rng = np.random.default_rng(seed)
    for fam, sa in La.groupby("family"):
        sb = Lb[Lb.family == fam]
        m = sa.merge(sb, on=["game_pk", "key"], suffixes=("_a", "_b"))
        m["d"] = ll(m.p_b.to_numpy(), m.y_a.to_numpy()) - ll(m.p_a.to_numpy(), m.y_a.to_numpy())
        gd = m.groupby("game_pk")["d"].mean().to_numpy()
        G = len(gd)
        bs = np.array([gd[rng.integers(0, G, G)].mean() for _ in range(reps)])
        sd = gd.std(ddof=1)
        out[fam] = {"games": int(G), "mean_dlogloss": round(float(gd.mean()), 5), "ci95": [round(float(np.quantile(bs, .025)), 5), round(float(np.quantile(bs, .975)), 5)],
                    "mde_80pct": round(float(2.5 * sd / np.sqrt(G)), 5), "sd_per_game": round(float(sd), 5), "negative_is_better": True}
    return out


def main():
    t0 = time.time()
    pa = pd.read_parquet(T / "pa.parquet")
    games = pd.read_parquet(T / "games.parquet")
    lineups = pd.read_parquet(T / "lineups.parquet")
    pit = pd.read_parquet(T / "pitches.parquet", columns=["game_pk", "game_date", "pitcher", "inning_topbot", "home_team", "away_team", "inning",
                                                          "at_bat_number", "pitch_number", "post_home_score", "post_away_score"])
    g26 = games[games.game_date >= SPLIT]
    print("2026 games in store:", len(g26), g26.game_date.min().date(), "->", g26.game_date.max().date(), flush=True)
    league = pm.fit_league(pm.prep(pa[pa.game_date < SPLIT]))
    hist = pm.PAHistory(pa, games)
    inp0 = pm.game_inputs(g26, lineups, hist, league)
    inp1 = pm.game_inputs(g26, lineups, hist, league, park=pm.ParkHistory(pa))
    G = len(inp0["game_pk"])
    print("priced games (full lineup + both starters):", G, "of", len(g26), flush=True)
    rel_days = bp.reliever_days(pit, games)
    relpa = bp.relief_pa_with_load(pa[pa.game_date < SPLIT], games, rel_days)
    fit = bp.fit_tired(relpa)
    ph, bh = bp.load_before(rel_days, inp1["home_team"], inp1["game_date"])
    pa_, ba_ = bp.load_before(rel_days, inp1["away_team"], inp1["game_date"])
    lh, la = bp.load_index(ph, bh), bp.load_index(pa_, ba_)
    u = np.stack([bp.unavailability(lh, fit["load_lo"], fit["load_hi"]), bp.unavailability(la, fit["load_lo"], fit["load_hi"])], 1)
    Pt = inp1["P"].copy()
    Pt[:, :, 1] = bp.tired_rates(inp1["P"][:, :, 1], fit["delta"])
    boards = {"base": run_config("base", inp0, None, None), "park": run_config("park", inp1, None, None),
              "full": run_config("full", inp1, u, Pt)}
    gt, bat, sp = outcomes(games, pa, pit)
    gt26 = gt[gt.game_date >= SPLIT]
    L = {k: long_rows(b, inp0, gt26, bat, sp) for k, b in boards.items()}
    res = {"exp": "W160.3-A backtest (report only)", "n_draws": NDRAW, "games_in_store_2026": int(len(g26)), "games_priced": int(G),
           "store_dates": [str(g26.game_date.min().date()), str(g26.game_date.max().date())],
           "train_window": "PA before 2026-01-01",
           "fatigue_fit": {"delta": [round(float(x), 5) for x in fit["delta"]], "classes": list(pm.CLASSES), "load_lo": round(fit["load_lo"], 1),
                           "load_hi": round(fit["load_hi"], 1), "n_rest_pa": fit["n_rest"], "n_tired_pa": fit["n_tired"], "K_FATIGUE": bp.K_FATIGUE,
                           "mean_u_2026": round(float(u.mean()), 4)},
           "park_factor_range_2026": {c: [round(float(inp1["park_factor"][:, i].min()), 3), round(float(inp1["park_factor"][:, i].max()), 3)]
                                      for i, c in enumerate(pm.CLASSES)},
           "calibration": {k: family_stats(v) for k, v in L.items()},
           "park_vs_base": diff_stats(L["base"], L["park"]), "full_vs_park": diff_stats(L["park"], L["full"]),
           "limits": ["as-played lineups and starters (small leak; no posted-lineup feed exists)", "RBI not scored: the PA table has no RBI outcome",
                      "first-five outcome = score after the last pitch of inning 5", "Kalshi prices are not read here (see COUNTS_KALSHI_MLB.json)",
                      f"MC error on a per-game p is about 0.011 at {NDRAW} draws; common random numbers across configs", "regular season only if store ends 09-30"],
           "seconds": round(time.time() - t0)}
    safe_out(HERE / "RESULTS_W160_3.json").write_text(json.dumps(res, indent=1))
    print("wrote RESULTS_W160_3.json in", res["seconds"], "s")


if __name__ == "__main__":
    main()
