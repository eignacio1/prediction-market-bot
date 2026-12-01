#!/usr/bin/env python3
"""Fit and freeze the NFL player layer (EXP-NFLCOMBO-002, W134.4): one NegBin conditional-mean model per player stat, trained on
2019-2024 nflverse player-weeks, gated on the 2025 holdout, frozen to models/nfl_player_layer_v1.json + .sha256.

    PYTHONPATH=src python3 scripts/fit_nfl_player_layer.py --cache exp_output/NFL/passyds_cache --models models [--dry]

Gate (fixed BEFORE the first fit ran; see 12_EXPLORATORY/nfl_combos/PREREG_EXT_PLAYER_LEGS.md): per stat, on 2025 rows of the top-k
players per team-game, with the game marginalised over a Gaussian (margin sd 13.5, total sd 10) around the 2025 closing spread/total
via 5x5 Gauss-Hermite nodes, at five strikes per row: ECE (10 equal-count bins) <= 0.015 + 0.5/sqrt(n per bin) AND |mean predicted -
mean observed| <= 0.01 + 1.5*sqrt(0.2/n rows). A stat that fails is frozen with enabled=false and its legs stay unpriced.
The marginalisation by board draws (rather than a Gaussian) is NOT verified: no 2025 boards are stored.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import gammaln

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from prediction_market_bot.nfl_engine import player_layer as PL  # noqa: E402

TRAIN = (2019, 2024)
HOLD = 2025
M_SD, T_SD = 13.5, 10.0


def nb_nll(theta, X, y):
    mu = np.exp(np.clip(X @ theta[:4], -8, 8))
    r = 1.0 / np.exp(theta[4])
    return -np.sum(gammaln(y + r) - gammaln(r) - gammaln(y + 1) + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu)))


def design(df, st, eps):
    return np.column_stack([np.ones(len(df)), np.log(df["rate_" + st].to_numpy() + eps),
                            np.log((df["own"].to_numpy() + PL.PTS_C) / PL.PTS_SCALE), np.log((df["opp"].to_numpy() + PL.PTS_C) / PL.PTS_SCALE)])


def topk_rows(d, st, k):
    s = d[d["n_prior"] >= PL.MIN_PRIOR].copy()
    s["rk"] = s.groupby(["game_id", "team"])["rate_" + st].rank(ascending=False, method="first")
    return s[s["rk"] <= k]


def gate(sm: PL.StatModel, h: pd.DataFrame, st: str) -> dict:
    z, w = np.polynomial.hermite_e.hermegauss(5)
    w = w / w.sum()
    zz1, zz2 = np.meshgrid(z, z)
    ww = np.outer(w, w).ravel()
    Mz, Tz = zz1.ravel(), zz2.ravel()
    pred, obs, rowid = [], [], []
    for i, r in enumerate(h.itertuples(index=False)):
        sp, tl = r.spread_line, r.total_line
        if not np.isfinite(sp) or not np.isfinite(tl):
            continue
        M = sp + M_SD * Mz
        T = np.maximum(tl + T_SD * Tz, 10.0)
        home = np.maximum((T + M) / 2, 0.0)
        away = np.maximum((T - M) / 2, 0.0)
        own, opp = (home, away) if r.team == r.home_team else (away, home)
        mu = sm.mu(getattr(r, "rate_" + st), own, opp)
        mu0 = float((ww * mu).sum())
        ks = {1, 2} if st == "TD" else {max(1, int(round(f * mu0))) for f in (0.6, 0.8, 1.0, 1.2, 1.5)}
        yv = getattr(r, "y_" + st)
        for k in ks:
            pred.append(float((ww * PL.nb_sf(k, mu, sm.alpha)).sum()))
            obs.append(float(yv >= k))
            rowid.append(i)
    pred, obs = np.array(pred), np.array(obs)
    n_rows = len(set(rowid))
    order = np.argsort(pred)
    bins = np.array_split(order, 10)
    ece = float(sum(len(b) * abs(pred[b].mean() - obs[b].mean()) for b in bins) / len(pred))
    nbin = len(pred) / 10
    gap = float(pred.mean() - obs.mean())
    ece_thr = 0.015 + 0.5 / np.sqrt(nbin)
    gap_thr = 0.01 + 1.5 * np.sqrt(0.2 / max(n_rows, 1))
    return dict(n_rows=n_rows, n_points=int(len(pred)), ece=round(ece, 4), ece_thr=round(float(ece_thr), 4), mean_gap=round(gap, 4),
                gap_thr=round(float(gap_thr), 4), brier=round(float(np.mean((pred - obs) ** 2)), 4),
                brier_climatology=round(float(obs.mean() * (1 - obs.mean())), 4), passed=bool(ece <= ece_thr and abs(gap) <= gap_thr))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--models", default="models")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args(argv)
    cache = Path(a.cache)
    d = PL.load_week_stats(cache, range(2018, HOLD + 1))
    g = pd.read_parquet(cache / "games.parquet")
    g = g[g["game_type"] == "REG"]
    train_raw = d[(d["season"] <= TRAIN[1])]
    priors = PL.priors_from(train_raw)
    d = PL.add_rates(d, priors)
    d = d.merge(g[["game_id", "home_team", "away_team", "home_score", "away_score", "spread_line", "total_line"]], on="game_id", how="inner")
    d["own"] = np.where(d["team"] == d["home_team"], d["home_score"], d["away_score"]).astype(float)
    d["opp"] = np.where(d["team"] == d["home_team"], d["away_score"], d["home_score"]).astype(float)
    d = d[np.isfinite(d["own"]) & np.isfinite(d["opp"])]
    art = {"priors": priors, "stats": {}, "train": list(TRAIN), "holdout": HOLD, "halflife": PL.HALFLIFE, "shrink_k": PL.SHRINK_K,
           "min_prior": PL.MIN_PRIOR, "pts_c": PL.PTS_C, "pts_scale": PL.PTS_SCALE, "gate": {"gaussian_margin_sd": M_SD, "gaussian_total_sd": T_SD},
           "cache_rows": int(len(d))}
    for st, spec in PL.STATS.items():
        tr = topk_rows(d[(d["season"] >= TRAIN[0]) & (d["season"] <= TRAIN[1])], st, spec["topk"])
        eps = max(0.05 * float(tr["y_" + st].mean()), 1e-3)
        X, y = design(tr, st, eps), tr["y_" + st].to_numpy()
        th0 = np.array([np.log(max(y.mean(), 1e-3)) - 0.8 * X[:, 1].mean(), 0.8, 0.0, 0.0, np.log(0.3)])
        res = minimize(nb_nll, th0, args=(X, y), method="L-BFGS-B",
                       bounds=[(-10, 10), (0, 3), (-3, 5), (-3, 5), (-7, 2)])
        if not res.success and not np.isfinite(res.fun):
            raise SystemExit(f"{st}: fit failed: {res.message}")
        sm = PL.StatModel(tuple(float(v) for v in res.x[:4]), float(np.exp(res.x[4])), eps, True)
        hold = topk_rows(d[d["season"] == HOLD], st, spec["topk"])
        gt = gate(sm, hold, st)
        art["stats"][st] = dict(coef=list(sm.coef), alpha=sm.alpha, eps=eps, enabled=gt["passed"], n_train=int(len(tr)), topk=spec["topk"], gate=gt)
        print(f"{st:8s} n_train={len(tr):6d} coef={[round(c, 3) for c in sm.coef]} alpha={sm.alpha:.3f}  gate: {gt}", flush=True)
    if a.dry:
        return 0
    sha = PL.write_frozen(art, Path(a.models))
    print("frozen", PL.MODEL_ID, sha)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
