"""Do real players' points, rebounds and assists follow the game the engine expects? In-sample slope, seasons already opened; a diagnosis of a missing link, not a judged result.

ratio = expected team points tonight / the team's own average so far, from what both teams had done before tonight.
slope 1 = a player rises in step with his team's expected points; slope 0 = what the engine assumes (his own average, whatever the game).

    python 12_EXPLORATORY/connection_182/players_follow_the_game.py /tmp/nba/raw/player_box"""
import glob
import sys

import numpy as np
import pandas as pd

p = pd.concat([pd.read_parquet(f).assign(season=int(f[-12:-8])) for f in sorted(glob.glob(sys.argv[1] + "/*.parquet"))], ignore_index=True)
p = p[p.season_type_id.astype(str) == "2"].copy()
mm = p.minutes.astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
p["minutes"] = mm[0] + mm[1] / 60
p = p.rename(columns={"rebounds_total": "rebounds", "person_id": "athlete_id"})
sch = pd.concat([pd.read_parquet(f) for f in glob.glob(sys.argv[1] + "/../schedule/*.parquet")], ignore_index=True)
DATE = next(c for c in ("game_date", "game_date_est", "gameDateEst", "game_date_time_est") if c in sch)
p["game_date"] = p.game_id.map(dict(zip(sch.game_id.astype(str).str.zfill(10), pd.to_datetime(sch[DATE], errors="coerce", utc=True))))
assert p.game_date.notna().mean() > .99, p.game_date.notna().mean()
S = ["points", "rebounds", "assists"]
p[S] = p[S].apply(pd.to_numeric, errors="coerce")
p = p[p.minutes > 0]
t = p.groupby(["season", "game_id", "game_date", "team_id"], as_index=False).points.sum()
o = t.merge(t[["game_id", "team_id", "points"]], on="game_id", suffixes=("", "_opp"))
o = o[o.team_id != o.team_id_opp].sort_values("game_date")
past = lambda c, k: o.groupby(["season", k])[c].transform(lambda x: x.shift().expanding(15).mean())
o["own"], o["allowed"] = past("points", "team_id"), past("points_opp", "team_id")
o = o.merge(o[["game_id", "team_id", "allowed"]].rename(columns={"team_id": "team_id_opp", "allowed": "opp_allows"}), on=["game_id", "team_id_opp"])
lg = o.sort_values("game_date").groupby("season").points.transform(lambda x: x.shift(30).expanding(200).mean())
o["ratio"] = 1 + (o.opp_allows - lg) / o.own
p = p.sort_values("game_date").merge(o[["game_id", "team_id", "ratio"]], on=["game_id", "team_id"])
rng = np.random.default_rng(182)
for s in S:
    avg = p.groupby(["season", "athlete_id"])[s].transform(lambda x: x.shift().expanding(15).mean())
    m = p.groupby(["season", "athlete_id"]).minutes.transform(lambda x: x.shift().expanding(15).mean())
    d = pd.DataFrame(dict(g=p.game_id, x=avg * (p.ratio - 1), y=p[s] - avg, a=avg))[(m >= 24)].dropna()
    d["one"] = 1.0
    g = d.assign(xy=d.x * d.y, xx=d.x * d.x).groupby("g")[["xy", "xx", "x", "y", "one"]].sum().to_numpy()
    sl = lambda q: (q[0] - q[2] * q[3] / q[4]) / (q[1] - q[2] ** 2 / q[4])
    b = [sl(g[rng.integers(0, len(g), len(g))].sum(0)) for _ in range(1000)]
    print(f"{s:9} slope {sl(g.sum(0)):.2f} [{np.quantile(b, .05):.2f}, {np.quantile(b, .95):.2f}]  {len(d):,} player games, {len(g):,} games")
