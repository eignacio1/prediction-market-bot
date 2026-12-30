"""Pilot for 186.3: after a cold or hot week, where does a star's next game land? Usage: python nba_form.py <folder with nbabox2025..2027.parquet>"""
import sys

import numpy as np
import pandas as pd

d = pd.concat([pd.read_parquet(f"{sys.argv[1]}/nbabox{y}.parquet") for y in (2025, 2026, 2027)])
d = d[d.season_type == 2]
for c in ("minutes", "points"):
    d[c] = pd.to_numeric(d[c], errors="coerce")
d = d[d.minutes > 0].sort_values(["athlete_id", "game_date"]).drop_duplicates(["athlete_id", "game_id"])
g = d.groupby(["athlete_id", "season"]).points
d["n"] = g.cumcount()
d["s"] = g.transform(lambda x: x.shift().expanding().mean())
d["l5"] = g.transform(lambda x: x.shift().rolling(5).mean())
d["l10"] = g.transform(lambda x: x.shift().rolling(10).mean())
last = d.groupby(["athlete_id", "season"]).points.mean().reset_index().assign(season=lambda x: x.season + 1).rename(columns={"points": "last"})
x = d.merge(last, on=["athlete_id", "season"], how="left")
x = x[(x.n >= 15) & (x.season >= 2026)].dropna(subset=["s", "l5", "l10", "last"])
star = x[x.s >= 22]
for name, q in (("all 8+", x[x.s >= 8]), ("stars", star), ("stars, cold week", star[star.l5 <= star.s - 4]), ("stars, hot week", star[star.l5 >= star.s + 4])):
    b = np.linalg.lstsq(np.c_[q.s, q.l5, q.l10, q["last"], np.ones(len(q))], q.points, rcond=None)[0]
    print(name, len(q), "scored", round(q.points.mean(), 2), "season", round(q.s.mean(), 2), "last five", round(q.l5.mean(), 2), "weights", b[:4].round(2))
