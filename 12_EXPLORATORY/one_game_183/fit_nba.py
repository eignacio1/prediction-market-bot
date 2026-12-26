"""W183.1 NBA: should a player follow the new total's possessions and points per possession separately? Fit 2022-24, read 2024-26.

A today: follow_game v1 (shipped b, today's total). B: same form on the new total, b refit. C: possessions^bp x points-per-possession^be.
    PYTHONPATH=src python 12_EXPLORATORY/one_game_183/fit_nba.py <player_box dir> <team_box dir>"""
import glob
import sys

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import follow_game as FG
from prediction_market_bot.quant.variance import clustered_mean

S = ["points", "rebounds", "assists", "threes"]


def rd(d):
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + "/*.parquet"))], ignore_index=True)


def mins(s):
    mm = s.astype(str).str.extract(r"^(\d+)(?::(\d+))?").astype(float)
    return mm[0] + mm[1].fillna(0) / 60


p = rd(sys.argv[1])
p = p[p.season_type_id.astype(str).isin(["2", "4"])].rename(columns={"rebounds_total": "rebounds", "three_pointers_made": "threes", "team_tricode": "team"})
p["game_id"] = p.game_id.astype(str).str.zfill(10)
p["min"] = mins(p.minutes)
p[S] = p[S].apply(pd.to_numeric, errors="coerce")
p = p[p["min"] > 0]
tb = rd(sys.argv[2])
tb["game_id"] = tb.game_id.astype(str).str.zfill(10)
tb["pace"] = (tb.field_goals_attempted - tb.rebounds_offensive + tb.turnovers + .44 * tb.free_throws_attempted)
tm = tb.groupby("game_id").agg(ps=("pace", "mean"), mn=("minutes", lambda x: mins(x).max() / 5))
tb = tb[["game_id", "team_tricode", "points"]].rename(columns={"team_tricode": "team"}).join(tm, on="game_id")
tb["pace"] = tb.ps / tb.mn * 48  # both teams' possessions per 48
s = pd.read_csv("12_EXPLORATORY/nba_joined_run/season_table.csv.gz", dtype={"game_id": str})
r = pd.read_csv("12_EXPLORATORY/nba_total_182/pred.csv.gz", dtype={"game_id": str})[["game_id", "ship", "full_blend", "pa"]]
s = s.merge(r, on="game_id")
e = pd.concat([s.assign(team=s.home, old=(s.eng_total + s.eng_margin) / 2), s.assign(team=s.away, old=(s.eng_total - s.eng_margin) / 2)])
e["new"] = e.old + (e.full_blend - e.ship) / 2
e = e[["game_id", "season", "date", "team", "old", "new", "pa"]].merge(tb, on=["game_id", "team"]).sort_values("date")
gr = e.groupby(["season", "team"])
e["usual"] = gr.points.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
e["usual_pa"] = gr.pace.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
clip = lambda x: x.clip(*FG.CAP)  # noqa: E731
e["ra"] = clip(e.old / e.usual)
e["rb"] = clip(e.new / e.usual)
e["rp"] = clip(e.pa / e.usual_pa)
e["re"] = clip((e.new / e.pa) / (e.usual / e.usual_pa))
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
