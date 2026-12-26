"""How far does a player's line move with what OUR engine expects his team to score? Fitted on 2022-24, read on 2024-26 (seasons other work has opened).

player mean tonight = his own average * (engine's team points / team's average so far) ** b, one b per stat. b = 0 is the shared game before the fix.

    python 12_EXPLORATORY/connection_182/fit_follow.py /tmp/nba/raw/player_box"""
import glob
import sys

import numpy as np
import pandas as pd

p = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(sys.argv[1] + "/*.parquet"))], ignore_index=True)
p = p[p.season_type_id.astype(str) == "2"].rename(columns={"rebounds_total": "rebounds", "three_pointers_made": "threes", "team_tricode": "team"})
mm = p.minutes.astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
p["min"] = mm[0] + mm[1] / 60
S = ["points", "rebounds", "assists", "threes"]
p[S] = p[S].apply(pd.to_numeric, errors="coerce")
p = p[p["min"] > 0]
s = pd.read_csv("12_EXPLORATORY/nba_joined_run/season_table.csv.gz", dtype={"game_id": str})
e = pd.concat([s.assign(team=s.home, exp=(s.eng_total + s.eng_margin) / 2), s.assign(team=s.away, exp=(s.eng_total - s.eng_margin) / 2)])[["game_id", "season", "date", "team", "exp"]]
t = p.groupby(["game_id", "team"], as_index=False).points.sum().rename(columns={"points": "tp"})
e = e.merge(t, on=["game_id", "team"]).sort_values("date")
e["own"] = e.groupby(["season", "team"]).tp.transform(lambda x: x.shift().expanding(10).mean())
e["ratio"] = e.exp / e.own
print("team rows", len(e), "of", 2 * len(s), "| ratio sd", round(e.ratio.std(), 3), "mean", round(e.ratio.mean(), 3))
p = p.drop(columns=["season"]).merge(e[["game_id", "team", "season", "date", "ratio"]], on=["game_id", "team"]).sort_values("date")
g = p.groupby(["season", "person_id"])
p["m"] = g["min"].transform(lambda x: x.shift().expanding(10).mean())
rng = np.random.default_rng(182)
grid = np.arange(-.5, 2.01, .05)
for c in S:
    p["avg"] = g[c].transform(lambda x: x.shift().expanding(10).mean())
    d = p[(p.m >= 20) & (p.avg > .3) & p.ratio.notna()]
    fit, new = d[d.season <= 2024], d[d.season >= 2025]
    dev = lambda q, b: ((q[c] - q.avg * q.ratio ** b) ** 2 / q.avg)  # noqa: E731
    b = grid[np.argmin([dev(fit, z).mean() for z in grid])]
    x = pd.DataFrame(dict(g=new.game_id, a=(new[c] - new.avg * new.ratio ** b) ** 2 - (new[c] - new.avg) ** 2)).groupby("g").a.agg(["sum", "size"]).to_numpy()
    i = rng.integers(0, len(x), (2000, len(x)))
    v = x[i, 0].sum(1) / x[i, 1].sum(1)
    base = ((new[c] - new.avg) ** 2).mean()
    hi, lo = new[new.ratio >= new.ratio.quantile(.8)], new[new.ratio <= new.ratio.quantile(.2)]
    miss = lambda q, z: 100 * (q[c].sum() / (q.avg * q.ratio ** z).sum() - 1)  # noqa: E731
    print(f"{c:9} b {b:.2f} | squared error {base:.3f} change {x[:, 0].sum() / x[:, 1].sum():+.3f} [{np.quantile(v, .05):+.3f}, {np.quantile(v, .95):+.3f}] {len(new):,} player games | "
          f"fast fifth off by {miss(hi, 0):+.1f}% -> {miss(hi, b):+.1f}%, slow fifth {miss(lo, 0):+.1f}% -> {miss(lo, b):+.1f}% | best b on 2024-26 {grid[np.argmin([dev(new, z).mean() for z in grid])]:.2f}")
