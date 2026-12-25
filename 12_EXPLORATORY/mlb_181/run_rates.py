"""W181.8 steps 4-6: choose the rate version on 2025, simulate 2026 with real lineups and as of the morning, judge once.

usage: PYTHONPATH=src python3 12_EXPLORATORY/mlb_181/run_rates.py fit
       PYTHONPATH=src python3 12_EXPLORATORY/mlb_181/run_rates.py final|morning SIM_OUT_DIR
       PYTHONPATH=src python3 12_EXPLORATORY/mlb_181/run_rates.py judge SIM_OUT_DIR W180_4_SIM_DIR"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "mlb_180"
for p in (HERE, OLD, HERE.parent):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402
import judge as j4  # noqa: E402  (180.4's level shift, loss and clip)
import run_players as rp  # noqa: E402
import score  # noqa: E402
from prediction_market_bot.mlb_engine import expected_lineup as el  # noqa: E402
from prediction_market_bot.mlb_engine import pa_model as pm  # noqa: E402
from prediction_market_bot.mlb_engine import pa_rates_v2 as v2  # noqa: E402
from prediction_market_bot.mlb_engine import player_trips as pt  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

T = Path(os.path.expanduser("~/mlb_store/tables"))
PARAMS = HERE / "rate_params.json"
LINES = ("h1", "h2", "tb2", "hr1", "k1")
N, SCN, WORKERS = 2000, 40, 6


def tables():
    return [pd.read_parquet(T / f"{n}.parquet") for n in ("pa", "games", "lineups")]  # ledger-read-ok: season tables


# ---------------------------------------------------------------- choose the version (2024, 2025 only)

def fit():
    pa, games, _ = tables()
    hist = v2.RateHistory(pa, games)
    d = pm.prep(pa[pa.game_date.dt.year <= 2025]).reset_index(drop=True)
    m = hist.matchups(d.batter, d.pitcher, d.fld, d.game_date)
    cls, year = d.cls.to_numpy(), d.game_date.dt.year.to_numpy()
    d["row"] = np.arange(len(d))
    st, layer = v2.times_through(d, games)
    srow = st.row.to_numpy()
    sub = lambda keep: {k: v[keep] for k, v in m.items()}  # noqa: E731
    base_of = lambda keep: np.bincount(cls[keep], minlength=pm.NC) / keep.sum()  # noqa: E731
    y25 = year == 2025
    lg24, base24 = pm.fit_league(d[year == 2024]), base_of(year == 2024)
    params = lambda lg, base, kb, kp, recent, tto: {"league": lg.tolist(), "base": base.tolist(), "k_bat": list(kb),  # noqa: E731
                                                    "k_pit": list(kp), "recent": recent, "tto": np.asarray(tto).tolist()}
    flat = np.ones((3, pm.NC))
    engine_k = (np.full(pm.NC, pm.K_B), np.full(pm.NC, pm.K_P))
    m25 = sub(y25)
    lg25_recent = v2.league_now(hist, m25, lg24, base24)[0]
    kb, kp, _ = v2.fit_constants(m25, cls[y25], lg25_recent)
    kb_old, kp_old, _ = v2.fit_constants(m25, cls[y25], v2.league_now(hist, m25, lg24, base24, False)[0])

    def tto_of(keep_rows, lg, base):
        keep = keep_rows[srow]
        exp = v2.starter_rates(hist, sub(srow[keep]), params(lg, base, kb, kp, True, flat))
        return v2.fit_tto(exp, cls[srow[keep]], layer[keep])

    tto24 = tto_of(year == 2024, lg24, base24)
    on25 = y25[srow]
    steps = {}
    for name, k, recent, tto in (("engine", engine_k, False, flat), ("recent_level", engine_k, True, flat),
                                 ("constants", (kb_old, kp_old), False, flat), ("level_and_constants", (kb, kp), True, flat),
                                 ("all_three", (kb, kp), True, tto24)):
        p = params(lg24, base24, k[0], k[1], recent, tto)
        every = v2.log_loss(v2.starter_rates(hist, m25, p), cls[y25])
        starter = v2.starter_rates(hist, sub(srow[on25]), p) * np.asarray(tto)[layer[on25]]
        starter /= starter.sum(1, keepdims=True)
        steps[name] = {"log_loss_all_pa": float(every.mean()),
                       "log_loss_starter_pa": float(v2.log_loss(starter, cls[srow[on25]]).mean())}
    both = year <= 2025
    lg, base = pm.fit_league(d[both]), base_of(both)
    frozen = params(lg, base, kb, kp, True, tto_of(both, lg, base))
    safe_out(PARAMS).write_text(json.dumps(frozen, indent=1) + "\n")
    res = {"pa_2025": int(y25.sum()), "starter_pa_2025": int(on25.sum()), "steps_2025": steps,
           "classes": list(pm.CLASSES), "k_bat": kb.tolist(), "k_pit": kp.tolist(), "tto_2024_2025": frozen["tto"]}
    safe_out(HERE / "rate_fit.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


# ---------------------------------------------------------------- simulate 2026

def season():
    """180.4's inputs for 2026 (game order, lineups, starters, removal, home factor) plus the version-2 history."""
    inp, _, cum, removal, factor = rp.load(2026)
    pa, games, lineups = tables()
    return inp, cum, removal, factor, pa, games, lineups


def sim_job(a):
    pk, P, bf, cum, removal, factor, ids, seed_n, scn = a
    d = v2.simulate_scenarios(pt.apply_home(P, factor), bf, cum, seed_n, 1000 + int(pk), removal, scn)
    return int(pk), d


def summarise(d):
    return {"p_h1": (d["hits"] >= 1).mean(0), "p_h2": (d["hits"] >= 2).mean(0), "p_tb2": (d["tb"] >= 2).mean(0),
            "p_hr1": (d["hrs"] >= 1).mean(0), "p_k1": (d["ks"] >= 1).mean(0), "exp_h": d["hits"].mean(0),
            "exp_tb": d["tb"].mean(0), "exp_pa": d["pa"].mean(0), "exp_pa_all": d["pa_all"].mean(0),
            "hist": pt.joint_hist(d["home_runs"], d["away_runs"]), "exp_home": d["home_runs"].mean(),
            "exp_away": d["away_runs"].mean()}


def final_job(a):
    pk, d = sim_job(a)
    return pk, summarise(d)


def final(out: Path):
    inp, cum, removal, factor, pa, games, _ = season()
    hist = v2.RateHistory(pa, games)
    params = json.loads(PARAMS.read_text())
    G = len(inp["game_pk"])
    ids = inp["batter_id"]
    fld = np.stack([inp["home_team"], inp["away_team"]], axis=1)          # [g, batting side] = the team in the field
    m = hist.matchups(ids.reshape(-1), np.repeat(inp["starter_id"], 9, axis=1).reshape(-1),
                      np.repeat(fld, 9, axis=1).reshape(-1), np.repeat(inp["game_date"], 18))
    R = v2.rate_layers(hist, m, params).reshape(G, 2, 9, 4, pm.NC).transpose(0, 1, 3, 2, 4)
    jobs = ((inp["game_pk"][i], R[i][None], inp["bf_mean"][i][None], cum, removal, factor, None, N, None) for i in range(G))
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(final_job, jobs, chunksize=4))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "final_2026.npz", game_pk=np.array([k for k, _ in res]), batter_id=ids,
                        game_date=np.asarray(inp["game_date"]).astype("datetime64[D]"),
                        **{k: np.stack([r[k] for _, r in res]) for k in res[0][1]})
    print("final", len(res), "games")


# ---------------------------------------------------------------- the morning price

def morning_job(a):
    """Price each real starter given that he starts, from the draws whose lineup has him; and the likely nine alone."""
    pk, P, bf, cum, removal, factor, ids, real = a
    d = sim_job((pk, P[:SCN], bf[:SCN], cum, removal, factor, None, N, np.repeat(np.arange(SCN), N // SCN)))[1]
    one = sim_job((pk, P[SCN:], bf[SCN:], cum, removal, factor, None, N, None))[1]
    keys = v2.HITTER_LINES
    out = {f"{w}_{k}": np.full((2, 9), np.nan) for w in ("p", "one") for k, *_ in keys}
    n_scn = np.zeros((2, 9))
    drawn = np.repeat(ids[:SCN], N // SCN, axis=0)
    for side in (0, 1):
        for slot in range(9):
            where = drawn[:, side] == real[side, slot]          # [draw, spot]
            n_scn[side, slot] = where.any(1).sum() / (N // SCN)
            fixed = np.flatnonzero(ids[SCN, side] == real[side, slot])
            for k, stat, at in keys:
                if where.any():
                    out[f"p_{k}"][side, slot] = (d[stat][:, side][where] >= at).mean()
                if fixed.size:
                    out[f"one_{k}"][side, slot] = (one[stat][:, side, fixed[0]] >= at).mean()
    return int(pk), {**out, "n_scn": n_scn, "hist": pt.joint_hist(d["home_runs"], d["away_runs"]),
                     "hist_one": pt.joint_hist(one["home_runs"], one["away_runs"])}


def morning(out: Path):
    inp, cum, removal, factor, pa, games, lineups = season()
    dn = pd.read_csv(HERE / "daynight_2024_2026.csv.gz")
    night = dict(zip(dn.game_pk.astype(int), dn.day_night == "night"))
    history = el.History(games, lineups, pa, dict(zip(dn.game_pk.astype(int), dn.day_night)))
    models = json.loads((HERE / "lineup_models.json").read_text())
    hist = v2.RateHistory(pa, games)
    params = json.loads(PARAMS.read_text())
    home, away, dates = inp["home_team"], inp["away_team"], inp["game_date"]
    made = [el.draw_scenarios(history, home[i], away[i], np.datetime64(dates[i], "D"), night.get(int(pk), True), models,
                              np.random.default_rng(1818 + int(pk)), SCN)[:2] for i, pk in enumerate(inp["game_pk"])]
    ids, opp = np.stack([a for a, _ in made]), np.stack([b for _, b in made])
    R, bf = v2.price_scenarios(hist, params, ids, opp, home, away, dates)
    jobs = ((inp["game_pk"][i], R[i], bf[i], cum, removal, factor, ids[i], inp["batter_id"][i]) for i in range(len(home)))
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(morning_job, jobs, chunksize=4))
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "morning_2026.npz", game_pk=np.array([k for k, _ in res]), batter_id=inp["batter_id"],
                        **{k: np.stack([r[k] for _, r in res]) for k in res[0][1]})
    print("morning", len(res), "games")


# ---------------------------------------------------------------- judge, once

def boot(values, keys):
    by = {}
    for k, v in zip(np.asarray(keys).astype(str), np.asarray(values, float)):
        by.setdefault(k, []).append(v)
    return [round(float(x), 5) for x in cluster_bootstrap(by, b=2000)]


def game_se(values, keys):
    """(mean, standard error clustered by game) for the Holm step; the bootstrap interval is reported beside it."""
    v = np.asarray(values, float)
    r = pd.Series(v - v.mean()).groupby(np.asarray(keys)).sum()
    g = len(r)
    return float(v.mean()), float(np.sqrt((r ** 2).sum() * g / (g - 1)) / len(v))


def judge(out: Path, old: Path):
    real = score.outcomes(pd.read_parquet(T / "pa.parquet"))
    load = lambda p: dict(np.load(p))  # noqa: E731
    new = score.hitter_frame(load(out / "final_2026.npz"), real)
    w4 = score.hitter_frame(load(old / "full_2026.npz"), real)
    old26 = score.hitter_frame(load(old / "old_2026.npz"), real)
    past = pd.concat([score.hitter_frame(load(old / f"old_{y}.npz"), real) for y in (2024, 2025)], ignore_index=True)
    for f in (w4, old26):
        if not (f[["game_pk", "batter"]].to_numpy() == new[["game_pk", "batter"]].to_numpy()).all():
            raise ValueError("rows differ between simulations")
    first = new.game_date.min()
    early = (new.game_date < first + np.timedelta64(14, "D")).to_numpy()
    res = {"rows": len(new), "third_look": True, "lines": {}}
    tests, shifts = [], {}
    for line in LINES:
        y = new["y_" + line].to_numpy()
        shift = j4.level_shift(past["p_" + line].to_numpy(), past["y_" + line].to_numpy())
        shifts[line] = float(shift)
        preds = {"v2": new["p_" + line].to_numpy(), "w180_4": w4["p_" + line].to_numpy(),
                 "level_shift": j4.inv(j4.logit(old26["p_" + line].to_numpy()) + shift),
                 "w180_4_shifted": None}
        own = j4.level_shift(pd.concat([score.hitter_frame(load(old / f"full_{y_}.npz"), real)
                                        for y_ in (2025,)])["p_" + line].to_numpy(),
                             score.hitter_frame(load(old / "full_2025.npz"), real)["y_" + line].to_numpy())
        preds["w180_4_shifted"] = j4.inv(j4.logit(preds["w180_4"]) + own)
        row = {"real": round(float(y.mean()), 4), "shift_logit_on_180_4_fit_2025": round(float(own), 4)}
        for name, p in preds.items():
            row[name] = {"p": round(float(p.mean()), 4), "bias": boot(p - y, new.game_pk),
                         "log_loss": round(float(j4.loss(p, y).mean()), 5),
                         "bias_first_14_days": round(float((p - y)[early].mean()), 4)}
        for name in ("w180_4", "level_shift"):
            diff = j4.loss(preds["v2"], y) - j4.loss(preds[name], y)
            mean, se = game_se(diff, new.game_pk)
            tests.append({"line": line, "against": name, "diff": mean, "se": se, "boot_95": boot(diff, new.game_pk),
                          "p": 2 * (1 - NormalDist().cdf(abs(mean) / se))})
        diff = j4.loss(preds["v2"], y) - j4.loss(preds["w180_4_shifted"], y)
        row["v2_minus_w180_4_shifted"] = boot(diff, new.game_pk)
        res["lines"][line] = row
    h = holm([t["p"] for t in tests])
    order = np.argsort([t["p"] for t in tests])
    for rank, i in enumerate(order):
        z = NormalDist().inv_cdf(1 - 0.05 / (len(tests) - rank) / 2)
        tests[i]["adjusted_interval"] = [tests[i]["diff"] - z * tests[i]["se"], tests[i]["diff"] + z * tests[i]["se"]]
    for t, a in zip(tests, h):
        t["holm"] = a
    res["tests"] = tests

    mf = out / "morning_2026.npz"
    if mf.exists():
        am = load(mf)
        fin = load(out / "final_2026.npz")
        G = len(am["game_pk"])
        rows = pd.DataFrame({"game_pk": np.repeat(am["game_pk"], 18), "batter": am["batter_id"].reshape(-1),
                             "n_scn": am["n_scn"].reshape(-1)})
        for line in LINES:
            rows["p_" + line], rows["one_" + line] = am["p_" + line].reshape(-1), am["one_" + line].reshape(-1)
        d = new.merge(rows, on=["game_pk", "batter"], suffixes=("", "_am"), how="left")
        res["morning"] = {"real_starters": len(d), "priced": int(d["p_h1_am"].notna().sum()),
                          "priced_by_likely_nine": int(d["one_h1"].notna().sum()), "hitters": {}, "games": {}}
        both = d["p_h1_am"].notna().to_numpy()
        nine = d["one_h1"].notna().to_numpy()
        for line in LINES:
            y = d["y_" + line].to_numpy()
            lf = j4.loss(d["p_" + line].to_numpy(), y)
            lm = j4.loss(d["p_" + line + "_am"].to_numpy(), y)
            lo = j4.loss(d["one_" + line].to_numpy(), y)
            res["morning"]["hitters"][line] = {
                "final_log_loss": round(float(lf[both].mean()), 5), "morning_log_loss": round(float(lm[both].mean()), 5),
                "morning_minus_final": boot((lm - lf)[both], d.game_pk[both]),
                "likely_nine_minus_scenarios": boot((lo - lm)[both & nine], d.game_pk[both & nine])}
        g = pd.read_parquet(T / "games.parquet").set_index("game_pk").loc[am["game_pk"]]
        hr, ar = g.home_runs.to_numpy(), g.away_runs.to_numpy()
        h_, a_ = np.indices(fin["hist"].shape[1:])
        if not (fin["game_pk"] == am["game_pk"]).all():
            raise ValueError("morning and final games differ")
        dates = np.asarray(g.game_date.astype(str))
        for name, mask, won in (("winner", h_ > a_, hr > ar), ("over_8_5", h_ + a_ > 8.5, hr + ar > 8.5)):
            price = lambda hist: hist[:, mask].sum(1) / hist.sum((1, 2))  # noqa: E731
            lf, lm, lo = (j4.loss(price(x), won.astype(float)) for x in (fin["hist"], am["hist"], am["hist_one"]))
            res["morning"]["games"][name] = {"games": G, "final_log_loss": round(float(lf.mean()), 5),
                                             "morning_log_loss": round(float(lm.mean()), 5),
                                             "morning_minus_final": boot(lm - lf, dates),
                                             "likely_nine_minus_scenarios": boot(lo - lm, dates)}
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "fit":
        fit()
    elif what == "judge":
        judge(Path(sys.argv[2]), Path(sys.argv[3]))
    else:
        {"final": final, "morning": morning}[what](Path(sys.argv[2]))
