"""W168.3: the DESK-WHEN and DESK-WHAT policies. Both are taker-at-touch (no tape needed) and paired on the same opportunities (replay.py).

An opportunity is a market ticker's decision. ``o["later"]`` (WHEN only) holds the same ticker's later pre-start quotes, oldest first; the side
chosen at the first decision is held. Every WHEN policy is causal: it uses only quotes at or before the time it acts.
"""
from __future__ import annotations

from typing import Dict

from . import replay as rp

# hours to start, (low, high]
HOUR_BUCKETS = {"h24_plus": (24.0, None), "h6_24": (6.0, 24.0), "h2_6": (2.0, 6.0), "h0_2": (0.0, 2.0)}
MOVE_TICKS = (2, 5)
LONGSHOT = 0.20


def hours_to_start(o: dict, ts: float) -> float:
    return (o["start"].timestamp() - ts) / 3600.0


def _in(h: float, lo, hi) -> bool:
    return h > lo and (hi is None or h <= hi)


def wait_for_hours(lo, hi):
    """Take the same side at the first logged quote in the bucket. No quote there (or the decision is already past it) = unknown.
    A first decision already inside the bucket is not a wait: unknown, so the cell counts only real comparisons."""
    def f(o: dict):
        if _in(hours_to_start(o, o["ts"]), lo, hi):
            return rp.UNKNOWN
        for ts, yb, ya in o["later"]:
            if _in(hours_to_start(o, ts), lo, hi):
                return rp.Order(None, quote=(ts, yb, ya))
        return rp.UNKNOWN
    return f


def wait_for_move(ticks: int):
    """Act at the first logged quote whose mid has moved >= ``ticks`` from the first decision's mid; never moved = no order."""
    def f(o: dict):
        mid0 = (o["yb"] + o["ya"]) / 2.0
        for ts, yb, ya in o["later"]:
            if round(abs((yb + ya) / 2.0 - mid0) / rp.bf.TICK, 6) >= ticks:
                return rp.Order(None, quote=(ts, yb, ya))
        return None
    return f


def only(pred):
    """Trade (taker) only the opportunities in the subset; the rest get no order. diff vs 'trade all' = minus the excluded net."""
    return lambda o: rp.Order(None) if pred(o) else None


def is_prop(o: dict) -> bool:
    return "PLAYER" in o["market_type"]


def is_game_line(o: dict) -> bool:
    return not is_prop(o) and "COMBO" not in o["market_type"]


def is_longshot(o: dict) -> bool:
    return rp.bf.far_touch(o["side"], o["yb"], o["ya"]) <= LONGSHOT + rp.bf.EPS


WHEN_CANDIDATES: Dict[str, rp.Policy] = {**{"wait_" + k: wait_for_hours(*v) for k, v in HOUR_BUCKETS.items()},
                                         **{"wait_move_%dt" % k: wait_for_move(k) for k in MOVE_TICKS}}
WHAT_CANDIDATES: Dict[str, rp.Policy] = {"props_only": only(is_prop), "game_lines_only": only(is_game_line),
                                         "longshot_only": only(is_longshot), "non_longshot_only": only(lambda o: not is_longshot(o))}
MISSING = {
    "DESK-WHEN": ["news windows: no news timestamp on any logged row"],
    "DESK-WHAT": ["props: no prop rows in the settled shadow files (prop cells started logging 11-12, inside the sealed window)",
                  "liquidity tier by book depth: no depth on settled rows and the depth archive almost never has a sample near a decision (FIELD_AUDIT)",
                  "combos: no combo quote or combo settlement"],
}
