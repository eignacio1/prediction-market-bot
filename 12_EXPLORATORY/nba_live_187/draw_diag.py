"""W187.1 step 2: the game draw's own mean per stat against the price and what happened, fit seasons only. Writes DRAW_DIAG.txt."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import joint as J  # noqa: E402
import threes_diag as TD  # noqa: E402

RAW = Path(os.environ.get("NBA_RAW") or sys.argv[1])
STATS = J.STATS


def params() -> J.JointParams:
    return J.params_for("base")                # what board_draws_produce runs


def price(d: pd.DataFrame, s: str) -> np.ndarray:
    base = np.maximum(d[f"rate_{s}"] * d.min_if, 0.05)
    return base * d[f"x1_{s}"] * np.clip(1 + d[f"form_{s}"] + d[f"opp2_{s}"], 0.85, 1.15)


def team_games(seasons) -> pd.DataFrame:
    b = pd.concat([pd.read_parquet(RAW / "player_box" / f"player_box_{y}.parquet", columns=["game_id", "person_id", "team_id", "points"]) for y in seasons])
    return b


def run(d: pd.DataFrame, p: J.JointParams, n: int = 1000, centre: bool = False) -> pd.DataFrame:
    """One simulate_team per team-game (SPEC's margin and total proxy, same seed for both arms)."""
    from dataclasses import replace
    p = replace(p, blow_center=centre)
    pts = d.groupby(["season", "date", "game_id", "team_id"], sort=True).team_pts.first().reset_index()
    pts["mean_to_date"] = pts.groupby(["season", "team_id"]).team_pts.transform(lambda x: x.shift().expanding().mean()).fillna(112.0)
    mean = {(r.game_id, r.team_id): r.mean_to_date for r in pts.itertuples()}
    out = []
    for i, ((gid, tid), g) in enumerate(d.groupby(["game_id", "team_id"], sort=True)):
        rng = np.random.default_rng([187, i])
        tm = mean[(gid, tid)]
        T = np.maximum(np.rint(rng.normal(tm, 12.0, n)), 60).astype(int)
        margin = np.abs(rng.normal(0.0, 13.5, n))
        mu = {s: list(g[f"price_{s}"]) for s in STATS}
        ros = J.JointRoster(tuple(g.person_id), list(g.min_if), mu, float(tm))
        dr = J.simulate_team(T, margin, ros, rng, p)
        out.append(pd.DataFrame({"index": g.index, **{f"draw_{s}": dr.stat[s].mean(axis=0) for s in STATS}, "draw_min": dr.minutes.mean(axis=0)}))
    return pd.concat(out).set_index("index")


if __name__ == "__main__":
    d = TD.rows().reset_index(drop=True)
    for s in STATS:
        d[f"price_{s}"] = price(d, s)
    b = team_games((2022, 2023, 2024, 2025))
    b["game_id"] = b.game_id.astype(str)
    d["game_id"] = d.game_id.astype(str)
    b["team_pts"] = b.groupby(["game_id", "team_id"]).points.transform("sum")
    d = d.merge(b[["game_id", "person_id", "team_id", "team_pts"]], on=["game_id", "person_id"], how="inner")
    d["star"] = (d.games >= 8) & (d.usg >= 24) & (d.u_min >= 24)
    p = params()
    out = [f"rows {len(d)}; mean - happened (price, draw as is, draw centred); minutes drawn - priced"]
    res = {c: run(d, p, centre=c) for c in (False, True)}
    for name, m in (("all", np.ones(len(d), bool)), ("stars", d.star.to_numpy()), ("rest", (~d.star).to_numpy())):
        for s in STATS:
            y = d[f"y_{s}"][m].mean()
            out.append(f"{name:6}{s:9} actual {y:7.3f}  price {d[f'price_{s}'][m].mean() - y:+.3f}  "
                       + "  ".join(f"{'centred' if c else 'as is'} {r[f'draw_{s}'].reindex(d.index)[m].mean() - y:+.3f}" for c, r in res.items()))
        out.append(f"{name:6}minutes   " + "  ".join(f"{'centred' if c else 'as is'} {(r.draw_min.reindex(d.index) - d.min_if)[m].mean():+.2f}" for c, r in res.items()))
    safe_out(HERE / "DRAW_DIAG.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
