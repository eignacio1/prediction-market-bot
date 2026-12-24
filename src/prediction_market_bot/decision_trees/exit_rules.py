"""The way out of an open bet (W177.3, T4-EXIT, EL-02). Pure: no I/O and no venue calls.

One function for filled positions (`evaluate`) and one for resting orders (`reason_dead`). The replay
(12_EXPLORATORY/exit_rules/score.py) and the manager (scripts/run_exit_manager.py) both call these, so
what was measured is what runs. Every price is the price of the side WE hold, at the bid we could hit.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Optional, Sequence

HOLD, TRIM, OUT, PULL = "HOLD", "TRIM", "OUT", "PULL"
TRIM_FRACTION = 0.75
_EPS = 1e-9


@dataclass(frozen=True)
class Rule:
    name: str
    kind: str          # hold | stop | stop_half | take | half
    x: float = 0.0


RULES: dict[str, Rule] = {r.name: r for r in (
    Rule("hold", "hold"),
    Rule("stop10", "stop", 0.10), Rule("stop19", "stop", 0.19), Rule("stop30", "stop", 0.30),
    Rule("stop_half", "stop_half"),
    Rule("take70", "take", 0.70), Rule("take85", "take", 0.85), Rule("take95", "take", 0.95),
    Rule("half0", "half", 0.0), Rule("half15", "half", 0.15),
)}

KINDS = ("favourite", "underdog", "longshot")
# The recorded exit for each kind of bet, chosen by the replay (RESULT_W177_3.md).
RULE_MAP: dict[str, str] = {"favourite": "hold", "underdog": "hold", "longshot": "hold"}


def kind_of(entry: float) -> str:
    if entry >= 0.50 - _EPS:
        return "favourite"
    return "underdog" if entry >= 0.20 - _EPS else "longshot"


@dataclass(frozen=True)
class Decision:
    action: str                  # HOLD | TRIM | OUT | PULL
    contracts: float             # contracts to close (0 for HOLD)
    reason: str
    mark: Optional[str] = None   # a once-only rule used itself up: "trimmed" or "half_done"


def evaluate(rule: Rule, *, entry: float, contracts: float, bid: Optional[float],
             half_reached: Optional[bool] = None, done: Sequence[str] = (), whole: bool = False) -> Decision:
    """What `rule` says about `contracts` of one side bought at `entry`, with `bid` for that side now.

    `half_reached` None means the clock is unknown. `done` holds the marks already used on this position.
    `whole` rounds a trim down to whole contracts (live orders); the replay sizes in fractions.
    """
    def hold(why: str, mark: Optional[str] = None) -> Decision:
        return Decision(HOLD, 0.0, why, mark)

    def leave(why: str, mark: Optional[str] = None) -> Decision:
        return Decision(OUT, contracts, why, mark)

    if contracts <= 0:
        return hold("nothing held")
    if rule.kind == "hold":
        return hold("hold to the result")
    if bid is None or not 0 < bid < 1:
        return hold("no bid to hit")
    if rule.kind == "stop":
        if bid <= entry - rule.x + _EPS:
            return leave(f"price {bid:.2f} is {rule.x:.2f} or more under the {entry:.2f} paid")
        return hold("price has not fallen far enough")
    if rule.kind == "stop_half":
        if bid <= entry / 2 + _EPS:
            return leave(f"price {bid:.2f} is half or less of the {entry:.2f} paid")
        return hold("price has not halved")
    if rule.kind == "take":
        if "trimmed" in done:
            return hold("already trimmed")
        if rule.x < entry + 0.05 - _EPS or bid < rule.x - _EPS:
            return hold("target not reached")
        n = contracts * TRIM_FRACTION
        if whole:
            n = float(math.floor(n + _EPS))
        if n <= 0:
            return hold("too few contracts to trim")
        return Decision(TRIM, n, f"price {bid:.2f} reached {rule.x:.2f}", "trimmed")
    if rule.kind == "half":
        if "half_done" in done:
            return hold("half-time decision already made")
        if half_reached is None:
            return hold("clock unknown")
        if not half_reached:
            return hold("waiting for half time")
        if bid < entry - rule.x - _EPS:
            return leave(f"behind at half time: {bid:.2f} against {entry:.2f} paid", "half_done")
        return hold("not behind enough at half time", "half_done")
    raise ValueError(f"unknown rule kind {rule.kind!r}")


# ── resting orders: the reason is dead ────────────────────────────────────────

def _ts(value: Any) -> Optional[datetime]:
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None


def _out_now(who_out: Sequence[Mapping[str, Any]]) -> dict[str, Mapping[str, Any]]:
    return {str(w["player"]).strip().lower(): w for w in who_out
            if w.get("player") and str(w.get("status", "")).strip().lower() == "out"}


def reason_dead(order: Mapping[str, Any], *, latest_who_out: Optional[Sequence[Mapping[str, Any]]],
                own_bid: Optional[float], own_ask: Optional[float]) -> Optional[str]:
    """Why a RESTING order should be pulled, or None. A missing field is unknown, and unknown holds.

    `order`: side ("yes"/"no"), limit (price of our side), ts, team (the team our side is on, if known),
    who_out (as it was when the order went in), reasons ([{name, side, strength, words}]).
    `latest_who_out`: the newest list for the same game, each row with report_at. None means not read.
    """
    limit = order.get("limit")
    if limit is not None and own_bid is not None and own_ask is not None and (own_bid + own_ask) / 2 < limit - _EPS:
        return f"the price moved below our {limit:.2f}"

    then, placed = order.get("who_out"), _ts(order.get("ts"))
    if latest_who_out is None or placed is None:
        return None
    ours = [r for r in (order.get("reasons") or []) if r.get("side") == order.get("side")]
    words = " ".join(str(r.get("words", "")) for r in ours).lower()
    now_out = _out_now(latest_who_out)

    for player, w in now_out.items():                      # someone our side relies on is ruled out
        report = _ts(w.get("report_at"))
        relied = bool(order.get("team")) and w.get("team") == order.get("team")
        if relied and report is not None and report > placed and player not in _out_now(then or []):
            return f"{w['player']} is now out"

    if not then:
        return None
    newest = max((t for t in (_ts(w.get("report_at")) for w in latest_who_out) if t), default=None)
    if newest is None or newest <= placed:                  # no newer report: an absence from the list proves nothing
        return None
    was_out = _out_now(then)
    named = {p for p in was_out if p in words}
    if not named and any("out" in str(r.get("name", "")).lower().split("_") for r in ours):
        named = set(was_out)                                # an absence reason that names no one
    for player in sorted(named - set(now_out)):
        return f"{was_out[player]['player']} is back"
    return None
