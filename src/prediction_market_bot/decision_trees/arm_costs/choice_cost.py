"""W183.6: what an arm is worth after the cost of getting it, taken or rested. Pure functions; nothing live reads this.

An arm's ``net`` is bought at the ask after the taker fee (one_machine's rule) and nobody takes a cost off it again.
Resting is priced from it: add the taking cost back to reach the mid, take off the resting cost, times the chance to fill.
Unfilled counts as no bet. Costs come from the execution lessons (lessons/execution.jsonl), real-market rows only:
``demo_rest_fill`` is never read here.
When it doesn't apply: post-then-take, live bands, and any size beyond one contract at the best price.
"""
from __future__ import annotations

import math
from typing import Mapping, Optional

from prediction_market_bot.decision_trees.one_machine import lesson

PRICE_BINS = ((0.15, "p00-15"), (0.35, "p15-35"), (0.51, "p35-50"))
NAMES = ("take_cost", "rest_cost", "rest_fill")


def price_range(price: float) -> str:
    """Range of the price folded to its cheaper side."""
    p = min(float(price), 1.0 - float(price))
    return next(label for top, label in PRICE_BINS if p < top)


def costs_for(rows, sport: str, market: str, band: str, price: Optional[float] = None) -> Optional[dict]:
    """{name: (value, se)} at the narrowest scope there is; None when any of the three is missing."""
    out = {}
    for name in NAMES:
        r = lesson(rows, "execution", f"{name}:{price_range(price)}", sport, market, band) if price is not None else None
        r = r or lesson(rows, "execution", name, sport, market, band)
        if r is None:
            return None
        out[name] = (float(r["value"]), float(r["se"]))
    return out


def apply_costs(net: float, take_cost: float, rest_cost: float, rest_fill: float) -> dict:
    """take = net as it stands; rest_per_fill = net back to the mid, less resting cost; rest = per order posted."""
    if not 0.0 <= rest_fill <= 1.0:
        raise ValueError(f"rest_fill {rest_fill} is not a probability")
    per_fill = net + take_cost - rest_cost
    return {"take": net, "rest_per_fill": per_fill, "rest": rest_fill * per_fill}


def rest_se(net_se: float, rest_per_fill: float, costs: Mapping) -> float:
    """se of the per-order resting value, the four errors treated as independent (first order)."""
    fill, fill_se = costs["rest_fill"]
    per_se = math.sqrt(net_se ** 2 + costs["take_cost"][1] ** 2 + costs["rest_cost"][1] ** 2)
    return math.sqrt((fill * per_se) ** 2 + (rest_per_fill * fill_se) ** 2)


def choose_with_costs(arms: Mapping, costs: Mapping) -> dict:
    """{"pick", "how": "take" | "rest" | None, "value", "values"} over arms {name: {"net": x} | None}.

    The pick is the largest value above zero across arms and both ways of buying; a tie goes to taking."""
    values, best = {}, ("NO_BET", None, 0.0)
    for name, a in arms.items():
        if a is None:
            continue
        v = apply_costs(a["net"], costs["take_cost"][0], costs["rest_cost"][0], costs["rest_fill"][0])
        values[name] = v
        for how in ("take", "rest"):
            if v[how] > best[2]:
                best = (name, how, v[how])
    return {"pick": best[0], "how": best[1], "value": best[2], "values": values}


def reprice(choices: Mapping, rows, sport: str, price_of=lambda cell, leaf: None) -> list:
    """One row per leaf of a one_machine choices file: the file's pick and the pick after cost and fill.

    The file is not changed: the shared format has no take/rest field. A cell with no lesson keeps its pick."""
    out = []
    for cell, c in sorted((choices.get("cells") or {}).items()):
        market, band = cell.split("|", 1)
        for i, leaf in enumerate(c["leaves"]):
            costs = costs_for(rows, sport, market, band, price_of(cell, leaf))
            new = choose_with_costs(leaf["arms"], costs) if costs else {"pick": leaf["pick"], "how": None, "value": None}
            out.append({"cell": cell, "leaf": i, "was": leaf["pick"], "pick": new["pick"], "how": new["how"],
                        "value": new["value"]})
    return out
