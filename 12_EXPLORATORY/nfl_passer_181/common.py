"""W181.2: shared loading. Imports 180.2's builder unchanged and points its cache at this folder (read by nobody else)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", HERE.parent / "nfl_rating_180", HERE.parent):
    if str(p) not in sys.path:
        sys.path.append(str(p))
import build as B  # noqa: E402

B.PREP = HERE / "_cache" / "prep.pkl"
JUDGE = (2024, 2025, 2026)


def load(d: Path):
    if not B.PREP.exists():
        B.prep(d)
    data = B.Data(d)
    c = B.chosen()
    return data, c["params"], c["coef"], c["p_questionable_missed"]


def done_games(data) -> pd.DataFrame:
    g = data.games
    return g[g.home_score.notna() & (g.gameday < B.SEAL)].sort_values("day")
