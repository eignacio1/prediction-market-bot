"""W174.1: may a leaf place a bet tonight? False-discovery control across the leaf's family, a minimum number of games and one
bet a game (bet_selectivity/RESULT_W173_7.md). Pure: no I/O, no switch, wired to nothing. Bad input answers no bet."""
from __future__ import annotations

import math
from dataclasses import dataclass
from statistics import NormalDist
from typing import Collection, Sequence

from prediction_market_bot.quant.inference import benjamini_hochberg

Q, MIN_GAMES = 0.10, 20


@dataclass(frozen=True)
class Leaf:
    key: str
    games: int                  # independent games behind the figures
    mean: float                 # mean net per contract, dollars, of the leaf's best arm
    sd: float                   # game-to-game spread of that net (standard error = sd / sqrt(games))
    arms_tried: int = 1         # arms the best one was picked from; its p-value is multiplied by this
    price: float | None = None  # mean entry price; if given, sd is floored at sqrt(price * (1 - price))


def _problem(leaf: Leaf) -> str | None:
    if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (leaf.games, leaf.mean, leaf.sd, leaf.arms_tried)):
        return "a figure is missing or not finite"
    if leaf.games < 0 or leaf.arms_tried < 1 or leaf.sd < 0:
        return "a count or spread is out of range"
    if leaf.price is not None and not 0 < leaf.price < 1:
        return "price is outside (0, 1)"
    return None


def _se(leaf: Leaf) -> float:
    sd = leaf.sd if leaf.price is None else max(leaf.sd, math.sqrt(leaf.price * (1 - leaf.price)))
    return sd / math.sqrt(leaf.games)


def passing(family: Sequence[Leaf], q: float = Q, min_games: int = MIN_GAMES) -> set[str]:
    """Keys of the leaves that pass: enough games, a positive mean, and Benjamini-Hochberg at q over every leaf with enough games."""
    usable = [f for f in family if f.games >= min_games and _se(f) > 0]
    p = [min(1.0, (1 - NormalDist().cdf(f.mean / _se(f))) * f.arms_tried) for f in usable]
    return {f.key for f, keep in zip(usable, benjamini_hochberg(p, q=q) if usable else []) if keep and f.mean > 0}


def gate(leaf_key: str, family: Sequence[Leaf], game_id: str, open_bet_games: Collection[str], q: float = Q,
         min_games: int = MIN_GAMES) -> tuple[bool, str]:
    """(allow, reason). `family` is every leaf searched, the one asked about included; leaving one out loosens the bar."""
    for f in family:
        bad = _problem(f)
        if bad:
            return False, f"no bet: bad input in leaf {f.key}: {bad}"
    by_key = {f.key: f for f in family}
    if len(by_key) != len(family):
        return False, "no bet: bad input: the family repeats a leaf"
    leaf = by_key.get(leaf_key)
    if leaf is None:
        return False, "no bet: leaf is not in the family"
    if not game_id:
        return False, "no bet: no game id"
    if not 0 < q < 1:
        return False, "no bet: q is outside (0, 1)"
    if game_id in open_bet_games:
        return False, "no bet: this game already has an open bet"
    if leaf.games < max(min_games, 1):
        return False, f"no bet: {leaf.games} games, {min_games} needed"
    if leaf.mean <= 0:
        return False, "no bet: the mean is not above zero"
    if _se(leaf) <= 0:
        return False, "no bet: no spread to judge the mean against"
    if leaf_key not in passing(family, q, min_games):
        return False, f"no bet: does not pass false-discovery control at {q:.0%} across {len(family)} leaves"
    return True, f"allow: passes false-discovery control at {q:.0%} across {len(family)} leaves"
