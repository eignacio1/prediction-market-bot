"""W179.5 add-in (Earl, 12-24): grade on distance to Kalshi's last pre-game price, in runs. usage: python ruler.py SIM_DIR
Kalshi's price is turned into expected margin and total with the engine's pooled score shape; it is NEVER a model input
and no model weight is fitted to it. Model weights: fitted on 2025 results. Grading: 2026 games (all later).
The leftover ranking is diagnostic: fitted on 2026 up to 07-15, re-measured after. Writes ruler.json, leftover_rank.csv."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
from _fence import safe_out  # noqa: E402
import analyze as an  # noqa: E402

SPLIT = "2026-07-15"
THETA = np.linspace(-0.8, 0.8, 3201)
BEFORE = "as_is"


def tilts(shape, values):
    """Every exponential tilt of one pooled shape -> (probabilities [theta, value], mean [theta])."""
    p = shape[None, :] * np.exp(THETA[:, None] * values[None, :] / 1.0)
    p = p / p.sum(1, keepdims=True)
    return p, p @ values


def kalshi_runs(tab, z):
    """Kalshi margin from the winner mid; Kalshi total from the three ladder mids (least squares on the tilt)."""
    mv, tv = np.arange(-30, 31).astype(float), np.arange(41).astype(float)
    mp, mm = tilts(z["new_margin"].sum(0).astype(float), mv)
    tp, tm = tilts(z["new_total"].sum(0).astype(float), tv)
    p_home = mp[:, 31:].sum(1)
    margin = np.where(tab.k_p_home.notna(), np.interp(tab.k_p_home.fillna(0.5), p_home, mm), np.nan)
    ladder = np.stack([tp[:, k:].sum(1) for k in (8, 9, 10)], axis=1)          # over 7.5, 8.5, 9.5
    obs = tab[["k_over75", "k_over85", "k_over95"]].to_numpy(float)
    total = np.full(len(tab), np.nan)
    for i, row in enumerate(obs):
        ok = ~np.isnan(row)
        if ok.any():
            total[i] = tm[((ladder[:, ok] - row[ok]) ** 2).sum(1).argmin()]
    return margin, total


def predictions(tab):
    """(margin, total) per model for every 2026 game; all weights from 2025 results only."""
    year = tab.game_date.str[:4]
    tr, te = tab[year == "2025"], tab[year == "2026"]
    out = {BEFORE: (te.old_exp_home - te.old_exp_away, te.old_exp_home + te.old_exp_away)}
    out["old_level_refit"] = (
        out[BEFORE][0] + (tr.home_runs - tr.away_runs).mean() - (tr.old_exp_home - tr.old_exp_away).mean(),
        out[BEFORE][1] + (tr.home_runs + tr.away_runs).mean() - (tr.old_exp_home + tr.old_exp_away).mean())
    out["new_engine_raw"] = (te.new_exp_home - te.new_exp_away, te.new_exp_home + te.new_exp_away)
    for name, v in [("new_fit", []), ("new+rating", ["rating"])] + [(f"new+rating+{f}", ["rating", f]) for f in an.FACTORS]:
        (m, _), (t, _) = an.fit_predict(tr, te, v)
        out[name] = (pd.Series(m, index=te.index), pd.Series(t, index=te.index))
    return te, out


def distance(te, preds):
    res = {}
    for name, (m, t) in preds.items():
        row = {}
        for label, pred, target in (("margin", m, te.kal_margin), ("total", t, te.kal_total)):
            for part, mask in (("all_2026", target.notna()), ("after_0715", target.notna() & (te.game_date > SPLIT))):
                e = (pred - target)[mask]
                b = (preds[BEFORE][0 if label == "margin" else 1] - target)[mask]
                row[f"{label}_{part}"] = {"games": int(mask.sum()), "rms": round(float(np.sqrt((e ** 2).mean())), 4),
                                          "mean_gap": round(float(e.mean()), 4),
                                          "d_sq_vs_as_is_ci": an.ci(e ** 2 - b ** 2, te.game_date[mask])}
        res[name] = row
    return res


def clustered_t(x, y, keys):
    """OLS slope of y on x (both demeaned) and its t with date-clustered errors."""
    x, y = x - x.mean(), y - y.mean()
    b = (x * y).sum() / (x ** 2).sum()
    s = pd.Series(x * (y - b * x)).groupby(np.asarray(keys)).sum()
    se = np.sqrt((s ** 2).sum() * len(s) / (len(s) - 1)) / (x ** 2).sum()
    return float(b), float(b / se)


def candidates(te, margin, total):
    """Each candidate explanation of (Kalshi - ours), one at a time. Size = runs per 1 standard deviation."""
    d = te
    m = {"size of our favourite": margin,
         "our team rating, again": (d.r_off_h + d.r_def_a) - (d.r_off_a + d.r_def_h),
         "starter rest (home minus away)": d.sp_rest_h - d.sp_rest_a,
         "team rest (home minus away)": d.rest_h - d.rest_a,
         "starter recent K change": d.d_k_h - d.d_k_a, "starter recent velo change": d.d_velo_h - d.d_velo_a,
         "relief arms out": d.arms_out_a - d.arms_out_h, "relief pitches last 3 days": d.pen_3d_a - d.pen_3d_h,
         "regulars missing": d.regulars_out_h - d.regulars_out_a,
         "time of season": pd.Series(np.arange(len(d)), index=d.index)}
    t = {"size of our total": total,
         "our team rating, again": d.r_off_h + d.r_def_a + d.r_off_a + d.r_def_h,
         "starter rest": d.sp_rest_h + d.sp_rest_a, "team rest": d.rest_h + d.rest_a,
         "starter recent K change": d.d_k_h + d.d_k_a, "starter recent velo change": d.d_velo_h + d.d_velo_a,
         "relief arms out": d.arms_out_h + d.arms_out_a, "relief pitches last 3 days": d.pen_3d_h + d.pen_3d_a,
         "regulars missing": d.regulars_out_h + d.regulars_out_a,
         "time of season": pd.Series(np.arange(len(d)), index=d.index)}
    return {"margin": m, "total": t}


def team_effect(d, left, target):
    """Same team again and again (margin: +home -away) or same park (total): ridge offsets from dates <= SPLIT,
    applied after. Returns the fitted column for every row and the offsets."""
    teams = sorted(set(d.home_team))
    X = np.zeros((len(d), len(teams)))
    for i, (h, a) in enumerate(zip(d.home_team, d.away_team)):
        X[i, teams.index(h)] = 1
        if target == "margin":
            X[i, teams.index(a)] = -1
    fit = (d.game_date <= SPLIT).to_numpy() & left.notna().to_numpy()
    y = left.to_numpy()[fit]
    coef = np.linalg.solve(X[fit].T @ X[fit] + 10 * np.eye(len(teams)), X[fit].T @ (y - y.mean()))
    return pd.Series(X @ coef, index=d.index), dict(zip(teams, coef))


def rank(te, margin, total):
    rows, offsets = [], {}
    cand = candidates(te, margin, total)
    for target, pred, kal in (("margin", margin, te.kal_margin), ("total", total, te.kal_total)):
        left = kal - pred
        col, off = team_effect(te, left, target)
        cand[target]["same team" if target == "margin" else "same park"] = col
        offsets[target] = {k: round(float(v), 3) for k, v in sorted(off.items(), key=lambda kv: kv[1])}
        for name, x in cand[target].items():
            x = x.astype(float).fillna(x.mean())
            row = {"target": target, "factor": name}
            for part, mask in (("fit", left.notna() & (te.game_date <= SPLIT)), ("later", left.notna() & (te.game_date > SPLIT))):
                sd = float(x[mask].std())
                b, t = clustered_t(x[mask], left[mask], te.game_date[mask])
                row[f"{part}_runs_per_sd"], row[f"{part}_t"], row[f"{part}_games"] = b * sd, t, int(mask.sum())
            rows.append(row)
    r = pd.DataFrame(rows)
    r["size"] = r.later_runs_per_sd.abs()
    return r.sort_values("size", ascending=False), offsets


def priced(tab, z, preds):
    """Winner and total Brier of a fitted version: the engine's own score shape per game, tilted to the fitted mean."""
    pk = {int(p): i for i, p in enumerate(z["game_pk"])}
    mv, tv = np.arange(-30, 31).astype(float), np.arange(41).astype(float)
    m, t = preds["new+rating+starter_k"]
    hm, ht = z["new_margin"].astype(float).copy(), z["new_total"].astype(float).copy()
    for idx in m.index:
        g = int(tab.game_pk[idx])
        for hist, values, want in ((hm, mv, m[idx]), (ht, tv, t[idx])):
            prob, mean = tilts(hist[pk[g]], values)
            hist[pk[g]] = prob[min(np.searchsorted(mean, want), len(mean) - 1)]
    sub = tab.loc[m.index].copy()
    sub["new_p_home_ml"] = [hm[pk[int(g)], 31:].sum() / hm[pk[int(g)]].sum() for g in sub.game_pk]
    q = an.quotes(sub, ht, hm, pk)
    return {f: r for f, r in an.brier_table(q).items() if f in ("winner", "total")}


def main(sim_dir: Path):
    tab = pd.read_csv(HERE / "season_table_mlb.csv.gz")
    tab = tab[tab.game_date < "2026-11-01"].reset_index(drop=True)
    z = np.load(sim_dir / "sim_hist.npz")
    tab["kal_margin"], tab["kal_total"] = kalshi_runs(tab, z)
    te, preds = predictions(tab)
    dist = distance(te, preds)
    ref, dec = preds["old_level_refit"], preds["new+rating+starter_k"]
    vs_level = {label: an.ci(((dec[k] - te[col]) ** 2 - (ref[k] - te[col]) ** 2)[te[col].notna()], te.game_date[te[col].notna()])
                for k, (label, col) in enumerate((("margin", "kal_margin"), ("total", "kal_total")))}
    ranks, offsets = rank(te, *preds["new+rating+starter_k"])     # what is left after the declared version
    ranks.to_csv(safe_out(HERE / "leftover_rank.csv"), index=False, float_format="%.4f")
    seen = te.kal_total.notna()
    res = {"check_kalshi_total_vs_real": [round(float(te.kal_total[seen].mean()), 3),
                                         round(float((te.home_runs + te.away_runs)[seen].mean()), 3)],
           "distance": dist, "offsets": offsets, "declared_vs_level_refit_sq_distance_ci": vs_level,
           "declared_brier_SECOND_USE": priced(tab, z, preds)}
    safe_out(HERE / "ruler.json").write_text(json.dumps(res, indent=1))
    for name, row in dist.items():
        print(f"{name:28s}", " ".join(f"{k} {v['rms']:.3f}({v['mean_gap']:+.2f}) n={v['games']}" for k, v in row.items()))
    print(res["check_kalshi_total_vs_real"], vs_level, res["declared_brier_SECOND_USE"])
    print(ranks.to_string(index=False, float_format="%.3f"))
    print({k: (dict(list(v.items())[:4]), dict(list(v.items())[-4:])) for k, v in offsets.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]))
