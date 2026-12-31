"""W188.4 shared loader: 187.1's judge rows (price, team draws) for one season. Read-only on the 187.1 and W167.4 stores."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(HERE.parent), str(HERE.parent / "nba_form_186"), str(HERE.parent / "nba_live_187")]
import judge187 as J187  # noqa: E402
import walk  # noqa: E402

TREES = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees")
W187 = TREES / "20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw"
EVENTS = TREES / "20261222T004358Z-w167-4-game-routes/exp_output/NBA_EVENTS/raw"


def rows(season: int) -> pd.DataFrame:
    """Player-games of the season ending in ``season`` with their price; 2027 is this season."""
    if season == 2027:
        raw = HERE / "_raw" / "season2027"      # 2026 from the W167.4 store (187.1 linked a copy that is gone), 2027 is 187.1's
        return J187.load(walk.build(raw, (2027,)), raw, 2027)
    name = "walk_2022_2023.pkl" if season <= 2023 else "walk_2024_2025_2026.pkl"
    return J187.load(pd.read_pickle(W187 / name), EVENTS, season)


def team_key(d: pd.DataFrame) -> pd.Series:
    return d.game_id + ":" + d.team_id.astype(str)


def load_of(d: pd.DataFrame) -> pd.Series:
    """Sum of the team's priced points / the mean of its drawn team points (the stand-in of the judge)."""
    total = d.price_points.groupby(team_key(d)).transform("sum")
    return total / ((d.league_total + d.spread) / 2)
