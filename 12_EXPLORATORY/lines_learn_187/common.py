"""W187.4: what noise.py and replay.py both read: the past line rows with their slate day, leaf and arms."""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LINES = ROOT / "12_EXPLORATORY" / "line_choices_183"
sys.path[:0] = [str(ROOT / "src"), str(LINES), str(HERE.parent)]

import learn as L  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs import fresh as F  # noqa: E402

SEALED = ("nba_spread", "nfl_spread", "nhl_puck_line")


def rows() -> pd.DataFrame:
    d = pd.read_csv(LINES / "rows.csv.gz", dtype={"game": str})
    d["sport_game"] = d.sport + ":" + d.game
    d["leaf"] = [L.leaf_of(g, lg) for g, lg in zip(d.gap, d.ladder_gap)]
    d["date"] = pd.to_datetime([t.split("-")[1][:7] for t in d.ticker], format="%y%b%d").strftime("%Y-%m-%d")
    return d


def label(leaf: str) -> str:
    return F.label(L.LEAVES[leaf])
