"""Pilot for 187.2 (window, 12-29): do missing football starters, other than the quarterback, explain what our own rating misses?
A starter: 60%+ of snaps on his side in at least 3 of his team's last 4 games he could have played. Out: no snap in this game. That is hindsight (who really sat), so
this is a CEILING, not a price. Own rating: a plain walk-forward team rating from margins only (no market).
Usage: python nfl_starters_out.py <dir with snapYYYY.parquet and games.csv>"""
import sys

import numpy as np
import pandas as pd

D = sys.argv[1]
g = pd.read_csv(f"{D}/games.csv", low_memory=False)
g = g[(g.season >= 2013) & (g.season <= 2026) & (g.game_type == "REG") & g.result.notna()].sort_values(["gameday", "game_id"])
r, hist = {}, []
for x in g.itertuples():                                                   # own rating
    h, a = r.get(x.home_team, 0.), r.get(x.away_team, 0.)
    if getattr(x, "week") == 1:
        h, a = h * .6, a * .6
    p = h - a + (0 if x.location == "Neutral" else 1.8)
    e = np.clip(x.result - p, -24, 24) * .09
    r[x.home_team], r[x.away_team] = h + e, a - e
    hist.append(p)
g["own"] = hist
s = pd.concat([pd.read_parquet(f"{D}/snap{y}.parquet") for y in range(2013, 2027)])
s = s[s.game_type == "REG"]
G = {"OL": ["T", "G", "C", "OL", "OT", "OG"], "SKILL": ["WR", "TE", "RB", "FB", "HB"], "FRONT": ["DE", "DT", "NT", "LB", "OLB", "ILB", "MLB", "EDGE", "DL"], "BACK": ["CB", "S", "SS", "FS", "DB"]}
pos = {p: k for k, v in G.items() for p in v}
s["grp"] = s.position.map(pos)
s["pct"] = s[["offense_pct", "defense_pct"]].max(axis=1)
out = {}
for (y, t), d in s[s.grp.notna()].groupby(["season", "team"]):
    m = d.pivot_table(index="pfr_player_id", columns="week", values="pct", aggfunc="max").fillna(0)
    grp = d.drop_duplicates("pfr_player_id").set_index("pfr_player_id").grp
    w = list(m.columns)
    for i in range(3, len(w)):
        past = m[w[max(0, i - 6):i]]
        n4 = past.apply(lambda q: (q[q > 0].tail(4) >= .6).sum() >= 3, axis=1)
        gone = n4 & (m[w[i]] == 0)
        new = gone & (m[w[i - 1]] > 0)
        for k in G:
            out[(y, w[i], t, k)] = int((gone & (grp == k)).sum())
        out[(y, w[i], t, "NEW")] = int(new.sum())
        out[(y, w[i], t, "KNOWN")] = int((n4 & (m[w[i - 1]] == 0)).sum())            # missed the LAST game: public before this one, back or not
K = list(G) + ["NEW", "KNOWN"]
for k in K:
    g[k] = [out.get((x.season, x.week, x.away_team, k), np.nan) - out.get((x.season, x.week, x.home_team, k), np.nan) for x in g.itertuples()]
g = g.dropna(subset=K + ["spread_line"])
g["ALL"] = g[list(G)].sum(axis=1)


def fit(y, X):
    X = np.column_stack([np.ones(len(X)), X])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    e = y - X @ b
    return b[1:], np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * e.var())[1:]


print(len(g), "games, mean starters out a side", round(sum(v for (a, b, c, k), v in out.items() if k in G) / len({k[:3] for k in out}), 2))
for name, y in (("our rating", g.result - g.own), ("closing line", g.result - g.spread_line)):
    b, e = fit(y.values, g[["ALL"]].values)
    print(f"{name}: points per extra starter out {b[0]:+.2f} (error {e[0]:.2f})")
    b, e = fit(y.values, g[list(G)].values)
    print("   ", "  ".join(f"{k} {x:+.2f} ({z:.2f})" for k, x, z in zip(G, b, e)))
b, e = fit((g.result - g.own).values, g[["ALL", "NEW"]].values)
print(f"our rating, first game missed on top: {b[1]:+.2f} ({e[1]:.2f})")
b, e = fit((g.result - g.own).values, g[["KNOWN"]].values)
print(f"our rating, starters who missed the LAST game (public before kickoff): {b[0]:+.2f} ({e[0]:.2f})")
b, e = fit((g.result - g.spread_line).values, g[["KNOWN"]].values)
print(f"closing line, same: {b[0]:+.2f} ({e[0]:.2f})")
tr, te = g[g.season <= 2020], g[g.season > 2020]
b, _ = fit((tr.result - tr.own).values, tr[["ALL"]].values)
k, _ = fit((tr.result - tr.own).values, tr[["KNOWN"]].values)
d = (te.result - te.own - k[0] * te.KNOWN) ** 2 - (te.result - te.own) ** 2
print(f"known version, squared miss change 2021-26: {d.mean():+.2f} (error {d.std() / len(d) ** .5:.2f})")
for nm, p in (("own", te.own), ("own + starters out", te.own + b[0] * te.ALL), ("own + missed last game", te.own + k[0] * te.KNOWN), ("close", te.spread_line)):
    print(f"2021-26 margin miss, {nm}: {np.sqrt(((te.result - p) ** 2).mean()):.3f}")
