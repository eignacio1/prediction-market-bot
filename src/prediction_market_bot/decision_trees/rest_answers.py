"""W185.2: a live row answered from ``rest_choices/nba.json``, beside 184.3's simple rule and never instead of it. Shadow only, no
order, Kelly 0; off unless ``PM_REST_TREE=on``.

The file asks one question, the spread. Our own price is not asked: it added nothing held out (``12_EXPLORATORY/rest_choices_185``).

When it doesn't apply: any cell but NBA points, rebounds, assists and threes at T2, overs, a one-sided or crossed book, a spread
under 2c, and any live order. No runner calls it yet."""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Optional

from prediction_market_bot.decision_trees.one_machine import REST, check_choices, choose

SWITCH = "PM_REST_TREE"
PATH = Path(__file__).resolve().parent / "rest_choices" / "nba.json"
STEP = 0.01


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


@lru_cache(maxsize=4)
def load(path: Path = PATH) -> dict:
    d = json.loads(Path(path).read_text(encoding="utf-8"))  # ledger-read-ok: a small committed file
    if check_choices(d):
        raise ValueError(f"{path}: {check_choices(d)}")
    return d


def rest_tree_answer(market: str, band: str, bid: Optional[float], ask: Optional[float], choices: Optional[Mapping] = None) -> Optional[dict]:
    """The file's pick for one market's YES book, with the price when the pick is to rest. None when off or not answerable."""
    if not enabled() or bid is None or ask is None or not 0 < bid < ask < 1:
        return None
    got = choose(load() if choices is None else choices, market, band, {"spread": round(ask - bid, 4)})
    if got is None:
        return None
    out = {"pick": got["pick"], "leaf": got["leaf"]}
    if got["pick"] == REST:
        r = got["arms"][REST]
        out.update(side=r["side"], price=round(1 - ask + STEP, 4), place_minutes_before_start=r["start"],
                   cancel_minutes_before_start=r["cancel"], worth_per_order=r["net"])
    return out


def with_rest_tree(decision: Mapping, market: str, band: str, bid, ask, choices: Optional[Mapping] = None) -> Mapping:
    """``decision`` itself when there is nothing to add (switch off included), else a copy carrying ``rest_tree``."""
    a = rest_tree_answer(market, band, bid, ask, choices)
    return decision if a is None else {**decision, "rest_tree": a}
