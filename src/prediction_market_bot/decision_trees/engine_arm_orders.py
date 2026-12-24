"""W167.1 (H-ENGINE-ORDERS-1): the engine route of a board challenger row places a flat DEMO order; the fill is measured.

DEMO ONLY, flat demo stake, kelly_fraction 0. Pre-registration: 12_EXPLORATORY/engine_orders/PREREG.md (committed before any
order). Built OFF: PM_ENGINE_ORDER_FAMILIES (comma list of series tickers or market types) is empty by default.

Separate population: every line carries source="engine_v1", BOOK is ENGINE_ARM_ORDERS and the log is
logs/engine_arm_orders/orders.jsonl. Nothing here writes to the ARM_ORDERS or props logs, which the frozen tests read
(PREREG s5). Event names match arm_orders, so scripts/arm_orders_read.py --log joins fills unchanged.

Gates, in order (``offline_gate`` holds the ones a replay can evaluate): family enabled -> demo host -> kill switch ->
engine route (tree, side, known leaf) -> side -> band / time to tip (recomputed at order time) -> idempotency
(leaf, market, UTC day) -> another demo stream already on the market -> event / day caps -> listing -> cash (with the
sealed streams' reserve) -> ADR-0072 placement (demo book anchor, mid-gap skip) -> submit.
Production Kalshi or real funds: never.
"""
from __future__ import annotations

import json
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Optional

from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.decision_trees import order_permit_io as opm
from prediction_market_bot.c5_execution import kill_switch_state as ksw
from prediction_market_bot.c5_execution.shadow_flat_stake import SHADOW_KILL_BAND, demo_host_ok
from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.pregame_shadow.bands import band_for_horizon

SOURCE = "engine_v1"
BOOK = "ENGINE_ARM_ORDERS"
HYPOTHESIS = "H-ENGINE-ORDERS-1"
FAMILIES_ENV = "PM_ENGINE_ORDER_FAMILIES"
KILL_BAND = SHADOW_KILL_BAND
ORDER_EVENT, WOULD_EVENT, SKIP_EVENT = ao.ORDER_EVENT, ao.WOULD_EVENT, ao.SKIP_EVENT
DRY, ON = "dry", "on"

# PREREG s4: every number has its own derivation; no real-money constant is read.
FLAT_STAKE_USD = 1.00
# Widest ladder listed under one event in exp_output/PRICE_ARCHIVE 2026-11-28..12-22 (KXNBATEAMTOTAL, 54 markets) x $1:
# never binds on a normal slate, bounds a repeat.
EVENT_CAP_USD = 54.00
# Widest game-line board of one game (NBA spread 43 + total 46 + team total 54 + moneyline 2 = 145) x 16 games x $1.
DAY_CAP_USD = 2320.00
# Demo cash left for the streams the frozen tests read: the ARM_ORDERS raised day cap ($1500) + the props day cap ($408).
CASH_RESERVE_USD = 1908.00


def enabled_families() -> frozenset:
    return frozenset(x.strip() for x in (pol.switch_value(FAMILIES_ENV) or "").split(",") if x.strip())


def family_enabled(row: dict, families: Iterable[str]) -> bool:
    return row.get("family") in families or row.get("market_type") in families


def order_log_path() -> Path:
    return pol.log_path().parent / "engine_arm_orders" / "orders.jsonl"


def other_stream_logs() -> list:
    """Read-only: the two demo order logs whose fills frozen or running tests measure."""
    base = pol.log_path().parent
    return [base / "arm_orders" / "orders.jsonl", base / "props_arm_orders" / "orders.jsonl"]


def parse_ts(s: Any) -> Optional[datetime]:
    if not s:
        return None
    try:
        t = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=timezone.utc)


def tip_of(row: dict) -> Optional[datetime]:
    return parse_ts(((row.get("draws") or {}).get("inputs_stamp") or {}).get("tip_utc"))


def mid_of(row: dict) -> Optional[float]:
    b, a = row.get("yes_bid"), row.get("yes_ask")
    return None if b is None or a is None else (float(b) + float(a)) / 2.0


def engine_route(row: dict) -> Optional[dict]:
    return (row.get("dual") or {}).get("engine")


def stream(path: Path):
    """Parsed rows one line at a time."""
    try:
        with Path(path).open() as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except FileNotFoundError:
        return


class State:
    """What today's gates need, read once per run and updated as orders go in."""

    def __init__(self, day: str, m: str):
        self.day, self.m = day, m
        self.keys: set = set()
        self.event_usd: dict = defaultdict(float)
        self.day_usd = 0.0
        self.other_tickers: set = set()

    def add(self, entry: dict) -> None:
        want = ORDER_EVENT if self.m == ON else WOULD_EVENT
        if entry.get("event") != want or (self.m == ON and not entry.get("ok")):
            return
        if not str(entry.get("ts", "")).startswith(self.day):
            return
        stake = float(entry.get("stake_usd") or 0)
        self.keys.add(entry.get("order_key"))
        self.event_usd[entry.get("event_ticker")] += stake
        self.day_usd += stake


def load_state(now: datetime, m: str, log: Path, others: Iterable[Path] = ()) -> State:
    st = State(now.strftime("%Y-%m-%d"), m)
    for e in stream(log):
        st.add(e)
    for p in others:
        for e in stream(p):
            if e.get("event") == ORDER_EVENT and e.get("ok") and str(e.get("ts", "")).startswith(st.day):
                st.other_tickers.add(e.get("ticker"))
    return st


def order_key(leaf_id: str, ticker: str, day: str) -> str:
    return f"{leaf_id}|{ticker}|{day}"


def offline_gate(row: dict, route: Optional[dict], now: datetime, st: State) -> tuple:
    """(skip_reason or None, fields). Every gate that needs no venue, host or kill-switch read; the replay calls this too."""
    if not route:
        return "no_engine_route", {}
    if route.get("tree") in (None, "NO_BET"):
        return "engine_no_bet", {"route_reasons": route.get("reasons")}
    arm, leaf_id = route.get("leaf_arm"), route.get("leaf_id")
    if not leaf_id or not route.get("known") or not arm:
        return "unknown_leaf", {}
    ticker, mid = row.get("ticker"), mid_of(row)
    if not ticker or mid is None:
        return "row_missing_fields", {}
    side = ao.side_for(arm, {"mid": mid}, {"side": route.get("side")})
    if side is None:
        return "side_disagrees", {}
    tip = tip_of(row)
    if tip is None:
        return "no_tip_time", {}
    h = (tip - now).total_seconds() / 3600.0
    if h <= 0:
        return "tip_passed", {"hours_to_start_at_order": round(h, 4)}
    if band_for_horizon(h) is None or band_for_horizon(h) != row.get("band"):
        return "outside_band", {"hours_to_start_at_order": round(h, 4)}
    key = order_key(leaf_id, ticker, st.day)
    f = {"side": side, "order_key": key, "mid_yes": mid, "hours_to_start_at_order": round(h, 4)}
    if key in st.keys:
        return "already_ordered", f
    if ticker in st.other_tickers:
        return "other_stream_on_market", f
    if st.event_usd[row.get("event")] + FLAT_STAKE_USD > EVENT_CAP_USD + 1e-9:
        return "demo_book_event_cap", f
    if st.day_usd + FLAT_STAKE_USD > DAY_CAP_USD + 1e-9:
        return "demo_book_day_cap", f
    return None, f


def _append(entry: dict, path: Path, now: datetime) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    e = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "book": BOOK, **entry}
    with open(path, "a") as fh:
        fh.write(json.dumps(e, sort_keys=True, default=str) + "\n")


def base_fields(row: dict, route: Optional[dict], m: str) -> dict:
    ticker = row.get("ticker")
    return {"source": SOURCE, "prereg": HYPOTHESIS, "kelly_fraction": 0, "mode": m, "ticker": ticker,
            "row_id": f"{row.get('ts')}|{ticker}|{SOURCE}", "row_ts": row.get("ts"), "row_source": row.get("row_source"),
            "event_ticker": row.get("event"), "game_key": row.get("game_key"), "sport": row.get("sport"),
            "family": row.get("family"), "market_type": row.get("market_type"), "band": row.get("band"),
            "arm": (route or {}).get("leaf_arm") or "UNROUTED", "leaf_id": (route or {}).get("leaf_id"),
            "route_tree": (route or {}).get("tree"), "engine_route_basis": row.get("engine_route_basis"),
            "engine_p": row.get("engine_p"), "anchored_p": row.get("anchored_p")}


def act(row: dict, client: Any, st: State, now: datetime, families: frozenset, log: Optional[Path] = None) -> Optional[dict]:
    """One board challenger row -> at most one demo order. None when the family list is empty (OFF).

    A row outside the family list is counted by the caller from the returned dict but not written to the log."""
    if not families:
        return None
    path = log or order_log_path()
    route = engine_route(row)
    base = base_fields(row, route, st.m)

    def out(event, reason, **kw):
        r = {"event": event, "reason": reason, **base, **kw}
        _append(r, path, now)
        return r

    if not family_enabled(row, families):
        return {"event": SKIP_EVENT, "reason": "family_not_enabled", **base}
    if not demo_host_ok():
        return out(SKIP_EVENT, "production_host_refused")
    halted = ksw.halt_reason(band_name=KILL_BAND)
    if halted:
        return out(SKIP_EVENT, "kill_switch_halted", meta=halted)
    why, f = offline_gate(row, route, now, st)
    base.update(f)
    if why:
        return out(SKIP_EVENT, why)
    ticker, side, mid, key = row["ticker"], f["side"], f["mid_yes"], f["order_key"]
    stake = FLAT_STAKE_USD
    base["adr0072_assignment"] = "treatment" if pol.assigned(base["row_id"]) else "control"
    why = pol.listing_skip_reason(client, ticker)
    if why:
        return out(SKIP_EVENT, "listing:" + str(why))
    why = pol.cash_skip_reason(client, stake + CASH_RESERVE_USD)
    if why:
        return out(SKIP_EVENT, "cash_reserved_for_sealed_streams", stake_usd=stake)
    dec = pol.decide(client, ticker, side, mid, base["row_id"])
    if dec.action != "SUBMIT":
        return out(SKIP_EVENT, "placement:" + str(dec.reason), meta=dec.meta, stake_usd=stake)
    price_yes = dec.mid_price
    entry = price_yes if side == "yes" else 1.0 - price_yes
    if st.m != ON:
        r = out(WOULD_EVENT, "dry_run_no_order", stake_usd=stake, price_yes=price_yes, entry_price=entry, placement="rest_touch")
        st.add({**r, "ts": st.day})
        return r
    ok_permit, why_permit = opm.check("engine_arm", {**base, "ticker": ticker, "side": side, "price_yes": price_yes, "stake_usd": stake}, now)  # W176.6: PM_ORDER_PERMIT, default off
    if not ok_permit:
        return out(SKIP_EVENT, "permit_none", permit_reason=why_permit, stake_usd=stake)
    order = client.submit_order(ticker=ticker, side=side, size_usd=stake, mid_price=price_yes, band=KILL_BAND,
                                client_order_id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"engine-arm-orders/{key}")))
    ctx_row = {"mid": mid, "yes_bid": row.get("yes_bid"), "yes_ask": row.get("yes_ask"),
               "horizon_hours_to_start": f["hours_to_start_at_order"],
               "start_time_utc": tip_of(row).strftime("%Y-%m-%dT%H:%M:%SZ")}
    r = {"event": ORDER_EVENT, "ok": order.ok, "order_id": order.order_id, "stake_usd": stake, "price_yes": price_yes,
         "entry_price": entry, "error": order.error, "placement": "rest_touch",
         **ao.submit_context(ctx_row, side, dec.meta, now), **base}
    if order.ok:
        r["reason"] = "ok"
    else:
        r["reason"] = "submit_rejected"
        r.update(pol.refusal_context(client, None))
    _append(r, path, now)
    st.add({**r, "ts": st.day})
    if order.ok and order.order_id:
        pol.schedule_cancel(client, order.order_id, base["row_id"], ticker)
    return r
