"""EXPLORATORY leads for Wave 181 (SW-12, 2026-12-25): where our newest NBA and NFL game prices differ from the market, and whether the difference is information. Prints only."""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def rms(x) -> float:
    return round(float(np.sqrt((x ** 2).mean())), 2)


def weight(d, ours, market, result):
    """Weight our disagreement earns on top of the market: result ~ market + b * (ours - market). -> (b, t, n)"""
    x = np.c_[np.ones(len(d)), d[market], d[ours] - d[market]]
    b = np.linalg.lstsq(x, d[result], rcond=None)[0]
    r = d[result] - x @ b
    v = np.linalg.inv(x.T @ x) * r.var()
    return round(float(b[2]), 3), round(float(b[2] / v[2, 2] ** 0.5), 2), len(d)


if __name__ == "__main__":
    t = pd.read_csv(ROOT / "nba_180" / "team_games.csv.gz")
    u = t[t.kalshi_margin.notna()].copy()
    u["month"] = u.date.str[:7]
    for m, d in u.groupby("month"):
        print("NBA", m, len(d), "ours", rms(d.new_players - d.margin), "kalshi", rms(d.kalshi_margin - d.margin), "gap", rms(d.new_players - d.kalshi_margin))
    for c in ("eng_margin", "shipped_179_1", "new_players"):
        print("NBA weight", c, weight(u, c, "kalshi_margin", "margin"))
    n = pd.read_csv(ROOT / "nfl_rating_180" / "judge_games.csv")
    print("NFL weight margin", weight(n, "margin", "close_margin", "y_margin"), "total", weight(n, "total", "close_total", "y_total"))
