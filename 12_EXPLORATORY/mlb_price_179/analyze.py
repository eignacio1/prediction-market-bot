"""W179.5 steps 3-5. usage: PYTHONPATH=src:. python analyze.py SIM_DIR  -> results.json, gap_table.csv
2026 Kalshi quotes: SECOND use of the W173.3 judge half. Description, not proof."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(ROOT))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.mlb_engine import pa_model as pm  # noqa: E402
from prediction_market_bot.mlb_engine import team_form_mlb as tf  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SPLIT = "2026-07-15"
FAM = {"winner": "winner", "total_8": "total", "total_9": "total", "total_10": "total", "team_home": "team",
       "team_away": "team", "spread_home": "spread", "spread_away": "spread"}


def logit(p):
    p = np.clip(p, 0.001, 0.999)
    return np.log(p / (1 - p))


def ci(values, keys):
    by = {}
    for k, v in zip(keys, values):
        by.setdefault(str(k), []).append(float(v))
    return [round(float(x), 5) for x in cluster_bootstrap(by, b=2000)]


def lean(tab):
    """Where the runs go: per season, real minus old engine, and what the measured table gives back."""
    out = {}
    for year, g in tab.groupby(tab.game_date.str[:4]):
        real = g.home_runs + g.away_runs
        row = {"games": len(g), "real": real.mean(), "old": (g.old_exp_home + g.old_exp_away).mean(),
               "new": (g.new_exp_home + g.new_exp_away).mean(), "real_f5": g.f5_runs.mean(), "old_f5": g.old_f5.mean(),
               "new_f5": g.new_f5.mean(), "real_extras": g.extras.mean(), "old_extras": g.old_extras.mean(),
               "new_extras": g.new_extras.mean(), "real_home_win": (g.home_runs > g.away_runs).mean(),
               "old_home_win": g.old_p_home_ml.mean(), "new_home_win": g.new_p_home_ml.mean()}
        row["real_6plus"], row["old_6plus"], row["new_6plus"] = (row[f"{t}"] - row[f"{t}_f5"] for t in ("real", "old", "new"))
        out[year] = {k: round(float(v), 4) for k, v in row.items()}
    return out


def pa_mix():
    """League outcome shares by season: does the training window's mix miss the season being priced?"""
    pa = pm.prep(pd.read_parquet(Path.home() / "mlb_store/tables/pa.parquet"))
    s = pa.groupby([pa.game_date.dt.year, "cls"]).size().unstack(fill_value=0)
    s = s.div(s.sum(1), axis=0)
    return {str(y): {pm.CLASSES[int(c)]: round(float(v), 4) for c, v in r.items()} for y, r in s.iterrows()}


def quotes(tab, hist_total, hist_margin, pk_index):
    """Last quote, judge dates. Old = frozen-shift corrected engine (the W173.3 number). New = raw new engine."""
    q = pd.read_csv(HERE.parent / "tree_refit_mlb/quotes.csv.gz")
    q = q[(q.hrs == 0) & (q.date > SPLIT)].copy()
    shift = {k: v["shift"] for k, v in json.loads((HERE.parent / "tree_refit_mlb/fit_frozen.json").read_text())["correction"].items()}
    q["fam"] = q.kind.map(FAM)
    q["p_old"] = 1 / (1 + np.exp(-(logit(q.p_raw) + q.fam.map(shift))))
    q["p_mid"] = (q.bid + q.ask) / 2
    t = tab.set_index("game_pk")

    def p_new(r):
        i = pk_index[r.game_pk]
        if r.kind == "winner":
            return t.at[r.game_pk, "new_p_home_ml"]
        if r.fam == "total":
            return hist_total[i, int(r.kind[6:]):].sum() / hist_total[i].sum()
        side = r.kind.split("_")[1]
        if r.fam == "team":
            return t.at[r.game_pk, f"new_{side}_ge4"]
        m = hist_margin[i]
        return (m[32:].sum() if side == "home" else m[:29].sum()) / m.sum()      # margin index = h - a + 30

    q["p_new"] = q.apply(p_new, axis=1)
    return q


def brier_table(q):
    out = {}
    for fam, g in q.groupby("fam"):
        row = {"rows": len(g), "games": int(g.game_pk.nunique())}
        for name in ("old", "new", "mid"):
            row[f"brier_{name}"] = round(float(((g[f"p_{name}"] - g.y) ** 2).mean()), 5)
        row["new_minus_old_ci"] = ci((g.p_new - g.y) ** 2 - (g.p_old - g.y) ** 2, g.date)
        row["new_minus_mid_ci"] = ci((g.p_new - g.y) ** 2 - (g.p_mid - g.y) ** 2, g.date)
        out[fam] = row
    return out


def gap_table(q, tab):
    """Our squared error minus Kalshi's (winner and totals), by bucket. Positive = Kalshi better."""
    t = tab.set_index("game_pk")
    d = q[q.fam.isin(["winner", "total"])].copy()
    j = d.game_pk
    buckets = {
        "month": d.date.str[5:7],
        "starter_k_change": pd.cut(np.maximum(j.map(t.d_k_h.abs()), j.map(t.d_k_a.abs())), [-1, .02, .04, 9], labels=["small", "mid", "big"]),
        "starter_velo_change": pd.cut(np.maximum(j.map(t.d_velo_h.abs()), j.map(t.d_velo_a.abs())), [-1, .5, 1.0, 99], labels=["<0.5mph", "0.5-1", ">1mph"]),
        "relief_arms_out": pd.cut(j.map(t.arms_out_h) + j.map(t.arms_out_a), [-1, 0, 1, 9], labels=["0", "1", "2+"]),
        "regulars_missing": pd.cut(j.map(t.regulars_out_h) + j.map(t.regulars_out_a), [-1, 1, 3, 30], labels=["0-1", "2-3", "4+"]),
        "kalshi_total_over85": pd.cut(j.map(t.k_over85), [0, .42, .52, 1], labels=["low", "mid", "high"]),
    }
    rows = []
    for factor, b in buckets.items():
        for name, idx in d.groupby(b.astype(str) if factor == "month" else b, observed=True).groups.items():
            g = d.loc[idx]
            row = {"factor": factor, "bucket": str(name), "rows": len(g), "games": int(g.game_pk.nunique())}
            for m in ("old", "new"):
                _, lo, hi = c = ci((g[f"p_{m}"] - g.y) ** 2 - (g.p_mid - g.y) ** 2, g.date)
                row[f"{m}_minus_kalshi"], row[f"{m}_lo"], row[f"{m}_hi"] = c
            rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- step 5
FACTORS = {"starter_k": ("d_k_h", "d_k_a"), "starter_velo": ("d_velo_h", "d_velo_a"),
           "arms_out": ("arms_out_h", "arms_out_a"), "regulars_out": ("regulars_out_h", "regulars_out_a")}


def design(g, variant):
    """(X_margin, X_total). Features are centred by the caller so no term can soak up the level."""
    m = [g.new_exp_home - g.new_exp_away]
    t = [g.new_exp_home + g.new_exp_away]
    if "rating" in variant:
        m.append((g.r_off_h + g.r_def_a) - (g.r_off_a + g.r_def_h))
        t.append(g.r_off_h + g.r_def_a + g.r_off_a + g.r_def_h)
    for f, (h, a) in FACTORS.items():
        if f in variant:
            sign = -1 if f == "arms_out" else 1
            # margin: the home side's own starter/bats/pen against the visitor's
            m.append(sign * (g[h] - g[a]).fillna(0))
            t.append((g[h] + g[a]).fillna(0))
    return np.column_stack(m).astype(float), np.column_stack(t).astype(float)


def fit_predict(train, test, variant):
    preds = []
    for k, (xtr, xte) in enumerate(zip(design(train, variant), design(test, variant))):
        y = train.home_runs - train.away_runs if k == 0 else train.home_runs + train.away_runs
        mu = xtr.mean(0)
        coef = np.linalg.lstsq(np.column_stack([np.ones(len(xtr)), xtr - mu]), y.to_numpy(float), rcond=None)[0]
        preds.append((np.column_stack([np.ones(len(xte)), xte - mu]) @ coef, coef))
    return preds


def joint(tab):
    year = tab.game_date.str[:4]
    out = {}
    variants = {"mean_only_old": None, "new_engine": [], "new+rating": ["rating"], "new+factor_each": None}
    for f in FACTORS:
        variants[f"new+rating+{f}"] = ["rating", f]
    del variants["new+factor_each"]
    for fit_y, judge_y in (("2025", "2026"), ("2026", "2025")):
        tr, te = tab[year == fit_y], tab[year == judge_y]
        ym, yt = te.home_runs - te.away_runs, te.home_runs + te.away_runs
        base = (ym - (te.old_exp_home - te.old_exp_away)) ** 2 + (yt - (te.old_exp_home + te.old_exp_away)) ** 2
        res = {"engine_as_is": {"sum_se": round(float(base.mean()), 4)}}
        for name, v in variants.items():
            if v is None:       # current engine, only its two means refitted
                pm_ = tr.home_runs.sub(tr.away_runs).mean() + (te.old_exp_home - te.old_exp_away) - (tr.old_exp_home - tr.old_exp_away).mean()
                pt_ = (tr.home_runs + tr.away_runs).mean() + (te.old_exp_home + te.old_exp_away) - (tr.old_exp_home + tr.old_exp_away).mean()
                coef = None
            else:
                (pm_, cm), (pt_, ct) = fit_predict(tr, te, v)
                coef = {"margin": [round(float(c), 3) for c in cm], "total": [round(float(c), 3) for c in ct]}
            se_m, se_t = (ym - pm_) ** 2, (yt - pt_) ** 2
            res[name] = {"margin_se": round(float(se_m.mean()), 4), "total_se": round(float(se_t.mean()), 4),
                         "sum_se": round(float((se_m + se_t).mean()), 4),
                         "vs_as_is": ci(se_m + se_t - base, te.game_date), "coef": coef}
            res[name]["_se"] = se_m + se_t
        ref = res["mean_only_old"]["_se"]
        for name in variants:
            res[name]["vs_mean_only"] = ci(res[name].pop("_se") - ref, te.game_date)
        out[f"fit{fit_y}_judge{judge_y}"] = res
    return out


def main(sim_dir: Path):
    tab = pd.read_csv(HERE / "season_table_mlb.csv.gz")
    z = np.load(sim_dir / "sim_hist.npz")
    pk_index = {int(p): i for i, p in enumerate(z["game_pk"])}
    q = quotes(tab, z["new_total"], z["new_margin"], pk_index)
    gaps = gap_table(q, tab)
    gaps.to_csv(safe_out(HERE / "gap_table.csv"), index=False, float_format="%.5f")
    res = {"lean": lean(tab), "pa_mix": pa_mix(), "quotes_judge_last_SECOND_USE": brier_table(q), "joint": joint(tab)}
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    print(gaps.to_string(index=False))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
