"""Pilot for 187.2 (window, 12-29), the honest version: a regular starter counts only when the public injury report lists him Out or Doubtful for THIS game.
Same plain own rating as nfl_starters_out.py. Quarterbacks left out (186.1 has them). Usage: python nfl_listed_out.py <dir>"""
import sys

import numpy as np
import pandas as pd

D = sys.argv[1]
T = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "ARZ": "ARI", "BLT": "BAL", "CLV": "CLE", "HST": "HOU"}
g = pd.read_csv(f"{D}/games.csv", low_memory=False)
g = g[(g.season >= 2013) & (g.game_type == "REG") & g.result.notna()].sort_values(["gameday", "game_id"]).copy()
fix = lambda c: c.map(lambda t: T.get(t, t))
g["home_team"], g["away_team"] = fix(g.home_team), fix(g.away_team)
r, own = {}, []
for x in g.itertuples():
    f = .6 if x.week == 1 else 1
    h, a = r.get(x.home_team, 0.) * f, r.get(x.away_team, 0.) * f
    p = h - a + (0 if x.location == "Neutral" else 1.8)
    e = np.clip(x.result - p, -24, 24) * .09
    r[x.home_team], r[x.away_team] = h + e, a - e
    own.append(p)
g["own"] = own
s = pd.concat([pd.read_parquet(f"{D}/snap{y}.parquet") for y in range(2013, 2027)])
s = s[(s.game_type == "REG") & ~s.position.isin(["QB", "K", "P", "LS"])].copy()
s["team"], s["pct"] = fix(s.team), s[["offense_pct", "defense_pct"]].max(axis=1)
pl = pd.read_parquet(f"{D}/players.parquet")
ids = pl.dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id").set_index("pfr_id").gsis_id
s["gid"] = s.pfr_player_id.map(ids)
i = pd.concat([pd.read_parquet(f"{D}/inj{y}.parquet") for y in range(2013, 2027)])
i = i[(i.game_type == "REG") & i.report_status.isin(["Out", "Doubtful"])]
i = set(zip(i.season, i.week, fix(i.team), i.gsis_id))
n = {}
for (y, t), d in s.groupby(["season", "team"]):
    m = d[d.gid.notna()].pivot_table(index="gid", columns="week", values="pct", aggfunc="max").fillna(0)
    w = list(m.columns)
    for k in range(3, len(w)):
        past = m[w[max(0, k - 6):k]]
        reg = past.apply(lambda q: (q[q > 0].tail(4) >= .6).sum() >= 3, axis=1)
        n[(y, w[k], t)] = sum((y, w[k], t, p) in i for p in reg[reg].index)
g["d"] = [n.get((x.season, x.week, x.away_team), np.nan) - n.get((x.season, x.week, x.home_team), np.nan) for x in g.itertuples()]
g = g.dropna(subset=["d", "spread_line"])


def fit(y, x):
    X = np.column_stack([np.ones(len(x)), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    return b[1], np.sqrt(np.linalg.inv(X.T @ X)[1, 1] * e.var())


print(len(g), "games; listed-out starters a side", round(np.mean(list(n.values())), 2), "; games where the sides differ", int((g.d != 0).sum()))
for nm, y in (("our rating", g.result - g.own), ("closing line", g.result - g.spread_line)):
    print(nm, "points per extra starter listed out: %+.2f (error %.2f)" % fit(y.values, g.d.values))
a, b = g[g.season <= 2019], g[g.season >= 2020]
k = fit((a.result - a.own).values, a.d.values)[0]
q = (b.result - b.own - k * b.d) ** 2 - (b.result - b.own) ** 2
c = b.assign(q=q).groupby(["season", "week"]).q.agg(["sum", "size"])
rng = np.random.default_rng(187)
bs = [(lambda z: z["sum"].sum() / z["size"].sum())(c.iloc[rng.integers(0, len(c), len(c))]) for _ in range(4000)]
rm = lambda e: np.sqrt((e ** 2).mean())
print(f"fitted 2013-19 at {k:+.2f}, scored 2020-26 on {len(b)} games: miss {rm(b.result - b.own):.3f} -> {rm(b.result - b.own - k * b.d):.3f}, close {rm(b.result - b.spread_line):.3f};",
      f"squared {q.mean():+.2f}, 90% [{np.quantile(bs, .05):+.2f}, {np.quantile(bs, .95):+.2f}]")
