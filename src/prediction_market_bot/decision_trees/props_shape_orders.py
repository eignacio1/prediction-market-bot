"""W167.2 (H-PROPS-SHAPE-1): flat DEMO orders on player-prop rungs priced by the measured shape route (board_draws/prop_shapes.ROUTES).

DEMO ONLY, flat demo stake, kelly_fraction 0. Pre-registration: 12_EXPLORATORY/props_shape_orders/PREREG.md (committed before any
order). Demo-order authority is the ADR-0072 addendum (arm orders). Off unless PM_PROPS_SHAPE_FAMILIES names a stat.

Input rows are the board challenger's player-prop rows (board_draws/challenger.py, ``prop_shape*`` columns). A row is eligible only
when its (sport, stat) is in the switch, BOTH the row and today's table say the route is ``routed``, the shape priced it, and its
(sport, stat, band) is not a cell of EXP-NBAPROPS-002's kept leaves (that test's population is never touched).

Order rule: side is the side the shape price is above the row's mid; the demo book is read at submit (ADR-0072 placement, rest at
best bid) and the order goes only if shape P(side) - entry price > fee_k007(entry) (quant/money.py, ADR-0016).

Sealed by path: this book writes logs/props_shape_orders/orders.jsonl only. H-EXEC-4 reads logs/arm_orders/orders.jsonl and
EXP-NBAPROPS-002 reads logs/props_arm_orders/orders.jsonl; every line here also carries source = "props_shape_v1".
Production Kalshi or real funds: never.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from prediction_market_bot.board_draws import prop_shapes as PS
from prediction_market_bot.c4_risk_engine import arm_sizing as asz
from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.decision_trees import order_permit_io as opm
from prediction_market_bot.c5_execution import kill_switch_state as ksw
from prediction_market_bot.c5_execution.shadow_flat_stake import SHADOW_KILL_BAND, demo_host_ok
from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import props_arm_orders as pao
from prediction_market_bot.decision_trees import row_sizing as rs
from prediction_market_bot.pregame_shadow.bands import PREGAME_WINDOWS
from prediction_market_bot.quant.money import fee_k007

BOOK = "PROPS_SHAPE_ORDERS"
SOURCE = "props_shape_v1"
PREREG = "H-PROPS-SHAPE-1"
SWITCH_ENV = "PM_PROPS_SHAPE_FAMILIES"
KILL_BAND = SHADOW_KILL_BAND
ORDER_EVENT, WOULD_EVENT, SKIP_EVENT = ao.ORDER_EVENT, ao.WOULD_EVENT, ao.SKIP_EVENT
OFF, DRY, ON = pao.OFF, pao.DRY, pao.ON

# PREREG s3 (each derived there; no real-money constant is read)
FLAT_STAKE_USD = 1.00
EVENT_CAP_USD = 139.00
DAY_CAP_USD = 3616.00

BAND_MIN_LEAD_H = {b: lo for b, lo, _hi in PREGAME_WINDOWS}


def caps() -> asz.DemoBookCaps:
    return asz.DemoBookCaps("props_shape_prereg_s3", EVENT_CAP_USD, DAY_CAP_USD, DAY_CAP_USD)


def families(value: Optional[str] = None) -> frozenset:
    """{(sport, stat)} from 'nfl:REC,nfl:RECYDS,nhl:points' (the switch when ``value`` is None). Empty switch = empty set = off.
    A token that is not sport:stat is ignored (it enables nothing)."""
    raw = pol.switch_value(SWITCH_ENV) if value is None else value
    out = set()
    for tok in (raw or "").split(","):
        sport, sep, stat = tok.strip().partition(":")
        if sep and sport and stat:
            out.add((sport.lower(), stat))
    return frozenset(out)


def kept_cells(path: Path = pao.MAP_PATH) -> frozenset:
    """{(sport, stat lower-case, band)} of every EXP-NBAPROPS-002 kept leaf (its leaf id is 'NBA|NBA_PLAYER_<STAT>|<band>|..')."""
    kept, _sha = pao.kept_entries(path)
    out = set()
    for leaf, _split, _split_leaf in kept:
        parts = str(leaf).split("|")
        out.add((parts[0].lower(), parts[1].split("_PLAYER_")[-1].lower(), parts[2]))
    return frozenset(out)


def order_log_path() -> Path:
    return pol.log_path().parent / "props_shape_orders" / "orders.jsonl"


def _append(entry: dict, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    e = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "book": BOOK, "source": SOURCE, **entry}
    with open(path, "a") as fh:
        fh.write(json.dumps(e, sort_keys=True, default=str) + "\n")


def row_stat(row: dict) -> tuple:
    """(sport, stat) of a challenger player-prop row, or (None, None)."""
    leg = row.get("leg") or {}
    if leg.get("kind") != "player" or not leg.get("stat") or not row.get("sport"):
        return None, None
    return str(row["sport"]).lower(), str(leg["stat"])


def age_hours(row: dict, now: datetime) -> Optional[float]:
    try:
        t = datetime.fromisoformat(str(row.get("ts")).replace("Z", "+00:00"))
    except ValueError:
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    return (now - t).total_seconds() / 3600.0


def screen(row: dict, fams: frozenset, excluded: frozenset, now: datetime) -> Optional[str]:
    """The reasons that need no venue call: None when the row is an order candidate."""
    sport, stat = row_stat(row)
    if sport is None:
        return "not_a_player_prop_row"
    if (sport, stat) not in fams:
        return "family_not_enabled"
    if row.get("prop_shape_route") != "routed" or PS.route_for(sport, stat)["status"] != "routed":
        return "route_not_routed"
    if row.get("prop_shape_p") is None:
        return "shape_unpriced"
    if row.get("prop_shape_status") != "ok":  # a fallback or unsolved level is not the shape the route was measured on
        return "routed_shape_not_applied"
    band = row.get("band")
    if (sport, stat.lower(), band) in excluded:
        return "exp_nbaprops_002_cell"
    if band not in BAND_MIN_LEAD_H:
        return "outside_band"
    age = age_hours(row, now)
    # the row was built at least BAND_MIN_LEAD_H before tip, so an order younger than that is still pre-game
    if age is None or age < 0 or age >= BAND_MIN_LEAD_H[band]:
        return "row_too_old"
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    if not row.get("ticker") or not bid or not ask or ask <= bid:
        return "no_two_sided_row_quote"
    if row["prop_shape_p"] == (bid + ask) / 2:
        return "shape_equals_mid"
    return None


def edge(p_yes: float, side: str, entry: float) -> float:
    return (p_yes if side == "yes" else 1.0 - p_yes) - entry - fee_k007(entry)


def act(row: dict, client: Any, now: Optional[datetime] = None, log: Optional[Path] = None, fams: Optional[frozenset] = None,
        excluded: Optional[frozenset] = None, dry: bool = False, logrows: Optional[list] = None) -> Optional[dict]:
    """One challenger prop row -> at most one demo order. None when the switch is empty. Every outcome is logged."""
    fams = families() if fams is None else fams
    if not fams:
        return None
    m = DRY if dry else ON
    now = now or datetime.now(timezone.utc)
    path = log or order_log_path()
    excluded = kept_cells() if excluded is None else excluded
    sport, stat = row_stat(row)
    ticker = row.get("ticker")
    rid = f"{row.get('ts')}|{ticker}"
    day = now.strftime("%Y-%m-%d")
    key = f"{ticker}|{day}"
    base = {"row_id": rid, "ticker": ticker, "event_ticker": row.get("event"), "sport": sport, "stat": stat,
            "market_type": row.get("market_type"), "band": row.get("band"), "mode": m, "arm": "SHAPE", "order_key": key,
            "kelly_fraction": 0, "prereg": PREREG, "line": (row.get("leg") or {}).get("line"),
            "shape": row.get("prop_shape"), "shape_p": row.get("prop_shape_p"), "shape_status": row.get("prop_shape_status"),
            "shape_evidence": row.get("prop_shape_evidence"), "row_ts": row.get("ts")}

    def out(event, reason, **kw):
        r = {"event": event, "reason": reason, **base, **kw}
        _append(r, path)
        if event == WOULD_EVENT:
            logrows.append(r)
        return r

    if not demo_host_ok():
        return out(SKIP_EVENT, "production_host_refused")
    halted = ksw.halt_reason(band_name=KILL_BAND)
    if halted:
        return out(SKIP_EVENT, "kill_switch_halted", meta=halted)
    why = screen(row, fams, excluded, now)
    if why:
        return out(SKIP_EVENT, why)
    p = float(row["prop_shape_p"])
    mid = (float(row["yes_bid"]) + float(row["yes_ask"])) / 2.0
    side = "yes" if p > mid else "no"
    base["mid_yes"] = mid
    logrows = read_orders(path) if logrows is None else logrows
    if pao.already_ordered(key, logrows, m):
        return out(SKIP_EVENT, "already_ordered")
    base["adr0072_assignment"] = "treatment" if pol.assigned(rid) else "control"
    why = pol.listing_skip_reason(client, ticker)
    if why:
        return out(SKIP_EVENT, "listing:" + str(why))
    stake = FLAT_STAKE_USD
    try:  # layer-6 evidence only; the placed stake stays flat
        placed = [e for e in logrows if e.get("event") == ORDER_EVENT and e.get("ok")]
        base.update(rs.order_decision({**row, "market_ticker": ticker, "event_ticker": row.get("event"), "mid": mid},
                                      {"branch": "RIDE", "arm": "RIDE", "side": side}, side, stake, placed, now, caps()).as_row_fields())
    except Exception as e:  # noqa: BLE001 - sizing evidence never blocks the order path
        base["size_for_error"] = (type(e).__name__ + ":" + str(e))[:160]
    why = cap_reason(row.get("event") or ticker, stake, day, logrows)
    if why:
        return out(SKIP_EVENT, why, stake_usd=stake)
    why = pol.cash_skip_reason(client, stake)
    if why:
        return out(SKIP_EVENT, "cash:" + str(why), stake_usd=stake)
    dec = pol.decide(client, ticker, side, mid, rid)
    if dec.action != "SUBMIT":
        return out(SKIP_EVENT, "placement:" + str(dec.reason), meta=dec.meta, stake_usd=stake)
    price_yes = dec.mid_price
    entry = price_yes if side == "yes" else 1.0 - price_yes
    net = round(edge(p, side, entry), 6)
    priced = dict(side=side, stake_usd=stake, price_yes=price_yes, entry_price=entry, shape_net_edge=net, placement="rest_touch",
                  book_source=(dec.meta or {}).get("book_source", "production"))
    if net <= 0:
        return out(SKIP_EVENT, "shape_below_price_plus_fee", **priced)
    if m == DRY:
        return out(WOULD_EVENT, "dry_run_no_order", **priced)
    ok_permit, why_permit = opm.check("props_shape", {**base, "ticker": ticker, "side": side, "price_yes": price_yes, "stake_usd": stake}, now)  # W176.6: PM_ORDER_PERMIT, default off
    if not ok_permit:
        return out(SKIP_EVENT, "permit_none", permit_reason=why_permit, stake_usd=stake)
    order = client.submit_order(ticker=ticker, side=side, size_usd=stake, mid_price=price_yes, band=KILL_BAND,
                                client_order_id=str(uuid.uuid5(uuid.NAMESPACE_URL, f"props-shape-orders/{key}")))
    r = {"event": ORDER_EVENT, "ok": order.ok, "order_id": order.order_id, "error": order.error, **priced,
         **ao.submit_context(row, side, dec.meta, now), **base}
    if not order.ok:
        r["reason"] = "submit_rejected"
        r.update(pol.refusal_context(client, None))
    else:
        r["reason"] = "ok"
    _append(r, path)
    logrows.append({"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), **r})
    if order.ok and order.order_id:
        pol.schedule_cancel(client, order.order_id, rid, ticker)
    return r


def read_orders(path: Path) -> list:
    """The order and would-order lines of the log (streamed; skip lines are not kept)."""
    return [e for e in pao._stream(path) if e.get("event") in (ORDER_EVENT, WOULD_EVENT)]


def cap_reason(event: str, stake: float, day: str, log: list) -> Optional[str]:
    today = [e for e in log if e.get("event") == ORDER_EVENT and e.get("ok") and str(e.get("ts", "")).startswith(day)]
    if sum(float(e.get("stake_usd") or 0) for e in today if e.get("event_ticker") == event) + stake > EVENT_CAP_USD + 1e-9:
        return "demo_book_event_cap"
    if sum(float(e.get("stake_usd") or 0) for e in today) + stake > DAY_CAP_USD + 1e-9:
        return "demo_book_day_cap"
    return None
