"""Shared loading and board support for W180.3. Reads no result of a game on or after SEAL."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nfl_engine import board_v2 as B2
from prediction_market_bot.nfl_engine import board_v3 as B3

sys.path.append(str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

SEAL, FIRST, DRAWS, SEED = "2026-11-01", 2016, 200_000, 20261201


def games(path: str) -> pd.DataFrame:
    g = pd.read_csv(path, low_memory=False)
    g = g[(g.gameday.astype(str) < SEAL) & (g.season >= FIRST)]
    g = g[g.home_score.notna() & g.spread_line.notna() & g.total_line.notna()]
    return g.sort_values(["gameday", "game_id"]).reset_index(drop=True)


def support(h: np.ndarray, a: np.ndarray) -> tuple:
    """Draws collapsed to (margin, total, weight)."""
    pairs = np.stack([(h.astype(int) - a.astype(int)), (h.astype(int) + a.astype(int))], axis=1)
    uniq, cnt = np.unique(pairs, axis=0, return_counts=True)
    return uniq[:, 0].astype(float), uniq[:, 1].astype(float), cnt / cnt.sum()


def draw_weights(h: np.ndarray, a: np.ndarray, g: pd.DataFrame) -> np.ndarray:
    """One weight per draw: the average over games of each game's tilt to its own spread and total."""
    m, t = h.astype(float) - a, h.astype(float) + a
    um, ut, uw = support(h, a)
    total = np.zeros(len(h))
    for (line, tot), k in g.groupby(["spread_line", "total_line"]).size().items():
        _, ta, tb = B2._tilt(uw, um, ut, float(line), float(tot))
        x = ta * m + tb * t
        w = np.exp(x - x.max())
        total += k * w / w.sum()
    return total / total.sum()


def research_params() -> Path:
    """Where the fit scripts write. The fence keeps them out of src/, so the file is copied to nfl_engine/v4_params.json by hand."""
    return safe_out("nfl_sim_180/v4_params.json")


def read_params() -> dict:
    """The research copy when a fit has written one, else the committed file."""
    p = research_params()
    return json.loads((p if p.exists() else B3.V4_PATH).read_text())
