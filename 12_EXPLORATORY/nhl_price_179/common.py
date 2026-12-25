"""W179.3 shared pieces: the yardstick games, their losses, and resampling by date."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
WHO = EXP / "nhl_who_plays"
for p in (EXP, WHO):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402,F401
from yardstick import price  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

SEASONS = [2022, 2023, 2024, 2025]
SEED, BOOT = 20261224, 4000


def yardstick():
    return pd.read_csv(WHO / "yardstick.csv.gz")


def losses(y, lh=None, la=None, k=None, p_ot=None, tie=None):
    """Per game: (winner log loss, total log loss, P home, expected margin) at the given rates (default: the yardstick's)."""
    n = len(y)
    lh = y.lam_h.to_numpy() if lh is None else lh
    la = y.lam_a.to_numpy() if la is None else la
    k = y.k.to_numpy() if k is None else np.broadcast_to(k, n)
    p_ot = y.p_ot.to_numpy() if p_ot is None else np.broadcast_to(p_ot, n)
    tie = y.tie_odds.to_numpy() if tie is None else np.broadcast_to(tie, n)
    out = np.empty((n, 4))
    for i, r in enumerate(y.itertuples()):
        ph, tot, mar = price(float(lh[i]), float(la[i]), float(k[i]), float(p_ot[i]), float(tie[i]))
        out[i] = (-np.log(ph if r.final_h > r.final_a else 1 - ph), -np.log(tot[r.final_h + r.final_a]), ph, mar)
    return out[:, 0], out[:, 1], out[:, 2], out[:, 3]


def ci(dates, d):
    """Mean of d with whole dates resampled: (mean, lo, hi)."""
    by = {}
    for date, v in zip(dates, d):
        by.setdefault(date, []).append(float(v))
    return cluster_bootstrap(by, b=BOOT, seed=SEED)


def fmt(c, digits=5):
    return f"{c[0]:+.{digits}f} [{c[1]:+.{digits}f}, {c[2]:+.{digits}f}]"


def market(y):
    """2025-26 yardstick games with Kalshi's and the sportsbook's home probability."""
    p = pd.read_csv(EXP / "archive_nhl_xg" / "priced_games_2025_26.csv.gz")
    p["p_kalshi"] = np.where(p.fav_is_home.astype(bool), p["mid"], 1 - p["mid"])
    p["p_book"] = p["close_home_win_prob"]
    k = y[y.season == 2025].merge(p[["date_et", "home", "away", "p_kalshi", "p_book", "home_score", "away_score", "close_spread_home",
                                     "close_home_cover_prob", "close_total", "close_over_prob"]],
                                  left_on=["date", "home", "away"], right_on=["date_et", "home", "away"], how="inner")
    assert (k.date < "2026-11-01").all()
    assert (k.final_h == k.home_score).all() and (k.final_a == k.away_score).all(), "a joined game has a different score"
    return k.dropna(subset=["p_kalshi", "p_book"]).reset_index(drop=True)


def kalshi_margin(k):
    """Amendment 1: our score model's expected margin after moving lh+d/2, la-d/2 until P(home) = Kalshi's mid."""
    out = np.empty(len(k))
    for i, r in enumerate(k.itertuples()):
        lo, hi = -8.0, 8.0
        for _ in range(40):
            d = (lo + hi) / 2
            ph, _, mar = price(max(r.lam_h + d / 2, .05), max(r.lam_a - d / 2, .05), r.k, r.p_ot, r.tie_odds)
            lo, hi = (d, hi) if ph < r.p_kalshi else (lo, d)
        out[i] = mar
    return out


def clustered_ols(X, y, groups):
    """OLS with an intercept and date-clustered (CR1) errors: (coef, t) for the columns of X (intercept dropped)."""
    X = np.column_stack([np.ones(len(y)), X])
    inv = np.linalg.pinv(X.T @ X)
    b = inv @ (X.T @ y)
    u = y - X @ b
    g = pd.factorize(groups)[0]
    s = np.zeros((g.max() + 1, X.shape[1]))
    np.add.at(s, g, X * u[:, None])
    G, n, p = len(s), len(y), X.shape[1]
    v = inv @ (s.T @ s) @ inv * G / (G - 1) * (n - 1) / (n - p)
    se = np.sqrt(np.diag(v))
    return b[1:], b[1:] / se[1:]


def ruler(k, mar, shift):
    """Distance to Kalshi in goals on the games of ``k``: rms and mean gap before and after ``shift``, and t of the gap on the shift."""
    gap = k.km.to_numpy() - mar
    b, t = clustered_ols(shift[:, None], gap, k.date)
    return dict(games=len(k), rms_before=float(np.sqrt(np.mean(gap ** 2))), rms_after=float(np.sqrt(np.mean((gap - shift) ** 2))),
                slope=float(b[0]), t=float(t[0]))
