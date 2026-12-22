"""W169.3 — a versioned LEVEL correction for NBA engine prices: one log-odds offset per prop stat / game family.

The engine prices player-prop yes too low (168.4). This shifts a price's log odds by a constant fitted on EARLIER game dates and scored on LATER
ones (``12_EXPLORATORY/nba_level/``). It carries no information on any one game. Challenger only: ``DEFAULT_VERSION`` is "none" (price returned as
given) and nothing in the producer applies it. It moves a marginal, not the draws, so joint (same-game) prices are not corrected.
"""
from __future__ import annotations

import math
from typing import Dict

DEFAULT_VERSION = "none"
VERSION = "nba_level_w169_3"
FIT_THROUGH = "2026-11-30"                      # game dates used to fit; later dates are the score set
CLIP = 0.005
# Player props only. The four game families were fitted and scored too and are NOT adopted: on the later dates the offset did not improve any.
OFFSETS: Dict[str, Dict[str, float]] = {VERSION: {"points": 0.6474, "rebounds": 0.2664, "assists": 0.3788, "threes": 0.4175}}


def logit(p: float) -> float:
    p = min(max(p, CLIP), 1 - CLIP)
    return math.log(p / (1 - p))


def shift(p: float, c: float) -> float:
    return 1 / (1 + math.exp(-(logit(p) + c)))


def apply(p: float, key: str, version: str = DEFAULT_VERSION) -> float:
    """``key`` = points | rebounds | assists | threes | moneyline | spread | total | team_total. An unknown version raises; an unfitted key is unchanged."""
    if version == DEFAULT_VERSION:
        return p
    c = OFFSETS[version].get(key)
    return p if c is None else shift(p, c)
