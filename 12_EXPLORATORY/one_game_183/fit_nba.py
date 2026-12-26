"""W183.1 NBA: should a player follow the new total's possessions and points per possession separately? Fit 2022-24, read 2024-26.

A today: follow_game v1 (shipped b, today's total). B: same form on the new total, b refit. C: possessions^bp x points-per-possession^be.
    PYTHONPATH=src python 12_EXPLORATORY/one_game_183/fit_nba.py <player_box dir> <team_box dir>"""
import sys

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import follow_game as FG
from prediction_market_bot.quant.variance import clustered_mean
from tables import S, load

p, s, e = load(sys.argv[1], sys.argv[2])
p = p.drop(columns=["season"], errors="ignore").merge(e[["game_id", "team", "season", "date", "ra", "rb", "rp", "re"]], on=["game_id", "team"]).sort_values("date")
g = p.groupby(["season", "person_id"])
p["m"] = g["min"].transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
grid = np.round(np.arange(-.5, 2.51, .05), 2)


def dev(q, c, pred):
    return float((((q[c] - pred) ** 2) / q.avg).mean())


print("team rows", len(e), "| sd ratio today", round(e.ra.std(), 3), "new", round(e.rb.std(), 3), "poss", round(e.rp.std(), 3), "ppp", round(e.re.std(), 3))
for c in S:
    p["avg"] = g[c].transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    d = p[(p.m >= 20) & (p.avg > .3) & p.ra.notna() & p.rp.notna()]
    fit, rea = d[d.season <= 2024], d[d.season >= 2025]
    b = grid[np.argmin([dev(fit, c, fit.avg * fit.rb ** z) for z in grid])]
    bp, be = min(((x, y) for x in grid[::2] for y in grid[::2]), key=lambda k: dev(fit, c, fit.avg * fit.rp ** k[0] * fit.re ** k[1]))
    A = rea.avg * rea.ra ** FG.B[c]
    V = {"B": rea.avg * rea.rb ** b, "C": rea.avg * rea.rp ** bp * rea.re ** be}
    q = rea.rp.quantile([.2, .8]).to_numpy()
    print(f"{c:9} n {len(rea):,} SE today {((rea[c] - A) ** 2).mean():.4f} | b_new {b:.2f} | bp {bp:.2f} be {be:.2f}")
    for k, v in V.items():
        m = clustered_mean(((rea[c] - v) ** 2 - (rea[c] - A) ** 2).tolist(), rea.game_id.tolist(), level=.80)
        miss = lambda mask, z: 100 * (rea[c][mask].sum() / z[mask].sum() - 1)  # noqa: E731
        print(f"    {k} change {m['mean']:+.4f} [{m['lo']:+.4f}, {m['hi']:+.4f}] | fast fifth off {miss(rea.rp >= q[1], A):+.1f}% -> {miss(rea.rp >= q[1], v):+.1f}% | slow {miss(rea.rp <= q[0], A):+.1f}% -> {miss(rea.rp <= q[0], v):+.1f}%")
