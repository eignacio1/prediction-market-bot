"""W172.5: the held-out net of the arm a filter split actually chose (DOCTRINE layer 5). Flag PM_SPLIT_NET, default OFF.

When a kept filter split overrides the market-state leaf's arm, ``leaf_map.json`` still holds only the net of the arm that was REPLACED.
This reads the split's own held-out record (filter_splits.json: test_mean net after fee, test_games) and nothing else. Logging only: it
never changes a tree, side, size or order. The record is a point estimate with no interval, often on few games; it is not a verdict.
"""
from __future__ import annotations

import os
from functools import lru_cache
from typing import List, Optional

from prediction_market_bot.decision_trees import leaf_map as lm

SWITCH = "PM_SPLIT_NET"


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("1", "on", "true", "yes")


@lru_cache(maxsize=1)
def _splits():
    return lm.default_splits()


def fields(sport: str, series: str, kept: List[str], splits=None) -> Optional[list]:
    """``kept``: the row's ``split_kept`` entries, 'filter=leaf->ARM'. None when nothing matches."""
    fs = splits if splits is not None else _splits()
    out = []
    for entry in kept or []:
        tag, _, arm = entry.partition("->")
        name, _, leaf = tag.partition("=")
        rec = fs.index.get((sport, series, name, leaf)) or fs.index_any.get((sport, name, leaf))
        if rec and rec.get("arm") == arm and rec.get("test_mean") is not None:
            out.append({"split": tag, "arm": arm, "test_mean": round(float(rec["test_mean"]), 5), "test_games": rec.get("test_games")})
    return out or None
