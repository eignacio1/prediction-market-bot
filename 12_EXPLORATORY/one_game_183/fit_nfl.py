"""W183.1 football: how much does each stat follow his team's expected points (closing line)? Fit 2018-22, read 2023-25, playoffs in (GG-2184).

    python 12_EXPLORATORY/one_game_183/fit_nfl.py <dir with games.parquet and w20*.parquet>"""
import glob
import sys

import numpy as np
import pandas as pd

from prediction_market_bot.quant.variance import clustered_mean

g = pd.read_parquet(sys.argv[1] + "/games.parquet").dropna(subset=["spread_line", "total_line", "home_score"])
a = [pd.DataFrame(dict(season=g.season, week=g.week, team=g[f"{s}_team"], exp=g.total_line / 2 + sg * g.spread_line / 2))
     for s, sg in (("home", 1), ("away", -1))]
t = pd.concat(a).sort_values(["season", "team", "week"])
t["usual"] = t.groupby(["season", "team"]).exp.transform(lambda x: x.shift().expanding().mean())
d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(sys.argv[1] + "/w20[12]*.parquet"))])
d = d.rename(columns={"recent_team": "team"} if "team" not in d else {}).sort_values(["season", "player_id", "week"])
d["any_td"] = (d.rushing_tds.fillna(0) + d.receiving_tds.fillna(0) > 0).astype(float)
MIN_OWN = {"rushing_yards": 20, "carries": 5, "passing_yards": 120, "passing_tds": .5, "any_td": .15, "rushing_tds": .15,
           "receptions": 2, "receiving_yards": 20}
grid = np.round(np.arange(0, 2.01, .05), 2)
# what our board makes him follow today (nudge_nfl.py: stat elasticity / team-points elasticity 1.13), against the LEAGUE level: its
# player shares are over the league team-game mean, so tonight's points are read as exp / league, not exp / his team's usual
OURS = {"rushing_yards": .53, "carries": .37, "passing_yards": .25, "passing_tds": 1.08, "any_td": 1.13, "rushing_tds": 1.13,
        "receptions": .09, "receiving_yards": .24}
L = float(t.exp[t.season <= 2022].mean())
for st, lo in MIN_OWN.items():
    x = d[["season", "week", "team", "player_id", st]].copy()
    x[st] = x[st].fillna(0)
    by = x.groupby(["season", "player_id"])[st]
    x["m"] = by.transform(lambda v: v.shift().expanding().mean())
    x["n"] = x.groupby(["season", "player_id"]).cumcount()
    x = x.merge(t, on=["season", "week", "team"])
    x = x[(x.n >= 4) & (x.m >= lo) & (x.season <= 2025)].dropna()
    r = (x.exp / x.usual).clip(.6, 1.6)
    f = x.season <= 2022
    level = lambda b: x[st][f].sum() / (x.m * r ** b)[f].sum()  # noqa: E731  (so b is not credited with a shift of the mean)
    best = min(grid, key=lambda b: (((x[st] - x.m * r ** b * level(b))[f]) ** 2).sum())
    j = ~f
    e0 = ((x[st] - x.m * level(0.0)) ** 2)[j]
    e1 = ((x[st] - x.m * r ** best * level(best)) ** 2)[j]
    ci = clustered_mean((e1 - e0).tolist(), (x.season[j] * 100 + x.week[j]).tolist(), level=.80)
    hind = min(grid, key=lambda b: (((x[st] - x.m * r ** b * (x[st][j].sum() / (x.m * r ** b)[j].sum()))[j]) ** 2).sum())
    print(f"{st:16} b {best:.2f} (hindsight on read {hind:.2f}) | n read {int(j.sum()):,} rmse {np.sqrt(e0.mean()):.3f} -> {np.sqrt(e1.mean()):.3f} | SE change {ci['mean']:+.4f} [{ci['lo']:+.4f}, {ci['hi']:+.4f}]")
    q = (x.exp / L).clip(.5, 1.8) ** OURS[st]
    eo = ((x[st] - x.m * q * (x[st][f].sum() / (x.m * q)[f].sum())) ** 2)[j]
    ci2 = clustered_mean((e1 - eo).tolist(), (x.season[j] * 100 + x.week[j]).tolist(), level=.80)
    print(f"{'':16} like our board rmse {np.sqrt(eo.mean()):.3f} | measured minus ours, SE {ci2['mean']:+.4f} [{ci2['lo']:+.4f}, {ci2['hi']:+.4f}]")
    if st in ("rushing_yards", "passing_yards", "passing_tds"):     # the rule as SHIPPED: today's price times k, no re-levelling
        from prediction_market_bot.nfl_engine import draws_adapter as DA
        bs, es = DA.TEAM_FOLLOW[{"rushing_yards": "RSHYDS", "passing_yards": "PASSYDS", "passing_tds": "PASSTDS"}[st]]
        k = r ** bs / (x.exp / DA.LEAGUE_POINTS).clip(.5, 1.8) ** es
        today = x.m * q * (x[st][f].sum() / (x.m * q)[f].sum())
        d3 = ((x[st] - today * k) ** 2 - (x[st] - today) ** 2)[j]
        ci3 = clustered_mean(d3.tolist(), (x.season[j] * 100 + x.week[j]).tolist(), level=.80)
        print(f"{'':16} SHIPPED rmse {np.sqrt(((x[st] - today * k) ** 2)[j].mean()):.3f} | SE change from today {ci3['mean']:+.4f} [{ci3['lo']:+.4f}, {ci3['hi']:+.4f}] | mean k read {float(k[j].mean()):.3f}")
