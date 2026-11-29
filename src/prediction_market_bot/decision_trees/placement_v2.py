"""W133.2: placement challenger v2 - a per-book limit offset, lifetime and cross rule for demo arm orders. DEFAULT OFF, NOT IMPORTED.

Nothing imports this module this wave (arm_orders.py is W133.1's). It is a pure function plus a frozen rule table; turning it on is a
later, separate change, allowed only after (1) H-EXEC-4's first look (2026-12-01) is recorded in
12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md and (2) the operator-approved switch ARM_PLACEMENT_V2=on. Pre-registration:
12_EXPLORATORY/exec_placement/PREREG.md (EXP-EXECPLACE-001).

WHAT THE DATA SAID (box read 20261129T0212Z_fill_cause_read, 3,848 post-epoch orders, 51 books, public trades checked for a
deterministic 40-per-book sample of the top 12 books' unfilled orders):
  * Every resting order sat AT its own-side touch (offset 0) or one tick inside it (the 50/50 FADE arm). None was behind it, so
    "placed too far from the touch" explains none of the misses.
  * 385 of 400 sampled unfilled NBA orders and 79 of 80 NHL ones saw NO public trade at or through their limit in the 60 s life or the
    120 s after it. The market printed nothing at our price: the misses are no flow at that price.
  * Raising the limit 1, 2 or 3 ticks inside the touch would have met a print for 1 of 160+ sampled orders at any k: no placement
    offset buys fills, because the flow is not there at those prices either.
  * Fills are immediate (median 0.4-0.5 s) or never; the fill hazard in the 20-40 s and 40-60 s thirds is ~0 (one fill of ~210 across
    the top books after 20 s). A longer life adds nothing; a shorter one loses ~0.5 percent of fills.
So the only lever that raises the fill rate is to take liquidity where the model edge pays for it (cross), and to stop resting what
will not fill. Each number below is derived from those reads; none is a borrowed real-money constant (GG-1935).
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

from prediction_market_bot.c5_execution.placement import policy as pol
from prediction_market_bot.quant import money

SWITCH_ENV = "ARM_PLACEMENT_V2"
LOOK_RECORD = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "edge_location" / "exec_fills" / "LOOK_1.md"
EARLIEST_SWITCH_ON = "2026-12-01"  # H-EXEC-4 first look date; the switch also needs LOOK_RECORD to exist
TICK = pol.TICK

# Arms whose entry rule IS a model-vs-market edge (DOCTRINE section 1: "model_p > market + vig is the fade arm's entry rule"). Only
# these may be crossed on the model's edge; RIDE / MOMENTUM / POT_OF_GOLD enter on tree state, not on model_p, so no edge number exists
# to pay a spread with.
EDGE_ARMS = frozenset({"FADE", "MODEL_FADE"})

# Lifetime. DERIVATION: of ~210 filled orders across the top books, one (NBA spread MODEL_FADE, hazard 0.00036 in the 40-60 s third)
# filled after the first 20 s; every other fill came inside the first third (medians 0.41-0.53 s). 20 s is the first bin edge that
# holds >= 99 percent of observed fills. Resting 40 s longer bought ~0.5 percent of fills and left a stale quote on the book.
LIFETIME_S = 20
INCUMBENT_LIFETIME_S = 60  # ADR-0072 DEMO_FILL_CANCEL_AFTER_S

# Offset. DERIVATION (best_offset): pay k ticks more only if the extra fills they buy cost less than they earn. The measured flow
# counterfactual gave 0 prints out of 160+ eligible orders at k = 1, 2, 3 on every top book except 1 print in 33 on NBA team-total
# MOMENTUM no (a RIDE/MOMENTUM book, not crossed) - so every offset is 0 and the table holds 0 until a read finds flow.
NET_PER_CONTRACT_E2 = 0.075  # E2 after fees per filled contract (fill join 20261128T235303Z, descriptive, flagged as such)

# Cross. DERIVATION: crossing pays the far touch plus the exact Kalshi taker fee; do it only when the model's own-side probability
# still clears that price, i.e. net edge >= 0. The floor is breakeven by construction: below it the order's own model says it loses.
CROSS_NET_FLOOR = 0.0


@dataclass(frozen=True)
class Rule:
    offset_ticks: int = 0
    lifetime_s: int = LIFETIME_S
    cross_on_edge: bool = False
    why: str = ""


@dataclass(frozen=True)
class Decision:
    option: str                  # rest_touch | rest_inside | cross
    price_yes: Optional[float]   # YES-frame limit (what submit_order takes)
    lifetime_s: int
    reason: str


def best_offset(flow: Dict[int, Tuple[int, int]], net: float = NET_PER_CONTRACT_E2) -> int:
    """flow: k ticks inside -> (eligible orders, orders with >= 1 print at/through that price). Returns the k >= 0 with the best
    expected gain per order versus resting at the touch: gain_k = (s_k - s_0) * (net - k*TICK) - s_0 * k*TICK, s = share with a print.
    Offset 0 unless some k has gain_k > 0 AND at least 5 eligible orders (a share on fewer is not a rate)."""
    def share(k):
        e, w = flow.get(k, (0, 0))
        return (w / e) if e else None
    s0 = share(0)
    best, best_gain = 0, 0.0
    for k in sorted(k for k in flow if k > 0):
        sk = share(k)
        if sk is None or s0 is None or flow[k][0] < 5:
            continue
        gain = (sk - s0) * (net - k * TICK) - s0 * k * TICK
        if gain > best_gain:
            best, best_gain = k, gain
    return best


# Frozen from the 20261129T0212Z read. Keyed (sport, family, arm, side); anything not named gets DEFAULT_RULE.
BOOK_RULES: Dict[Tuple[str, str, str, str], Rule] = {
    ("NBA", "total", "MODEL_FADE", "yes"): Rule(0, LIFETIME_S, True, "0/40 prints at k0..k3; 6 of 693 filled; edge arm"),
    ("NBA", "spread", "FADE", "yes"): Rule(0, LIFETIME_S, True, "0/32 k0, 0/13 k1; rest_inside 9/64 vs rest_touch 25/261 (n too small); edge arm"),
    ("NBA", "spread", "MODEL_FADE", "yes"): Rule(0, LIFETIME_S, True, "1/40 k0, 0 beyond; 22 of 158 filled; edge arm"),
    ("NBA", "spread", "RIDE", "no"): Rule(0, LIFETIME_S, False, "0/22 k0; tree-state arm, never crossed"),
    ("NBA", "spread", "MOMENTUM", "yes"): Rule(0, LIFETIME_S, False, "73 of 235 filled already; 1/38 k0; tree-state arm"),
    ("NBA", "total", "MOMENTUM", "no"): Rule(0, LIFETIME_S, False, "36 of 184 filled; 1/36 k0; tree-state arm"),
    ("NBA", "team_total", "MOMENTUM", "no"): Rule(0, LIFETIME_S, False, "0 of 204 filled; 1/33 k0, 1/20 k1; tree-state arm"),
    ("NBA", "team_total", "RIDE", "no"): Rule(0, LIFETIME_S, False, "0 of 112 filled; 0/32 k0; tree-state arm"),
    ("NHL", "total", "RIDE", "yes"): Rule(0, LIFETIME_S, False, "0 of 209 filled; 0/37 k0; tree-state arm"),
    ("NHL", "total", "RIDE", "no"): Rule(0, LIFETIME_S, False, "0 of 128 filled; 0/38 k0; tree-state arm"),
}
DEFAULT_RULE = Rule(0, LIFETIME_S, True, "pooled: no book read shows flow at any offset; lifetime from the pooled fill latency")


def rule_for(sport: str, family: str, arm: str, side: str) -> Rule:
    r = BOOK_RULES.get((str(sport).upper(), str(family), str(arm), str(side)), DEFAULT_RULE)
    if r.cross_on_edge and str(arm) not in EDGE_ARMS:  # a table edit cannot turn on crossing for a tree-state arm
        return Rule(r.offset_ticks, r.lifetime_s, False, r.why)
    return r


def look_recorded(path: Path = LOOK_RECORD) -> bool:
    return path.exists()


def is_on(value: Optional[str], look_path: Path = LOOK_RECORD) -> bool:
    """On only when the switch reads exactly "on" AND the H-EXEC-4 first look is recorded. Anything else is OFF (the default)."""
    return str(value or "").strip().lower() == "on" and look_recorded(look_path)


def cross_net(own_model_p: float, own_ask: float, series: str) -> float:
    """Model-expected net per contract if we take the far touch: own-side model probability - far-touch price - exact taker fee."""
    return float(own_model_p) - float(own_ask) - money.fee_rate(series, min(max(float(own_ask), 0.01), 0.99), "taker")


def decide(sport: str, family: str, arm: str, side: str, series: str, yes_bid: float, yes_ask: float,
           model_mid: Optional[float], switch: Optional[str] = None, look_path: Path = LOOK_RECORD) -> Optional[Decision]:
    """None when the challenger is OFF (the caller keeps the incumbent). Otherwise a Decision: cross when the arm is an edge arm, the
    rule allows it and the taker net clears the floor; else rest at the touch (or ``offset_ticks`` inside it when the spread has room);
    always with the rule's lifetime. One-sided or crossed books are not decided here (None): the incumbent skips them (ADR-0072)."""
    if not is_on(switch, look_path):
        return None
    if yes_bid is None or yes_ask is None or not (0.0 < yes_bid < yes_ask < 1.0):
        return None
    rule = rule_for(sport, family, arm, side)
    own_ask = yes_ask if side == "yes" else 1.0 - yes_bid
    if rule.cross_on_edge and model_mid is not None:
        own_p = float(model_mid) if side == "yes" else 1.0 - float(model_mid)
        n = cross_net(own_p, own_ask, series)
        if n >= CROSS_NET_FLOOR:
            return Decision("cross", pol.price_for("cross", side, yes_bid, yes_ask), rule.lifetime_s, f"cross: net {n:+.3f} >= floor")
    if rule.offset_ticks > 0:
        p = pol.price_for("rest_inside", side, yes_bid, yes_ask)
        ticks = round((yes_ask - yes_bid) / TICK)
        if p is not None and ticks >= rule.offset_ticks + 1:
            step = rule.offset_ticks * TICK
            p = round(yes_bid + step, 2) if side == "yes" else round(yes_ask - step, 2)
            return Decision("rest_inside", p, rule.lifetime_s, f"inside {rule.offset_ticks} ticks")
    return Decision("rest_touch", pol.price_for("rest_touch", side, yes_bid, yes_ask), rule.lifetime_s, "touch")
