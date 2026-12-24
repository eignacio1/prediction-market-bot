"""W112.3 / B-083 (D6 layer 7): the router's arm picks the side of the ADR-0072 demo forward test's orders.

DEMO ONLY, flat demo stake, kelly 0. Authorization: operator 2026-11-11 16:51 PT ("yes I approve"); recorded as
the superseding addendum ADR-0072-ADDENDUM-W112-3 (the frozen ADR-0072 file is not edited).

For a routed shadow row (row["router"] from shadow_route.router_fields):
  RIDE            backs the market's favoured side (mid >= 0.5 -> yes) at its price
  FADE            backs the other side
  MOMENTUM        backs the move's side (the router's side)
  POT_OF_GOLD     backs the longshot branch's side (the router's side)
  MODEL_FADE      backs the larger-net-edge side (the router's side)
  NO_BET / none   places nothing
For RIDE and FADE the side is derived here from the row and must equal the router's side; a disagreement skips.

Switch ARM_ORDERS: "on" -> the arm path replaces the old edge rule on routed rows; "dry" -> would-be orders are
logged, none placed, and the old rule runs exactly as before; anything else (default) -> OFF, today's behaviour.
Price and placement are the ADR-0072 policy (demo_fill_policy.decide: book anchor, 60 s cancel, max mid gap).
Stake goes through c4_risk_engine.arm_sizing.size_for (W113.1, via row_sizing: flat demo stake cut by the event / day /
arm / same-game caps; Kelly-shaped stake logged, never placed). The decision is logged on every order and skip. SIZER, if
set, overrides it (tests).
Every order and every would-be order carries: arm, leaf_id, split path (branch + filters fired), and the ADR-0072
assignment (treatment / control) the row would have had. Orders go to their own log so the placement comparison
(treatment vs control) is still read on its own rows.
Gates, in order: switch -> demo host -> kill switch (global + shadow band) -> arm -> side -> listing -> stake ->
demo-book event / day caps (arm_sizing constants, a backstop behind size_for) -> cash -> placement policy.
Production Kalshi or real funds: never.

W115.2 / GG-1935: the backstop used to compare stake PLACED against two real-money constants (risk._HARD_LIMITS
per-event exposure, and notional x risk.MAX_DAILY_LOSS_PCT = $150 of stake placed per day, logged as "daily_breaker"
although no loss was measured). The demo arm book now has its own caps in arm_sizing and this module reads no
real-money limit; risk.py is unchanged. Each order row also carries what the book looked like at submit
(``book_at_submit``, spread, sizes, hours to start), which the placement model needs.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Optional

from prediction_market_bot.c4_risk_engine import exposure_gate as xg
from prediction_market_bot.c4_risk_engine import arm_sizing as asz
from prediction_market_bot.decision_trees import row_sizing as rs
from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.decision_trees import order_permit_io as opm
from prediction_market_bot.c5_execution.placement import policy as plc
from prediction_market_bot.decision_trees import placement_branch as pb
from prediction_market_bot.decision_trees import earned_leaf_taker as elt
from prediction_market_bot.c5_execution import kill_switch_state as ksw
from prediction_market_bot.c5_execution.shadow_flat_stake import SHADOW_KILL_BAND, demo_host_ok, order_context

BOOK = "ARM_ORDERS"
SWITCH_ENV = "ARM_ORDERS"
KILL_BAND = SHADOW_KILL_BAND
ORDER_EVENT = "arm_order"
DEMO_CROSS_PLACEMENT = "demo_cross"  # W163.3: an order that crossed the demo book under DEMO_BOOK_CROSSING=edge
WOULD_EVENT = "arm_would_order"
SKIP_EVENT = "arm_skip"
NOTIONAL_USD = xg.SHADOW_NOTIONAL_USD
OFF, DRY, ON = "off", "dry", "on"
ARMS = ("RIDE", "FADE", "MOMENTUM", "POT_OF_GOLD", "MODEL_FADE")
_BRANCH_ARM = {"MOMENTUM_FOLLOW": "MOMENTUM", "MOMENTUM_FADE": "MOMENTUM"}

# size_for hook: Block 112.2 sets this to its per-arm rule. None -> today's flat demo stake.
SIZER: Optional[Callable[[str, Any, dict], float]] = None


def mode() -> str:
    v = (pol.switch_value(SWITCH_ENV) or "").strip().lower()
    return v if v in (ON, DRY) else OFF


def order_log_path() -> Path:
    return pol.log_path().parent / "arm_orders" / "orders.jsonl"


def append_order_log(entry: dict, path: Optional[Path] = None) -> None:
    p = path or order_log_path()
    p.parent.mkdir(parents=True, exist_ok=True)
    entry = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "book": BOOK, **entry}
    with open(p, "a") as fh:
        fh.write(json.dumps(entry, sort_keys=True) + "\n")


def _stream(path: Path):
    """W131.2 / GG-2014: yield parsed rows one line at a time -- never the whole file as text plus a line list."""
    try:
        with path.open() as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except FileNotFoundError:
        return


def _read(path: Path) -> list:
    return list(_stream(path))


def _placed(path: Optional[Path] = None, day: Optional[str] = None, event: Optional[str] = None) -> list:
    """The log's ok orders. With ``day`` / ``event`` (W133.1, GG-2014) keep only what the sizing read can use -- today's
    orders and this game's legs -- while streaming, so the whole 190 MB history is never held as parsed dicts. Every
    consumer (open_exposure, cap_reason) sums only those rows, so the numbers are unchanged."""
    gk = rs.game_key(event) if (day and event) else None

    def keep(e: dict) -> bool:
        if day is None:
            return True
        if str(e.get("ts", "")).startswith(day):
            return True
        if event is not None and e.get("event_ticker") == event:
            return True
        return bool(gk) and rs.game_key(e.get("event_ticker")) == gk

    return [e for e in _stream(path or order_log_path()) if e.get("event") == ORDER_EVENT and e.get("ok") and keep(e)]


def book_caps() -> asz.DemoBookCaps:
    """The demo arm book's cap profile from the ARM_BOOK_CAPS switch (default OFF -> base 5 / 50 / 25)."""
    return asz.demo_book_caps(pol.switch_value(asz.CAPS_SWITCH_ENV))


def cap_reason(event: str, stake: float, day: str, path: Optional[Path] = None,
               caps: Optional[asz.DemoBookCaps] = None) -> Optional[str]:
    """Backstop behind size_for (it matters only when a SIZER override skips arm_sizing): stake placed today in the demo
    arm book, per event and in total, against the demo book's own caps. No real-money limit is read here."""
    caps = caps or book_caps()
    today = [e for e in _placed(path, day=day) if str(e.get("ts", "")).startswith(day)]
    if sum(float(e.get("stake_usd") or 0) for e in today if e.get("event_ticker") == event) + stake > \
            caps.event_usd + 1e-9:
        return "demo_book_event_cap"
    if sum(float(e.get("stake_usd") or 0) for e in today) + stake > caps.day_usd + 1e-9:
        return "demo_book_day_cap"
    return None


def submit_context(row: dict, side: str, meta: Optional[dict], now: datetime) -> dict:
    """What a later fill analysis needs, from the row and the book read the placement rule already made (no API call)."""
    ctx = order_context(row, side, now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    ctx["book_at_submit"] = {k: (meta or {}).get(k) for k in ("yes_bid", "yes_ask", "book_mid", "model_mid", "gap", "spread",
                                                              "yes_bid_size", "yes_ask_size")}
    # W117.1 (B-095): the spread and the depth at the order's OWN touch are logged explicitly (YES rests on the bid, NO on the ask)
    b = ctx["book_at_submit"]
    if (meta or {}).get("book_source"):  # W157.2: present only when DEMO_BOOK_PRICING is ON; OFF rows keep their exact keys
        b["book_source"] = meta["book_source"]
    if b.get("spread") is None and b.get("yes_bid") is not None and b.get("yes_ask") is not None:
        b["spread"] = round(float(b["yes_ask"]) - float(b["yes_bid"]), 4)
    b["own_touch_size"] = b.get("yes_bid_size") if side == "yes" else b.get("yes_ask_size")
    ctx["hours_to_start"] = row.get("horizon_hours_to_start")
    ctx["start_time_utc"] = row.get("start_time_utc")
    return ctx


def feed_exposure_gate(path: Optional[Path] = None) -> None:
    try:
        xg.record_book(BOOK, xg.shadow_state(path or order_log_path(), NOTIONAL_USD, ORDER_EVENT, lazy=True),
                       xg.load_settled()[0])
    except Exception as e:  # noqa: BLE001
        try:
            xg.mark_feed_failed(BOOK, repr(e)[:200])
        except Exception:  # noqa: BLE001
            pass


def size_for(arm: str, cell: Any, context: dict) -> float:
    """Stake in demo USD. Default = today's flat demo stake (ADR-0050 measurement stake). 112.2 replaces it via SIZER."""
    if SIZER is not None:
        return float(SIZER(arm, cell, context))
    from prediction_market_bot.run_t4_mlb_live import measurement_stake_and_stratum
    return float(measurement_stake_and_stratum(context["entry"])[0])


def sized_stake(arm: str, row: dict, router: dict, side: str, ctx: dict, log: Optional[Path], now: datetime,
                caps: Optional[asz.DemoBookCaps] = None):
    """(stake, {'size_for': {...}}). The SIZER hook (if set) wins and carries no decision; else layer 6, arm_sizing.size_for,
    with the open exposure and same-game legs read from the arm order log (W113.1)."""
    if SIZER is not None:
        return float(SIZER(arm, None, ctx)), {}
    flat = size_for(arm, None, ctx)
    d = rs.order_decision(row, router, side, flat,
                           _placed(log, day=now.strftime("%Y-%m-%d"), event=row.get("event_ticker")), now, caps)
    return float(d.stake_usd), d.as_row_fields()


def arm_of(router: Optional[dict]) -> Optional[str]:
    """The arm the router logged for this row, normalised; None when unrouted or NO_BET."""
    if not router or router.get("branch") in (None, "ERROR"):
        return None
    a = router.get("arm") or router.get("branch")
    a = _BRANCH_ARM.get(a, a)
    return a if a in ARMS else None


def side_for(arm: str, row: dict, router: dict) -> Optional[str]:
    """yes / no, or None. RIDE and FADE are derived from the row's mid and must match the router's side."""
    rs = (router.get("side") or "").lower() or None
    if arm in ("RIDE", "FADE"):
        mid = row.get("mid")
        if mid is None or float(mid) == 0.5:
            return None
        fav = "yes" if float(mid) > 0.5 else "no"
        want = fav if arm == "RIDE" else ("no" if fav == "yes" else "yes")
        return want if rs == want else None
    return rs if rs in ("yes", "no") else None


NFL_PER_LEAF_REASON = "hypothesis closed (EXP-W110.5 NFL per-leaf, parked for R&D)"


def is_nfl_per_leaf(row: dict, router: dict) -> bool:
    """True for an NFL row whose route came from the per-leaf arm map (W111.3: reason "leaf_arm:<arm>", a leaf_id on the
    route). Only the demo order is withheld: the router and the shadow rows are untouched and keep logging."""
    if str(row.get("sport") or "").lower() != "nfl":
        return False
    return bool(router.get("leaf_id")) and "leaf_arm:" in str(router.get("reason") or "")


# W149.2 (SW-10 D3/D13, GG-2063): how far the NFL per-leaf withholding lifts. ONE order-path switch, read with pol.switch_value (override file, else env).
#   unset / "withhold_all" / anything unrecognised  today's behaviour, byte-identical (fail closed)
#   "earned_leaf"  withholding returns False only for the earned leaf's RIDE row AND only while PM_EARNED_LEAF_TAKER is on; the leaf never gets a resting order
#   "lift_all"     D3 as written (every NFL per-leaf row is released), but the earned leaf's RIDE row is still taker-only (withheld when the taker is off)
# Before elt.NOT_BEFORE (H-EXEC-4 Look 2 read, 2026-12-08T10:00Z) every value behaves as withhold_all: same reason string, one extra refusal field.
SCOPE_ENV = "PM_NFL_PER_LEAF_SCOPE"
SCOPE_WITHHOLD_ALL, SCOPE_EARNED_LEAF, SCOPE_LIFT_ALL = "withhold_all", "earned_leaf", "lift_all"
SCOPE_REFUSAL = "before_look_2_read_2026-12-08T10:00Z"


def per_leaf_scope(value: Optional[str] = None) -> str:
    """The scope switch's effective value: "earned_leaf" / "lift_all" only on an exact (trimmed, case-insensitive) match, else "withhold_all"."""
    v = str(pol.switch_value(SCOPE_ENV) if value is None else value or "").strip().lower()
    return v if v in (SCOPE_EARNED_LEAF, SCOPE_LIFT_ALL) else SCOPE_WITHHOLD_ALL


def nfl_per_leaf_withheld(row: dict, router: dict, arm: Optional[str], now: datetime) -> tuple[bool, dict]:
    """(withheld, extra log fields) for a row that ``is_nfl_per_leaf`` flagged. Pure apart from reading the two switches.
    The fields are only ever ``nfl_per_leaf_scope_refused`` (a non-default scope was set but Look 2 has not been read): evidence, never a gate."""
    scope = per_leaf_scope()
    if scope == SCOPE_WITHHOLD_ALL:
        return True, {}
    if now < elt.NOT_BEFORE:
        return True, {"nfl_per_leaf_scope_refused": SCOPE_REFUSAL, "nfl_per_leaf_scope": scope}
    taker_on = elt.is_on(pol.switch_value(elt.SWITCH_ENV))
    if elt.applies(row, router, arm):   # the earned leaf: taker-only under both scopes, so a resting order for it can never be placed
        return (not taker_on), {}
    return (scope != SCOPE_LIFT_ALL), {}


# SW-12 12-23: LEAF-MAP-FWD judged the map's leaves on 12-05 and, by its own rule, a leaf that did not pass goes to no bet. NFL was withheld on 11-17;
# NBA and NHL never were. ORDER switch, comma list of sports (e.g. "nhl,nba"); unset = nothing withheld, byte-identical. Demo orders only: the router, the
# map file and the shadow rows are untouched and keep logging. By sport, not by leaf, because a kept filter split can re-arm a NO_BET leaf.
MAP_OFF_ENV = "PM_MAP_ORDERS_OFF"
MAP_OFF_REASON = "hypothesis closed (LEAF-MAP-FWD, parked for R&D)"
MAP_OFF_SPORTS = ("nba", "nhl")


def map_orders_off(row: dict, value: Optional[str] = None) -> bool:
    raw = pol.switch_value(MAP_OFF_ENV) if value is None else value
    off = {x.strip().lower() for x in str(raw or "").split(",")} & set(MAP_OFF_SPORTS)
    return str(row.get("sport") or "").strip().lower() in off


def is_routed(row: dict) -> bool:
    """True when the row carries a usable router decision (so the arm, not the old rule, owns it when ON)."""
    r = row.get("router")
    return bool(r) and r.get("branch") not in (None, "ERROR")


def act(row: dict, client: Any, now: Optional[datetime] = None, log: Optional[Path] = None) -> Optional[dict]:
    """One routed row -> at most one demo order. Returns the outcome dict, or None when the switch is OFF.
    Never raises on a refusal; every outcome is logged."""
    m = mode()
    if m == OFF:
        return None
    now = now or datetime.now(timezone.utc)
    ticker = row.get("market_ticker")
    rid = f"{row.get('run_id')}|{ticker}"
    router = row.get("router") or {}
    arm = arm_of(router)
    base = {"row_id": rid, "ticker": ticker, "event_ticker": row.get("event_ticker"), "sport": row.get("sport"),
            "market_type": row.get("market_type"), "band": row.get("band"), "mode": m,
            "arm": arm or router.get("branch") or "UNROUTED", "leaf_id": router.get("leaf_id"),
            "split_path": {"branch": router.get("branch"), "tier": router.get("tier"),
                           "filters_fired": router.get("filters_fired") or [], "reason": router.get("reason")}}
    # W116.3 (B-092, layer 6): every routed row carries the sizing decision it would get on an empty book, before any
    # skip - a NO_BET leaf sizes to 0 ("NO_BET arm: no stake"); a placed order's richer decision overwrites it below.
    if router.get("branch") not in (None, "ERROR"):
        try:
            rd = rs.row_decision(row, router)
        except Exception as e:  # noqa: BLE001 - sizing evidence never blocks the arm path
            rd = {"size_for_error": (type(e).__name__ + ":" + str(e))[:160]}
        if rd:
            base.update(rd)

    def out(event, reason, **kw):
        r = {"event": event, "reason": reason, **base, **kw}
        append_order_log(r, log)
        return r

    if not demo_host_ok():
        return out(SKIP_EVENT, "production_host_refused")
    halted = ksw.halt_reason(band_name=KILL_BAND)
    if halted:
        return out(SKIP_EVENT, "kill_switch_halted", meta=halted)
    if arm is None:
        return out(SKIP_EVENT, "no_bet" if router.get("branch") == "NO_BET" else "unrouted")
    if is_nfl_per_leaf(row, router):  # W117.1 A3, operator-approved 11-17 17:45 PT: NFL v1 per-leaf demo orders route to NO BET
        held, extra = nfl_per_leaf_withheld(row, router, arm, now)   # W149.2: PM_NFL_PER_LEAF_SCOPE (unset = withhold all, as before)
        if held:
            base["arm_pre_nfl_rule"], base["arm"] = arm, "NO_BET"
            return out(SKIP_EVENT, NFL_PER_LEAF_REASON, **extra)
    if map_orders_off(row):
        base["arm_pre_map_off"], base["arm"] = arm, "NO_BET"
        return out(SKIP_EVENT, MAP_OFF_REASON)
    side = side_for(arm, row, router)
    if side is None:
        return out(SKIP_EVENT, "side_unavailable_or_disagrees", router_side=router.get("side"))
    mid = row.get("mid")
    if not ticker or mid is None:
        return out(SKIP_EVENT, "row_missing_fields")
    would = "treatment" if pol.assigned(rid) else "control"  # the ADR-0072 assignment this row would have had
    base["adr0072_assignment"] = would
    why = pol.listing_skip_reason(client, ticker)
    if why:
        return out(SKIP_EVENT, why)
    entry_guess = float(mid) if side == "yes" else 1.0 - float(mid)
    ctx = {"entry": entry_guess, "row": row, "router": router, "side": side, "assignment": would}
    caps = book_caps()
    base["book_caps"] = caps.profile
    stake, sz = sized_stake(arm, row, router, side, ctx, log, now, caps)
    base.update(sz)
    base["size_arm"] = rs.sizing_arm(router)
    if stake <= 0:
        return out(SKIP_EVENT, "size_zero:" + str((sz.get("size_for") or {}).get("reason", "sizer")), stake_usd=stake)
    why = cap_reason(row.get("event_ticker") or ticker, stake, now.strftime("%Y-%m-%d"), log, caps)
    if why:
        return out(SKIP_EVENT, why, stake_usd=stake)
    why = pol.cash_skip_reason(client, stake)
    if why:
        return out(SKIP_EVENT, why, stake_usd=stake)
    dec = pol.decide(client, ticker, side, float(mid), rid)  # ADR-0072 placement: book anchor, mid-gap skip
    if dec.action != "SUBMIT":
        return out(SKIP_EVENT, dec.reason, meta=dec.meta, stake_usd=stake)
    price_yes = dec.mid_price
    # W148.1 (SW-10 D12): the earned leaf's RIDE order crosses to the far touch. None for every other row and whenever
    # PM_EARNED_LEAF_TAKER is not "on" (default OFF); after the NFL per-leaf withholding return above, so D3 still governs it.
    tk = elt.plan(row, router, arm, side, dec.meta, now, pol.switch_value(elt.SWITCH_ENV))
    if tk is not None and tk["action"] == elt.REFUSED:
        base["earned_leaf_taker_refused"], tk = tk["reason"], None
    if tk is not None and tk["action"] == elt.SKIP:
        return out(SKIP_EVENT, tk["reason"], meta=dec.meta, stake_usd=stake)
    xc = None  # W163.3: DEMO_BOOK_CROSSING=edge (default OFF = None everywhere below, so every row is exactly today's). Not for the earned leaf's taker row.
    xc_on = pol.crossing_on()
    if tk is None and xc_on:
        bk0 = dec.meta or {}
        try:
            fee = float(pb.v2.money.fee_rate(str(ticker).split("-")[0], min(max(float(bk0["yes_ask"]) if side == "yes" else 1.0 - float(bk0["yes_bid"]), 0.01), 0.99), "taker"))
        except Exception:  # noqa: BLE001 - no fee = rest (reason no_taker_fee), never an order on a guess
            fee = None
        xc = pol.crossing_plan(arm, pb.v2.EDGE_ARMS, side, row.get("p_yes"), bk0, fee)
        base.update(xc["fields"])
    placement = "rest_touch"  # ADR-0072 rule. W116.2: the per-arm choice runs only when ARM_PLACEMENT_POLICY=on (default off)
    sw = pol.switch_value(plc.SWITCH_ENV)
    if tk is None and not (xc and xc["cross"]) and (plc.is_on(sw) or plc.is_rules(sw)):  # W125.1: "rules" = the table first, then the measured rules; "current"/unset = today
        bk = dec.meta or {}
        if plc.is_rules(sw):
            from prediction_market_bot.c5_execution.placement import fill_model as _fm, model as _pm
            fam = _fm.family_of(str(ticker).split("-")[0])
            spr = round(float(bk["yes_ask"]) - float(bk["yes_bid"]), 4)
            p = plc.place_rules(arm, base.get("leaf_id"), side, float(bk["yes_bid"]), float(bk["yes_ask"]), fam,
                                _pm.hours_bucket(row.get("horizon_hours_to_start")), _pm.spread_bucket(spr), "rules",
                                order_key=rid)
        else:
            p = plc.place(arm, base.get("leaf_id"), side, float(bk["yes_bid"]), float(bk["yes_ask"]), "on", order_key=rid)
        base["placement_reason"] = p.reason
        if p.option == "no_place":
            return out(SKIP_EVENT, "placement_no_place", meta=dec.meta, stake_usd=stake)
        placement, price_yes = p.option, p.price_yes
    cancel_after = None
    if tk is None and not (xc and xc["cross"]) and pb.is_on(pol.switch_value(pb.SWITCH_ENV)):  # W135.3: OFF by default; needs the exact word "on" AND the H-EXEC-4 look recorded
        # W144.3: the A/B. Needs a valid T_switch; half the games (hash parity) follow the branch, the rest are placed exactly as today.
        ab = pb.assignment(row.get("event_ticker") or ticker, pol.switch_value(pb.T_SWITCH_ENV), now)
        if ab is None:
            base["ab_blocked"] = "t_switch_missing_or_invalid"
        else:
            base.update(ab)
            bk = dec.meta or {}
            b = pb.branch(str(row.get("sport", "")), ticker, arm, side, bk.get("yes_bid"), bk.get("yes_ask"), row.get("p_yes"),
                          row.get("horizon_hours_to_start"))
            if ab["ab_arm"] != pb.AB_BRANCH:
                if b is not None:
                    base["placement_branch_counterfactual"] = b  # control / pre-switch: placed as today; the branch is logged, never used
            elif b is not None:
                base["placement_branch"] = b
                if b["option"] == pb.SKIP:
                    return out(SKIP_EVENT, "placement_branch_skip", meta=dec.meta, stake_usd=stake)
                if b["price_yes"] is not None:
                    # only a CROSSED order carries the branch's lifetime; a rest order keeps today's (None = unchanged, 60 s at the touch)
                    placement, price_yes, cancel_after = "branch_" + b["option"], b["price_yes"], b["lifetime_s"]
    if xc is not None and xc["cross"]:  # W163.3: the far touch of the DEMO book, the crossed-order lifetime; no ab_arm / T_switch (the tag is how readers drop it)
        placement, price_yes, cancel_after = DEMO_CROSS_PLACEMENT, plc.price_for("cross", side, float((dec.meta or {})["yes_bid"]), float((dec.meta or {})["yes_ask"])), pb.v2.LIFETIME_S
    if tk is not None:  # a taker order is in no placement A/B half: no ab_arm / T_switch, the tag is how readers drop it
        placement, price_yes, cancel_after = tk["placement"], tk["price_yes"], tk["lifetime_s"]
    if xc_on:  # W163.3: the population label for H-DEMO-BOOK-EXEC-1 (taker / resting), only while the switch is ON
        base["demo_placement"] = pol.POP_TAKER if placement in (DEMO_CROSS_PLACEMENT, elt.PLACEMENT, "branch_cross") else pol.POP_RESTING
    entry = price_yes if side == "yes" else 1.0 - price_yes
    if m == DRY:
        return out(WOULD_EVENT, "dry_run_no_order", side=side, stake_usd=stake, price_yes=price_yes, entry_price=entry,
                   placement=placement)
    ok_permit, why_permit = opm.check("arm", {**base, "ticker": ticker, "side": side, "price_yes": price_yes, "stake_usd": stake}, now)  # W176.6: PM_ORDER_PERMIT, default off
    if not ok_permit:
        return out(SKIP_EVENT, "permit_none", permit_reason=why_permit, stake_usd=stake)
    order = client.submit_order(ticker=ticker, side=side, size_usd=stake, mid_price=price_yes, band=KILL_BAND,
                                client_order_id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"arm-orders/{rid}")))
    r = {"event": ORDER_EVENT, "ok": order.ok, "order_id": order.order_id, "stake_usd": stake, "side": side,
         "price_yes": price_yes, "entry_price": entry, "error": order.error, "placement": placement,
         **submit_context(row, side, dec.meta, now), **base, **(tk["fields"] if tk is not None else {})}
    if not order.ok:
        r.update(pol.refusal_context(client, None))
    append_order_log(r, log)
    if order.ok and order.order_id:
        pol.schedule_cancel(client, order.order_id, rid, ticker, cancel_after)
    feed_exposure_gate(log)
    return r
