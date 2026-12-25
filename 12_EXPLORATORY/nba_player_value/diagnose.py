"""W178.3 diagnostics, written AFTER the declared run: none is judged. Run after fit.py.

Usage: PYTHONPATH=src python3 diagnose.py <NBA_EVENTS root>
"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

import fit as Fit
from fit import CACHE, HERE, JUDGED, SEEN, PV, W, safe_out


def main(root: Path):
    b = pickle.loads((CACHE / "build.pkl").read_bytes())
    _F, rates, _rdf, names = pickle.loads((CACHE / "factors.pkl").read_bytes())
    path = CACHE / "features.pkl"
    if not path.exists():
        raise SystemExit("run fit.py first")
    f, top = pickle.loads(path.read_bytes())
    T = pd.read_csv(Fit.EXP / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    seasons, dates = T.season.to_numpy(), T.date.to_numpy().astype(str)
    res_m = (T.margin - T.eng_margin).to_numpy(float)
    res_t = (T.total - T.eng_total).to_numpy(float)
    judged = np.isin(seasons, JUDGED)
    top = np.array([top.get(g, False) for g in T.game_id])
    out = {"total_residual_mean": {str(s): round(float(res_t[seasons == s].mean()), 3) for s in (*JUDGED, SEEN)}}

    # totals again with an intercept fitted alongside and NOT applied
    X = f[["xt", "zt"]].to_numpy(float)
    shift = np.zeros(len(T))
    for s in (*JUDGED, SEEN):
        m = np.isin(seasons, [t for t in JUDGED if t != s])
        beta = np.linalg.lstsq(np.column_stack([np.ones(m.sum()), X[m]]), res_t[m], rcond=None)[0]
        shift[seasons == s] = X[seasons == s] @ beta[1:] - (X[m].mean(axis=0) @ beta[1:])
    d = (res_t - shift) ** 2 - res_t ** 2
    out["total_centred_after_the_fact"] = {"pooled": Fit.score(d, dates, judged),
                                           **{str(s): Fit.score(d, dates, seasons == s) for s in (*JUDGED, SEEN)}}

    # how much of the missing value is still unpriced: residual on value missing, points per point
    x = f["x"].to_numpy(float)

    def slope(y, m):
        rng = np.random.default_rng(Fit.SEED)
        days, inv = np.unique(dates[m], return_inverse=True)
        sxy, sxx = np.bincount(inv, x[m] * y[m]), np.bincount(inv, x[m] * x[m])
        draw = rng.integers(0, len(days), (Fit.BOOT, len(days)))
        boot = sxy[draw].sum(1) / sxx[draw].sum(1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        return {"n": int(m.sum()), "slope": round(float(sxy.sum() / sxx.sum()), 3), "lo": round(float(lo), 3), "hi": round(float(hi), 3)}

    out["result_minus_engine_on_value"] = slope(res_m, judged)
    k = (seasons == SEEN) & T.kalshi_margin.notna().to_numpy()
    km = (T.kalshi_margin - T.eng_margin).to_numpy(float)
    out["kalshi_minus_engine_on_value_2026"] = slope(km, k)
    out["kalshi_minus_engine_on_value_2026_top40"] = slope(km, k & top)
    big = judged & (np.abs(x) >= 2.0)
    out["value_gap_2pts_or_more"] = {"n": int(big.sum()), "mean_value_gap": round(float(np.mean(np.abs(x[big]))), 3),
                                     "mean_residual_toward_it": round(float(np.mean(res_m[big] * np.sign(x[big]))), 3)}
    safe_out(HERE / "diagnose.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
