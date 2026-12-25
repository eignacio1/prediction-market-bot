"""W181.3: star and new-player tables. Tier = rank of points per game in the season before (from the event store).

    python3 tables.py OUT.md NAME=players_output.pkl [...]
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _fence import safe_out  # noqa: E402

STORE = os.environ["NHL_EVENTS_DIR"]


def prior_ppg() -> pd.DataFrame:
    rows = []
    for y in range(2021, 2026):
        b = pd.read_parquet(f"{STORE}/box_players_{y}.parquet", columns=["player_id", "group", "goals", "assists"])
        b = b[b["group"] != "goalies"]
        g = b.assign(pts=b.goals + b.assists).groupby("player_id").pts.agg(["mean", "size"]).reset_index()
        g = g[g["size"] >= 20].sort_values("mean", ascending=False).reset_index(drop=True)
        rows.append(pd.DataFrame(dict(pid=g.player_id.astype(int), season=y + 1, rank=np.arange(1, len(g) + 1))))
    return pd.concat(rows)


def tier(d: pd.DataFrame) -> pd.Series:
    return pd.cut(d["rank"].fillna(9999), [0, 30, 100, 300, 600, 9998, 10000], labels=["top30", "31-100", "101-300", "301-600", "601+", "no 20 games"])


def md(t: pd.DataFrame) -> str:
    t = t.reset_index()
    cols = [str(c) for c in t.columns]
    body = ["| " + " | ".join(str(round(v, 3)) if isinstance(v, float) else str(v) for v in r) + " |" for r in t.itertuples(index=False)]
    return "\n".join(["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + body)


def table(d: pd.DataFrame, key: pd.Series) -> pd.DataFrame:
    d = d.assign(k=key, pts=d.goals + d.assists)
    for name, p, y in (("g", "p_g1", d.goals >= 1), ("p1", "p_p1", d.pts >= 1), ("p2", "p_p2", d.pts >= 2)):
        q = np.clip(d[p], 2e-4, 1 - 2e-4)
        d["ll_" + name] = -np.where(y, np.log(q), np.log1p(-q))
        d["hit_" + name] = y.astype(float)
    g = d.groupby("k", observed=True)
    return pd.DataFrame(dict(n=g.size(), pts_model=g.apply(lambda x: (x.e_g + x.e_a).mean()), pts_real=g.pts.mean(),
                             p1_model=g.p_p1.mean(), p1_real=g.hit_p1.mean(), p2_model=g.p_p2.mean(), p2_real=g.hit_p2.mean(),
                             g_model=g.p_g1.mean(), g_real=g.hit_g.mean(), ll_points=1000 * g.ll_p1.mean(), ll_2plus=1000 * g.ll_p2.mean()))


if __name__ == "__main__":
    ranks = prior_ppg()
    out = []
    for spec in sys.argv[2:]:
        name, path = spec.split("=", 1)
        d = pd.read_pickle(path).merge(ranks, on=["pid", "season"], how="left")
        out.append(f"## {name}: by last season's points-per-game rank\n\n" + md(table(d, tier(d))))
        key = pd.Series(np.where(d.new, "new:" + d.band.astype(str), np.where(d.games2 < 40, "older, under 40", "40+ games")), index=d.index)
        out.append(f"## {name}: by games held in two seasons (young = 25 or under with under 40)\n\n" + md(table(d, key)))
    safe_out(Path(sys.argv[1]).resolve()).write_text("\n\n".join(out) + "\n")
    print("\n\n".join(out))
