"""W148.1 (EXECUTION E1/E2, SW-10 D12): demo orders that CROSS to the far touch for the one earned leaf. Built OFF.

Leaf ``NFL|NFL_SPREAD|T3|4|down``, arm RIDE: +0.0750 per contract, 90% game-clustered [+0.0448, +0.1041], 39 games. That number is a TAKER
paper number (YES at the ask, NO at 1 - the YES bid, plus the taker fee). Resting orders are adversely selected (93% never fill), so a
resting order would test something the look did not measure. PREREG_QUALIFICATION_DRAFT_W146_1.md s3, placement B: for this leaf only, cross.

What this module decides, and nothing else:
  * price     the side's best ask at order time (the far touch): ``placement.policy.price_for("cross", ...)``, the book already read by
              ``demo_fill_policy.decide`` for this order.
  * lifetime  the placement branch's crossed-order lifetime (20 s, the derived crossed-order lifetime). The PREREG is silent on a lifetime: this is a BUILD
              PARAMETER, stated in TAKER_W148_1.md and flagged for Earl in the handoff.
  * size      none. The stake is whatever ``arm_orders.sized_stake`` already produced (PREREG s4: "No new size", no cap invented).

Every other row is untouched: ``plan`` returns None unless the switch reads exactly "on" AND the row is this leaf's RIDE row.
Switch ``PM_EARNED_LEAF_TAKER`` is an ORDER switch (never a logging key: ``logging_switches.LOGGING_KEYS`` does not list it, so no
logging-only cron can ever load it). In code it refuses before ``NOT_BEFORE`` (H-EXEC-4 Look 2 read, 2026-12-08T10:00Z) even when ON: the
orders in Look 2's population must stay clean (SW-10 D3). A refusal places nothing differently: the row takes today's path.

Orders carry ``placement = "earned_leaf_taker"`` and NO ``ab_arm`` / ``T_switch`` (they are in no placement A/B half); the A/B reader
(``c5_execution/placement/ab_read``) drops them by that tag. They also carry ``closing_line``'s key names (market_ticker, ts_utc, mid,
yes_bid, yes_ask, start_time_utc, the SHADOW row's values) so ``quant.closing_line`` can score them, plus the far touch paid.

CLV-at-fill: ``closing_line`` scores the row's ask, not the fill. ``clv_at_fill`` below joins the fill price (from the order-to-fill join's records,
by order_id) to the same archive closes and scores close - fill. Pure; the caller supplies the closes.

Demo only, Kelly 0, no real capital (Hard Rule 2).
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Optional, Tuple

from prediction_market_bot.c5_execution.placement import policy as plc
from prediction_market_bot.decision_trees import placement_branch as pb

SWITCH_ENV = "PM_EARNED_LEAF_TAKER"
PLACEMENT = "earned_leaf_taker"
# The leaf's id as the router writes it. quant.earned_leaf.LEAF is the same string; it is repeated here (a test pins equality) because
# importing quant.earned_leaf would load the evidence / forward-test stack into the order process.
LEAF_ID = "NFL|NFL_SPREAD|T3|4|down"
ARM = "RIDE"
NOT_BEFORE = datetime(2026, 12, 8, 10, 0, 0, tzinfo=timezone.utc)   # H-EXEC-4 Look 2 read time (SW-10 D3)
LIFETIME_S = pb.v2.LIFETIME_S   # reached through placement_branch: nothing else may name the v2 module (test_w133_2)

ORDER, SKIP, REFUSED = "ORDER", "SKIP", "REFUSED"
SKIP_BOOK = "earned_leaf_taker_book_unusable"
REFUSAL = "before_look_2_read_2026-12-08T10:00Z"
CLOSING_LINE_KEYS = ("market_ticker", "ts_utc", "mid", "yes_bid", "yes_ask", "start_time_utc")


def is_on(value: Optional[str]) -> bool:
    """On only for exactly "on" (any case, trimmed). Anything else, including unset, is OFF."""
    return str(value or "").strip().lower() == "on"


def applies(row: dict, router: dict, arm: Optional[str]) -> bool:
    """This leaf's RIDE row on NFL and nothing else."""
    return (str(row.get("sport") or "").lower() == "nfl" and arm == ARM and (router or {}).get("leaf_id") == LEAF_ID)


def plan(row: dict, router: dict, arm: Optional[str], side: str, book: Optional[dict], now: datetime,
         switch_value: Optional[str]) -> Optional[dict]:
    """None = not this module's row (today's path, unchanged). Else one of:
       {"action": REFUSED, "reason"}                                      the switch is on but Look 2 has not been read yet
       {"action": SKIP, "reason"}                                         the book cannot be crossed (not two-sided / not inside (0, 1))
       {"action": ORDER, "price_yes", "lifetime_s", "placement", "fields"}  cross to the far touch; ``fields`` are merged into the order row
    ``book`` is the dict ``demo_fill_policy.decide`` already read for this order (yes_bid / yes_ask). No API call is made here."""
    if not is_on(switch_value) or not applies(row, router, arm):
        return None
    if now < NOT_BEFORE:
        return {"action": REFUSED, "reason": REFUSAL}
    b = book or {}
    try:
        bid, ask = float(b["yes_bid"]), float(b["yes_ask"])
    except (KeyError, TypeError, ValueError):
        return {"action": SKIP, "reason": SKIP_BOOK}
    if side not in ("yes", "no") or not (0.0 < bid < ask < 1.0):
        return {"action": SKIP, "reason": SKIP_BOOK}
    price_yes = plc.price_for("cross", side, bid, ask)
    own_ask = ask if side == "yes" else 1.0 - bid          # what is paid per contract: the far touch in the side's own frame
    fields = {k: row.get(k) for k in CLOSING_LINE_KEYS}
    fields.update({"far_touch_price_yes": price_yes, "far_touch_paid": round(own_ask, 4), "taker_lifetime_s": LIFETIME_S,
                   "taker_book_yes_bid": bid, "taker_book_yes_ask": ask})
    try:
        fields["taker_fee_est"] = round(float(pb.v2.money.fee_rate(str(row.get("market_ticker") or "").split("-")[0],
                                                                 min(max(own_ask, 0.01), 0.99), "taker")), 5)
    except Exception:  # noqa: BLE001 - a fee estimate is evidence, never a gate; the fee actually charged comes from the fill
        fields["taker_fee_est"] = None
    return {"action": ORDER, "price_yes": price_yes, "lifetime_s": LIFETIME_S, "placement": PLACEMENT, "fields": fields}


# ------------------------------------------------------------------ reading
def skip_counts(rows: Iterable[dict]) -> Dict[str, int]:
    """GG-1935: every skip is a reported number. Over the arm-order log's rows: for this leaf's RIDE rows, skips by reason, plus the
    orders placed (``placed``), placed with the taker tag (``placed_taker``) and the taker's own refusals (``refused_before_look_2``)."""
    c: Counter = Counter()
    for r in rows:
        if (r.get("leaf_id") != LEAF_ID or str(r.get("sport") or "").lower() != "nfl"
                or ARM not in (r.get("arm"), r.get("arm_pre_nfl_rule"))):
            continue
        ev = r.get("event")
        if ev == "arm_skip":
            c["skip:" + str(r.get("reason"))] += 1
        elif ev == "arm_order" and r.get("ok"):
            c["placed"] += 1
            if r.get("placement") == PLACEMENT:
                c["placed_taker"] += 1
        if r.get("earned_leaf_taker_refused"):
            c["refused_before_look_2"] += 1
    return dict(c)


def clv_at_fill(fills: Iterable[dict], closes: Dict[str, Tuple[str, float]]) -> Tuple[List[dict], dict]:
    """Closing-line value at the FILL: the side's closing mid minus the price actually paid. ``fills`` are order-to-fill join records of taker
    orders (order_id, ticker, side, filled, fill_price in the side's own frame); ``closes`` is ``closing_line``'s ticker ->
    (ts, YES mid) map of the last pre-kickoff archive mid. -> (scored rows, coverage). Unfilled orders and tickers with no close
    score nothing and are counted."""
    out: List[dict] = []
    unfilled = no_close = 0
    for r in fills:
        if not r.get("filled") or r.get("fill_price") is None:
            unfilled += 1
            continue
        c = closes.get(r.get("ticker"))
        if c is None:
            no_close += 1
            continue
        yes_close = float(c[1])
        close_side = yes_close if r.get("side") == "yes" else 1.0 - yes_close
        out.append({"order_id": r.get("order_id"), "ticker": r.get("ticker"), "clv_fill": round(close_side - float(r["fill_price"]), 6)})
    return out, {"orders": unfilled + no_close + len(out), "scored": len(out), "unfilled": unfilled, "no_archive_close": no_close}
