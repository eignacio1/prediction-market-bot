"""W135.3: the placement branch inside the decision tree (D6 layer 7). After the router has chosen the arm for a leaf, this
chooses HOW the order is placed: rest at our own-side touch, cross to the far touch, or skip. A pure function of the arm, the
side, the live book and the model's own-side probability.

TWO SEPARATE THINGS, never to be confused:
  * LOGGING - ``branch()`` is computed for every routed row by ``shadow_route.route_row`` and written into the row's router block as
    ``placement_branch``, switch on or off. It changes nothing that is placed. H-EXEC-5 (EXP-EXECPLACE-001 and its W135.3
    extension) scores it later against what was actually placed.
  * PLACING - ``arm_orders.act`` places per the branch only when PM_PLACEMENT_BRANCH is exactly "on" AND the H-EXEC-4 first look is
    recorded (``placement_v2.look_recorded``). Default OFF; with it off, orders are placed exactly as before. Demo only, Kelly 0.

THE RULE (all numbers derived, none borrowed from a real-money constant, GG-1935):
  rest   our own-side touch (own bid), exactly today's ADR-0072 price. The default.
  cross  the far touch (own ask), only when ALL of:
           - the arm is an edge arm (placement_v2.EDGE_ARMS: FADE, MODEL_FADE) and the book rule allows it (placement_v2.rule_for);
           - the model's own-side probability is present;
           - expected edge vs the mid  >  taker fee  +  half the spread.
         That inequality IS ``placement_v2.cross_net(...) >= 0``: with own_ask = own_mid + half_spread,
             cross_net = own_p - own_ask - fee_taker = (own_p - own_mid) - half_spread - fee_taker
         so "the leaf's expected edge exceeds the taker fee plus half the spread" and "the taker net clears zero" are one test.
         Fee = ``quant.money.fee_rate(series, own_ask, "taker")`` = M * 0.07 * P * (1 - P) per contract, M from
         ``quant/kalshi_fees.json`` (Kalshi fee schedule: PDF effective 2026-07-07, web page read 2026-10-27); a series the schedule
         does not list takes M = 1 (the file's own default), which is the larger of the two fees and so the conservative direction.
         RIDE, MOMENTUM and POT_OF_GOLD never cross: they enter on tree state, no model edge exists to pay a spread with.
  skip   (a) the book is not two-sided / not strictly inside (0, 1), where the incumbent path also refuses; or (b) a MEASURED rule
         (config/placement_rules.json: >= 20 games and a written reason, W125.1) names ``no_place`` for this arm / family / hours /
         spread cell. The rules file is empty today, so (b) never fires yet; the branch is where it will, per leaf.
         NOT a skip rule: "the touch rarely fills" (team totals 5 of 538). That is a fill-rate fact, not an edge fact; a skip on it
         would remove orders from the arm test without a measured cell licensing it (no cell reaches 20 games).
  Offsets: every BOOK_RULES offset is 0 (placement_v2 derivation: no print at 1-3 ticks inside). A rule with a non-zero offset is not
  handled here and a test fails if one is added, so it cannot slip through silently.
Lifetime (20 s, placement_v2.LIFETIME_S) belongs to a CROSSED order only (W144.3): a rest order's ``lifetime_s`` is None, meaning
"unchanged", so it keeps today's DEMO_FILL_CANCEL_AFTER_S (60 s) at the touch. It is applied only when the branch is on.

W144.3 A/B (H-EXEC-5 PREREG s3, "assignment by game, hash parity"): even when the switch is on, only games whose parity reads
``branch`` follow the branch; the other half (``control``) are placed exactly as today. ``PM_PLACEMENT_T_SWITCH`` (ISO-8601 UTC,
written by the switch request) is required: with the switch on and no valid T_switch nothing changes. Orders carry ``placement``,
``ab_arm`` and ``T_switch``; H-EXEC-4 Look 3 onward excludes orders placed at or after T_switch.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from prediction_market_bot.c5_execution.placement import fill_model as _fm
from prediction_market_bot.c5_execution.placement import model as _pm
from prediction_market_bot.c5_execution.placement import policy as plc
from prediction_market_bot.decision_trees import placement_v2 as v2

SWITCH_ENV = "PM_PLACEMENT_BRANCH"
T_SWITCH_ENV = "PM_PLACEMENT_T_SWITCH"
AB_SALT = "placement-ab-v1"  # fixed in code before switch-on (H-EXEC-5 PREREG s3); changing it re-draws every game, so never edit it after a switch
AB_BRANCH, AB_CONTROL, AB_PRE_SWITCH = "branch", "control", "pre_switch"
REST, CROSS, SKIP = "rest", "cross", "skip"
ARMS = ("RIDE", "FADE", "MOMENTUM", "POT_OF_GOLD", "MODEL_FADE")


def is_on(value: Optional[str], look_path: Path = v2.LOOK_RECORD) -> bool:
    """On only when the switch reads exactly "on" AND the H-EXEC-4 first look is recorded. Anything else is OFF (the default)."""
    return str(value or "").strip().lower() == "on" and v2.look_recorded(look_path)


def game_of(event_ticker: Optional[str]) -> str:
    """KXNBASPREAD-26DEC04PHIATL and KXNBATOTAL-26DEC04PHIATL are one game: the part after the series. One game, one A/B arm."""
    e = str(event_ticker or "")
    return e.split("-", 1)[1] if "-" in e else e


def ab_arm(event_ticker: Optional[str]) -> str:
    """Hash parity of the game: ``branch`` follows the placement branch, ``control`` rests as today. Deterministic, ~50/50 by game."""
    h = hashlib.sha256(f"{AB_SALT}|{game_of(event_ticker)}".encode()).digest()
    return AB_BRANCH if int.from_bytes(h[:8], "big") % 2 == 0 else AB_CONTROL


def parse_t_switch(value: Optional[str]) -> Optional[datetime]:
    """T_switch as an aware UTC datetime, or None when unset / unparseable (the A/B then stays OFF)."""
    s = str(value or "").strip()
    if not s:
        return None
    try:
        t = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def assignment(event_ticker: Optional[str], t_switch_value: Optional[str], now: datetime) -> Optional[dict]:
    """The A/B fields for one order, or None when T_switch is missing / invalid (switch on but not armed: orders stay as today).
    ``pre_switch`` = an order placed before T_switch: never in the A/B."""
    ts = parse_t_switch(t_switch_value)
    if ts is None:
        return None
    arm = AB_PRE_SWITCH if now < ts else ab_arm(event_ticker)
    return {"ab_arm": arm, "T_switch": ts.strftime("%Y-%m-%dT%H:%M:%SZ"), "ab_game": game_of(event_ticker)}


def placed_before_switch(order_ts: Optional[str], t_switch_value: Optional[str]) -> bool:
    """The H-EXEC-4 population rule (PREREG_W144_3_AB s3): Look 3 onward judges only orders placed BEFORE T_switch. An order with no
    parseable time, or no T_switch set, counts as before (nothing was switched)."""
    ts, order = parse_t_switch(t_switch_value), parse_t_switch(order_ts)
    return True if ts is None or order is None else order < ts


def branch(sport: str, series: str, arm: Optional[str], side: Optional[str], yes_bid: Optional[float], yes_ask: Optional[float],
           model_p_yes: Optional[float], hours_to_start: Optional[float] = None, rules: Optional[dict] = None) -> Optional[dict]:
    """The branch for one routed leaf row, or None when there is no placement to decide (no arm / no side: NO_BET, unrouted).
    Never raises on a bad book: that is a logged skip. ``rules`` defaults to config/placement_rules.json."""
    if arm not in ARMS or side not in ("yes", "no"):
        return None
    out = {"option": REST, "price_yes": None, "lifetime_s": None, "reason": "default_rest", "cross_net": None,
           "edge_vs_mid": None, "half_spread": None, "taker_fee": None, "arm": arm, "side": side}
    if yes_bid is None or yes_ask is None or not (0.0 < float(yes_bid) < float(yes_ask) < 1.0):
        return {**out, "option": SKIP, "reason": "book_not_two_sided"}
    bid, ask = float(yes_bid), float(yes_ask)
    out["price_yes"] = plc.price_for("rest_touch", side, bid, ask)
    own_bid, own_ask = (bid, ask) if side == "yes" else (1.0 - ask, 1.0 - bid)
    half = (own_ask - own_bid) / 2.0
    out["half_spread"] = round(half, 4)
    family = _fm.family_of(str(series).split("-")[0])
    rule = v2.rule_for(sport, family, arm, side)
    out["family"] = family
    if rule.cross_on_edge and model_p_yes is not None:
        own_p = float(model_p_yes) if side == "yes" else 1.0 - float(model_p_yes)
        fee = v2.money.fee_rate(series, min(max(own_ask, 0.01), 0.99), "taker")
        edge_mid = own_p - (own_bid + own_ask) / 2.0
        net = v2.cross_net(own_p, own_ask, series)
        out.update(edge_vs_mid=round(edge_mid, 4), taker_fee=round(fee, 5), cross_net=round(net, 4))
        if net >= v2.CROSS_NET_FLOOR:
            return {**out, "option": CROSS, "price_yes": plc.price_for("cross", side, bid, ask), "lifetime_s": v2.LIFETIME_S,
                    "reason": f"edge {edge_mid:+.3f} > fee {fee:.3f} + half-spread {half:.3f}"}
    # A measured no_place rule (>= 20 games, written reason) is the only licensed skip besides an unusable book.
    spread_b = _pm.spread_bucket(round(ask - bid, 4))
    opt, why = plc.rule_choice(arm, family, _pm.hours_bucket(hours_to_start), spread_b, rules if rules is not None else plc.load_rules(None))
    if opt == "no_place":
        return {**out, "option": SKIP, "price_yes": None, "reason": why}
    return out


def fields(row: dict, series: str, arm: Optional[str], side: Optional[str]) -> Optional[dict]:
    """The logged block for a shadow row (router block key ``placement_branch``). Never raises: a failure is recorded, not propagated,
    so the router's own fields are never lost to it."""
    try:
        return branch(str(row.get("sport", "")), series, arm, side, row.get("yes_bid"), row.get("yes_ask"), row.get("p_yes"),
                      row.get("horizon_hours_to_start"))
    except Exception as e:  # noqa: BLE001
        return {"option": "error", "reason": (type(e).__name__ + ":" + str(e))[:120]}
