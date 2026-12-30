"""Pilot for 186.1: the closing line on games with a new starting quarterback. Usage: python nfl_qb.py <nflverse games parquet or csv>"""
import sys

import pandas as pd

g = pd.read_parquet(sys.argv[1]) if sys.argv[1].endswith("parquet") else pd.read_csv(sys.argv[1], low_memory=False)
g = g[(g.game_type == "REG") & g.home_score.notna() & (g.season >= 2016)]
a = pd.concat([g.assign(team=g.home_team, m=g.home_score - g.away_score, c=g.spread_line), g.assign(team=g.away_team, m=g.away_score - g.home_score, c=-g.spread_line)])[["season", "week", "team", "m", "c"]]
old = {"OAK": "LV", "SD": "LAC", "STL": "LA"}
a = a.assign(team=a.team.map(lambda s: old.get(s, s)))
x = pd.read_csv(sys.argv[2] if len(sys.argv) > 2 else "data/reference/nfl_qb_change_dates.csv")
x = x.assign(team=x.team.map(lambda s: old.get(s, s)))
y = x[x.verdict == "CONFIRMED"].merge(a, on=["season", "week", "team"])
r = y.m - y.c
print(len(y), "miss", round((r**2).mean() ** .5, 2), "lean", round(r.mean(), 2), "error", round(r.std() / len(r) ** .5, 2))
