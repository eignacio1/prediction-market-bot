"""W175.4: a resting YES bid on cheap anytime scorers (NHL goal 1+, NFL touchdown 1+), and the real-market twin of each bid.

DEMO ONLY, $1 a contract, kelly_fraction 0, challenger. SPEC: 12_EXPLORATORY/scorer_rest/SPEC.md. Off unless PM_SCORER_REST is on.

Rule (fixed): mid 3c to 20c, bid plus 1c (the bid itself when the spread is 1c), posted once 6 h before the official start, cancelled
before the start, one order per contract. Price comes from the production book; the order goes to the demo host. These orders rest
for hours, unlike ADR-0072 orders (60 s), so they keep their own log, logs/scorer_rest/orders.jsonl, and cancel themselves.

The test's measure is the twin (public prints of the real exchange: would the same bid have filled, best and worst place in line),
not the demo fill. Production Kalshi orders or real funds: never.
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Iterable, Optional

from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.c5_execution import kill_switch_state as ksw
from prediction_market_bot.c5_execution.shadow_flat_stake import SHADOW_KILL_BAND, demo_host_ok
from prediction_market_bot.decision_trees import order_permit_io as opm
from prediction_market_bot.quant.money import fee_rate

BOOK = "SCORER_REST"
SOURCE = "scorer_rest_v1"
SWITCH_ENV = "PM_SCORER_REST"
KILL_BAND = SHADOW_KILL_BAND
PUBLIC_BASE = "https://api.elections.kalshi.com/trade-api/v2"
ORDER_EVENT, WOULD_EVENT, SKIP_EVENT = "scorer_rest_order", "scorer_rest_would", "scorer_rest_skip"
INTENT_EVENT, CANCEL_EVENT, TWIN_EVENT = "scorer_rest_intent", "scorer_rest_cancel", "scorer_rest_twin"
DECISIONS = (ORDER_EVENT, WOULD_EVENT, SKIP_EVENT)
# A contract is decided once. These reasons can clear on a later run, so they do not close it; each is logged once per contract.
RETRY = ("too_early", "no_start_time", "kill_switch_halted", "production_host_refused", "order_list_unknown",
         "demo_book_unreadable", "listing:demo_listing_unknown")
OFF, DRY, ON = "off", "dry", "on"

SERIES = {"KXNHLGOAL": "nhl", "KXNFLANYTD": "nfl", "KXNFLTD": "nfl"}
MID_LO, MID_HI, TICK, EPS = 0.03, 0.20, 0.01, 1e-9
STAKE_USD = 1.00
POST_LEAD_S = 6 * 3600
POST_SLACK_S = 15 * 60      # post when start - now is in (6 h - 15 min, 6 h]; the cron runs every 5 min
CANCEL_LEAD_S = 5 * 60      # the rule: nothing rests closer to the start than this
CANCEL_FROM_S = 10 * 60     # so a 5-minute cron starts cancelling here
# Demo-book caps at $1 a contract, sized to the slate and not to any real-money limit: the replay found at most 9 eligible of 10
# probed players a game, so 25 covers a whole card; 16 NFL or 16 NHL games at 12 eligible each is under 200 orders a day.
EVENT_CAP_USD = 25.00
DAY_CAP_USD = 400.00


# ---------- shared by the replay, the stream and the twin ----------

def price_rule(bid: float, ask: float) -> Optional[tuple]:
    """(limit price, joined_the_bid) for a two-sided quote with mid in 3c..20c, else None."""
    if not (bid and ask and 0 < bid < ask < 1) or not MID_LO - EPS <= (bid + ask) / 2 <= MID_HI + EPS:
        return None
    joined = ask - bid <= TICK + EPS
    return round(bid if joined else bid + TICK, 4), joined


def is_scorer_market(series: str, market: dict) -> bool:
    """The anytime 1+ rung of a player (no 'no touchdown' or defense rows)."""
    name = str(market.get("yes_sub_title") or "").lower()
    if any(w in name for w in ("no touchdown", "defense", "d/st", "special teams")):
        return False
    return series == "KXNFLANYTD" or market.get("floor_strike") == 0.5


def cents(block: Optional[dict]) -> Optional[float]:
    v = (block or {}).get("close_dollars", (block or {}).get("close"))
    return None if v in (None, "") else float(v)


def quote_at(candles: list, t: float) -> Optional[tuple]:
    """(bid, ask) of the last candle [ts, bid, ask] at or before t, if it is at most 1 h old and two-sided."""
    best = None
    for c in candles:
        if c[0] > t:
            break
        best = c
    if best is None or t - best[0] > 3600 or best[1] is None or best[2] is None or not 0 < best[1] < best[2] < 1:
        return None
    return best[1], best[2]


def epoch(s: str) -> float:
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s).timestamp()


def parse_prints(payload: dict) -> list:
    """[[ts, yes price, taker side, contracts]] of a trades page."""
    return [[epoch(t["created_time"]), float(t.get("yes_price_dollars") or t.get("yes_price")), t.get("taker_side"),
             float(t.get("count_fp") or t.get("count") or 0)] for t in payload.get("trades") or []]


def replay(prints: Iterable, price: float, t0: float, t1: float) -> dict:
    """Would a resting YES bid at ``price`` have filled between t0 and t1? Only a NO taker can hit it.
    best = first in line (a print at our price or below); worst = last in line (a print strictly below)."""
    out = {k: {"filled": False, "t": None, "volume": 0.0} for k in ("best", "worst")}
    for ts, p, taker, size in sorted(prints):
        if not t0 <= ts <= t1 or taker != "no":
            continue
        for k, hit in (("best", p <= price + EPS), ("worst", p < price - EPS)):
            if hit:
                f = out[k]
                f["filled"], f["volume"] = True, f["volume"] + size
                f["t"] = ts if f["t"] is None else f["t"]
    return out


class PublicClient:
    """Unauthenticated production reads (market data only; it has no way to send an order)."""

    def __init__(self, gap: float = 0.2):
        self.gap, self.last, self.slow_until = gap, 0.0, 0.0

    def get(self, path: str, params: Optional[dict] = None) -> Optional[dict]:
        url = PUBLIC_BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
        for a in range(6):
            gap = self.gap * (3 if time.time() < self.slow_until else 1)
            time.sleep(max(0.0, self.last + gap - time.time()))
            self.last = time.time()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                if e.code == 429:
                    self.slow_until = time.time() + 60
                elif e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError, ValueError):
                pass
            time.sleep(1 + 2 * a)
        raise RuntimeError("gave up on " + path)


# ---------- log ----------

def switch_on() -> bool:
    return str(pol.switch_value(SWITCH_ENV) or "").strip().lower() in ("1", "on", "true")


def order_log_path() -> Path:
    return pol.log_path().parent / "scorer_rest" / "orders.jsonl"


def twin_log_path(order_log: Path) -> Path:
    return order_log.with_name("twin.jsonl")


def append(entry: dict, path: Path, now: datetime) -> dict:
    path.parent.mkdir(parents=True, exist_ok=True)
    e = {"ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "book": BOOK, "source": SOURCE, "kelly_fraction": 0, **entry}
    with open(path, "a") as fh:
        fh.write(json.dumps(e, sort_keys=True, default=str) + "\n")
    return e


def read_log(path: Path) -> list:
    out = []
    try:
        with open(path) as fh:
            for line in fh:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    continue
    except OSError:
        pass
    return out


def client_order_id(ticker: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"scorer-rest/{ticker}"))


# ---------- slate ----------

def iso(t: datetime) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def starts(public: Any, now: datetime, horizon_h: float = 30.0) -> dict:
    """{'KXNHL|26DEC22NJNYR': official start epoch} from /milestones. Market occurrence_datetime is about game END: not used."""
    out, cur = {}, ""
    while True:
        d = public.get("/milestones", {"minimum_start_date": iso(now), "maximum_start_date": iso(now + timedelta(hours=horizon_h)),
                                       "limit": 500, **({"cursor": cur} if cur else {})}) or {}
        for m in d.get("milestones") or []:
            for e in (m.get("related_event_tickers") or []) + (m.get("primary_event_tickers") or []):
                if "-" in e and e[:5] in ("KXNHL", "KXNFL"):
                    out[event_key(e)] = epoch(m["start_date"])
        cur = d.get("cursor") or ""
        if not cur or not d.get("milestones"):
            return out


def event_key(event_ticker: str) -> str:
    return event_ticker[:5] + "|" + event_ticker.split("-")[1]


def open_markets(public: Any) -> list:
    keep = ("ticker", "event_ticker", "floor_strike", "yes_sub_title", "yes_bid_dollars", "yes_ask_dollars")
    out = []
    for series in SERIES:
        cur = ""
        while True:
            d = public.get("/markets", {"series_ticker": series, "status": "open", "limit": 1000,
                                        **({"cursor": cur} if cur else {})}) or {}
            out += [{k: m.get(k) for k in keep} for m in d.get("markets") or []]
            cur = d.get("cursor") or ""
            if not cur or not d.get("markets"):
                break
    return out


def in_post_window(start: float, now: datetime) -> bool:
    return POST_LEAD_S - POST_SLACK_S < start - now.timestamp() <= POST_LEAD_S


# ---------- one contract ----------

def orders_on(client: Any, ticker: str) -> Optional[int]:
    """How many orders (any stream, any status) the demo account already has on a ticker; None = could not read."""
    ok, data = client._get("/portfolio/orders", {"ticker": ticker, "limit": 100}, authenticated=True)
    return len(data.get("orders") or []) if ok else None


def cap_reason(event: str, day: str, log: list, mode: str) -> Optional[str]:
    kind = ORDER_EVENT if mode == ON else WOULD_EVENT
    today = [e for e in log if e.get("event") == kind and e.get("ok", True) and str(e.get("ts", "")).startswith(day)]
    if sum(e.get("event_ticker") == event for e in today) * STAKE_USD + STAKE_USD > EVENT_CAP_USD + EPS:
        return "demo_book_event_cap"
    if len(today) * STAKE_USD + STAKE_USD > DAY_CAP_USD + EPS:
        return "demo_book_day_cap"
    return None


def act(market: dict, start: Optional[float], client: Any, now: datetime, log: Path, rows: list, mode: str) -> Optional[dict]:
    """One contract -> one logged decision. ``rows`` is the log already read; it is appended to. None = nothing new to say.
    ``twin`` on a line means the price rule passed, so the real-market replay scores it whether or not demo took the order."""
    ticker, event = market.get("ticker"), market.get("event_ticker")
    mine = [r for r in rows if r.get("ticker") == ticker and r.get("mode") == mode and r.get("event") in DECISIONS + (INTENT_EVENT,)]
    if any(r.get("reason") not in RETRY for r in mine):
        return None
    series = str(ticker).split("-")[0]
    base = {"ticker": ticker, "event_ticker": event, "series": series, "sport": SERIES.get(series), "mode": mode,
            "start": start, "stake_usd": STAKE_USD, "twin": False}

    def out(ev: str, reason: str, **kw) -> Optional[dict]:
        if any(r.get("reason") == reason for r in mine):
            return None
        r = append({"event": ev, "reason": reason, **base, **kw}, log, now)
        rows.append(r)
        return r

    if not demo_host_ok():
        return out(SKIP_EVENT, "production_host_refused")
    halted = ksw.halt_reason(band_name=KILL_BAND)
    if halted:
        return out(SKIP_EVENT, "kill_switch_halted", meta=halted)
    if series not in SERIES or not is_scorer_market(series, market):
        return out(SKIP_EVENT, "not_a_scorer_1plus")
    if start is None:
        return out(SKIP_EVENT, "no_start_time")
    if not in_post_window(start, now):
        return out(SKIP_EVENT, "too_early" if start - now.timestamp() > POST_LEAD_S else "missed_post_window")
    try:
        bid, ask = float(market.get("yes_bid_dollars") or 0), float(market.get("yes_ask_dollars") or 0)
    except (TypeError, ValueError):
        bid = ask = 0.0
    if not (0 < bid < ask < 1):
        return out(SKIP_EVENT, "no_two_sided_quote", bid=bid, ask=ask)
    rule = price_rule(bid, ask)
    if rule is None:
        return out(SKIP_EVENT, "mid_outside_3c_20c", bid=bid, ask=ask)
    price, joined = rule
    base.update(bid=bid, ask=ask, price=price, joined=joined, twin=True, post_ts=now.timestamp())
    why = cap_reason(event, now.strftime("%Y-%m-%d"), rows, mode)
    if why:
        return out(SKIP_EVENT, why)
    if client is not None:  # a dry run without a demo key still logs the price decision
        n = orders_on(client, ticker)
        if n is None:
            return out(SKIP_EVENT, "order_list_unknown")
        if n:
            return out(SKIP_EVENT, "other_order_on_contract", orders=n)
        why = pol.listing_skip_reason(client, ticker)
        if why:
            return out(SKIP_EVENT, "listing:" + str(why))
        why = pol.cash_skip_reason(client, STAKE_USD)
        if why:
            return out(SKIP_EVENT, "cash:" + str(why))
        ok, book = client.get_demo_market_book(ticker)
        if not ok:
            return out(SKIP_EVENT, "demo_book_unreadable")
        if 0 < float(book.get("yes_ask") or 0) <= price + EPS:  # it would take, not rest
            return out(SKIP_EVENT, "would_cross_demo", demo_ask=book.get("yes_ask"))
    if mode != ON:
        return out(WOULD_EVENT, "dry_run_no_order", demo_checked=client is not None)
    send, permit_why = opm.check("scorer_rest", {**base, "ticker": ticker, "side": "yes", "price_yes": price, "stake_usd": STAKE_USD}, now)  # W176.6: PM_ORDER_PERMIT, default off
    if not send:
        return out(SKIP_EVENT, "permit_none", permit_reason=permit_why)
    cid = client_order_id(ticker)
    rows.append(append({"event": INTENT_EVENT, "client_order_id": cid, **base}, log, now))  # before the submit, for a restart
    order = client.submit_order(ticker=ticker, side="yes", size_usd=STAKE_USD, mid_price=price, client_order_id=cid, band=KILL_BAND,
                                expiration_time=int(start - CANCEL_LEAD_S))  # the venue drops it if no run cancels it
    return out(ORDER_EVENT, "ok" if order.ok else "submit_rejected", ok=order.ok, order_id=order.order_id, error=order.error,
               contracts=order.contracts, client_order_id=cid)


# ---------- cancel and restart ----------

def open_orders(rows: list) -> list:
    """Accepted orders with no successful cancel line yet."""
    done = {r.get("order_id") for r in rows if r.get("event") == CANCEL_EVENT and r.get("ok")}
    return [r for r in rows if r.get("event") == ORDER_EVENT and r.get("ok") and r.get("order_id") not in done]


def _cancel(client: Any, order_id: str, ticker: str, why: str, log: Path, rows: list, now: datetime) -> dict:
    filled = status = None
    ok_get, data = client.get_order(order_id)
    if ok_get:
        o = data.get("order", data)
        filled, status = o.get("fill_count_fp", o.get("fill_count")), o.get("status")
    ok, resp = client.cancel_order(order_id, market_ticker=ticker)
    gone = not ok and ((resp or {}).get("error") == "HTTP 404" or status in ("canceled", "executed"))  # nothing left to cancel
    r = append({"event": CANCEL_EVENT, "order_id": order_id, "ticker": ticker, "reason": why, "ok": bool(ok or gone),
                "gone": gone, "demo_filled_before_cancel": filled, "error": None if ok or gone else (resp or {}).get("error")},
               log, now)
    rows.append(r)
    return r


def cancel_pass(client: Any, log: Path, rows: list, now: datetime, everything: Optional[str] = None) -> list:
    """Cancel what is due (all of it when ``everything`` names a reason), then any resting order of ours the log never recorded
    (a process that died between submit and log). A failed cancel stays open and is retried by the next run."""
    out = []
    for r in open_orders(rows):
        why = everything or ("start_near" if r.get("start") is None or now.timestamp() >= r["start"] - CANCEL_FROM_S else None)
        if why:
            out.append(_cancel(client, r["order_id"], r["ticker"], why, log, rows, now))
    mine = {r.get("client_order_id"): r for r in rows if r.get("event") == INTENT_EVENT}
    logged = {r.get("order_id") for r in rows if r.get("event") in (ORDER_EVENT, CANCEL_EVENT)}
    if not set(mine) - {r.get("client_order_id") for r in rows if r.get("event") == ORDER_EVENT}:
        return out
    ok, data = client._get("/portfolio/orders", {"status": "resting", "limit": 1000}, authenticated=True)
    for o in (data.get("orders") or []) if ok else []:
        if o.get("client_order_id") in mine and o.get("order_id") not in logged:
            out.append(_cancel(client, o["order_id"], mine[o["client_order_id"]]["ticker"], "orphan_after_restart", log, rows, now))
    return out


# ---------- the real-market twin ----------

def twin_pass(public: Any, log: Path, now: datetime, out_path: Optional[Path] = None) -> dict:
    """For each logged decision with ``twin`` whose game is settled: would the same bid on the real exchange have filled?"""
    out_path = out_path or twin_log_path(log)
    done = {r.get("ticker") for r in read_log(out_path)}
    summ = {"written": 0, "waiting_on_settlement": 0}
    latest = {r["ticker"]: r for r in read_log(log) if r.get("event") in DECISIONS and r.get("twin") and r.get("mode") == ON}
    for r in latest.values():
        if r["ticker"] in done:
            continue
        if now.timestamp() < r["start"]:
            continue
        m = (public.get(f"/markets/{r['ticker']}") or public.get(f"/historical/markets/{r['ticker']}") or {}).get("market") or {}
        settle = m.get("settlement_value_dollars")
        if settle in (None, ""):
            settle = {"yes": 1, "no": 0}.get(m.get("result"))
        if settle in (None, ""):
            summ["waiting_on_settlement"] += 1
            continue
        lo, hi = r["post_ts"], r["start"] - CANCEL_LEAD_S
        prints = []
        for path in ("/markets/trades", "/historical/trades"):
            cur = ""
            for _ in range(20):
                d = public.get(path, {"ticker": r["ticker"], "min_ts": int(lo), "max_ts": int(hi), "limit": 1000,
                                      **({"cursor": cur} if cur else {})}) or {}
                got = parse_prints(d)
                prints += got
                cur = d.get("cursor") or ""
                if not got or not cur:
                    break
            if prints:
                break
        fills = replay(prints, r["price"], lo, hi)
        net = float(settle) - r["price"] - fee_rate(r["series"], r["price"], side="maker", at=now)
        append({"event": TWIN_EVENT, "ticker": r["ticker"], "event_ticker": r["event_ticker"], "sport": r["sport"],
                "price": r["price"], "joined": r["joined"], "settle": float(settle), "net_if_filled": net,
                "best_filled": fills["best"]["filled"], "worst_filled": fills["worst"]["filled"],
                "best_volume": fills["best"]["volume"], "worst_volume": fills["worst"]["volume"],
                "demo_order": r.get("event") == ORDER_EVENT, "game_start": r["start"]}, out_path, now)
        summ["written"] += 1
    return summ
