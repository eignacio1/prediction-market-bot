"""W131.3 / B-136: the COMPLETE fill join - E1 / E2 / E3 per book from every post-epoch demo arm order.

Why it exists: state_of_the_bot looked fills up one order at a time under a time budget, so it reported NBA 41 of 1,686 placed looked
up, NFL 3 of 18, NHL 0 of 316. This module pages GET /portfolio/fills and GET /portfolio/settlements to the end ONCE each, keeps only
the rows that belong to a placed order, and joins them to every post-epoch placed order by order_id. It REUSES placement.join
(records / fee_of_fill / fill_price_on / fill_count) and placement.fill_model.family_of - no third puller, no new fee code.

Read-only: demo GETs only, nothing is submitted, cancelled or written. Memory is bounded: pages are streamed and every row that is
not ours is dropped as it arrives (the account holds far more fills than the arm book places).

Unresolved is not unfilled. The venue keeps fills for a limited horizon. An order placed BEFORE the oldest fill the venue still
returns cannot be shown filled or unfilled, so it is counted `unresolved` and left out of every rate. An order placed at or after
that horizon with no fill row is unfilled (it was cancelled after its rest window).

Fee: the fill's own reported fee when the API returns one (fee_cost_dollars / fee_cost), else the exact schedule fee for the fill's
own maker / taker flag - quant.money.fee, the W92.2 July-2026 Kalshi schedule (round-up of M * coef * C * P * (1-P) to a centicent,
multipliers in quant/kalshi_fees.json). Both come through placement.join.fee_of_fill.

No verdict: no frozen test reads this. It is the measurement.
"""
from __future__ import annotations

import math
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, Iterable, List, Optional, Tuple

from prediction_market_bot import io_jsonl
from prediction_market_bot.c5_execution.placement import join as pj
from prediction_market_bot.c5_execution.placement.fill_model import family_of
from prediction_market_bot.timeparse import parse_ts

EPOCH = pj.EPOCH
HORIZON_MARGIN = timedelta(minutes=1)  # clock skew between the bot's order ts and the venue's fill ts
SLIM_ORDER_KEYS = ("event", "ok", "order_id", "ts", "arm", "sport", "leaf_id", "ticker", "side", "entry_price", "price_yes",
                   "stake_usd", "placement", "hours_to_start")
FILL_KEYS = ("order_id", "created_time", "yes_price_dollars", "no_price_dollars", "yes_price", "no_price", "count_fp", "count",
             "is_taker", "fee_cost_dollars", "fee_cost", "ticker")
SETTLEMENT_KEYS = ("ticker", "market_result", "settled_time", "yes_count", "no_count", "revenue")


# ---------------------------------------------------------------- orders

def ordered_contracts(row: dict) -> Optional[int]:
    """Contracts the order asked for, by the client's own sizing rule (KalshiMarketClient.submit_order): own-side price in whole
    cents, contracts = max(1, floor(stake_usd / price)). None when stake or YES price was not logged."""
    try:
        stake, py = float(row["stake_usd"]), float(row["price_yes"])
    except (KeyError, TypeError, ValueError):
        return None
    own = py if row.get("side") == "yes" else 1.0 - py
    cents = max(1, min(99, round(own * 100)))
    return max(1, math.floor(stake / (cents / 100.0)))


def load_placed(path, epoch: datetime = EPOCH) -> Tuple[List[dict], dict]:
    """Stream the arm-order log once: the placed (ok, order_id) arm orders at or after ``epoch``, slimmed to the keys the join reads.
    Returns (orders, {"rows": lines read, "placed_pre_epoch": placed orders before the epoch (not joined, said so)})."""
    import json
    out: List[dict] = []
    seen = pre = 0
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict) or r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id"):
                continue
            seen += 1
            t = parse_ts(r.get("ts"))
            if t is None or t < epoch:
                pre += 1
                continue
            o = {k: r.get(k) for k in SLIM_ORDER_KEYS if k in r}
            o["ordered"] = ordered_contracts(r)
            life = pj.lifetime_of(r)  # GG-2061: the order's own lifetime, as one scalar (a 60 s rest order carries none)
            if life is not None:
                o["lifetime_s"] = life
            out.append(o)
    return out, {"placed_total": seen, "placed_pre_epoch": pre}


# ---------------------------------------------------------------- venue pulls (streamed)

def _page(get: Callable, path: str, key: str, cursor: Optional[str], tries: int = 3):
    params: Dict[str, Any] = {"limit": 1000}
    if cursor:
        params["cursor"] = cursor
    for i in range(tries):
        ok, data = get(path, params=params, authenticated=True)
        if ok and isinstance(data, dict):
            return data.get(key) or [], data.get("cursor"), None
        time.sleep(1.0 * (i + 1))
    return [], None, str(data)[:200]


def pull_fills(get: Callable, mine: set, sleep: float = 0.15) -> dict:
    """Page /portfolio/fills to the end. Keeps only fills whose order_id is in ``mine``; tracks the OLDEST and newest fill the venue
    returns (all fills, ours or not) - the horizon. complete=False when a page failed after retries (every no-fill is then unresolved)."""
    keep: List[dict] = []
    n = pages = 0
    oldest = newest = None
    cursor, err = None, None
    while True:
        batch, cursor, err = _page(get, "/portfolio/fills", "fills", cursor)
        if err:
            break
        pages += 1
        for f in batch:
            n += 1
            t = parse_ts(f.get("created_time"))
            if t is not None:
                oldest = t if oldest is None or t < oldest else oldest
                newest = t if newest is None or t > newest else newest
            if str(f.get("order_id")) in mine:
                keep.append({k: f.get(k) for k in FILL_KEYS if k in f})
        if not cursor or not batch:
            break
        time.sleep(sleep)
    return {"fills": keep, "n_total": n, "pages": pages, "oldest": oldest, "newest": newest, "complete": err is None, "error": err}


def pull_settlements(get: Callable, tickers: set, sleep: float = 0.15) -> dict:
    """Page /portfolio/settlements to the end, keeping only our tickers (one row per ticker)."""
    keep: Dict[str, dict] = {}
    n = pages = 0
    oldest = None
    cursor, err = None, None
    while True:
        batch, cursor, err = _page(get, "/portfolio/settlements", "settlements", cursor)
        if err:
            break
        pages += 1
        for s in batch:
            n += 1
            t = parse_ts(s.get("settled_time"))
            if t is not None:
                oldest = t if oldest is None or t < oldest else oldest
            if s.get("ticker") in tickers:
                keep[s["ticker"]] = {k: s.get(k) for k in SETTLEMENT_KEYS if k in s}
        if not cursor or not batch:
            break
        time.sleep(sleep)
    return {"by_ticker": keep, "n_total": n, "pages": pages, "oldest": oldest, "complete": err is None, "error": err}


MARKET_GET_BUDGET_S = 300.0  # wall-clock cap on the per-ticker fallback GETs; a ticker past it is a counted lookup_failed, never a guess


def make_market_of(get: Callable, settlements: Dict[str, dict], stats: dict,
                   budget_s: float = MARKET_GET_BUDGET_S) -> Callable[[str], Optional[dict]]:
    """ticker -> {"result", "status"} from the settlements pull when it has the ticker, else one cached GET /markets/{ticker}
    (a ticker the account never held settles nowhere in /portfolio/settlements, but the non-fill counterfactual needs its result)."""
    cache: Dict[str, Optional[dict]] = {}
    t0 = time.monotonic()

    def market_of(tk: str) -> Optional[dict]:
        if tk in cache:
            return cache[tk]
        s = settlements.get(tk)
        res = str((s or {}).get("market_result") or "").lower()
        if res in ("yes", "no"):
            cache[tk] = {"result": res, "status": "settled"}
            stats["from_settlements"] += 1
            return cache[tk]
        got = None
        if time.monotonic() - t0 > budget_s:
            stats["market_budget_exhausted"] = stats.get("market_budget_exhausted", 0) + 1
            cache[tk] = None
            return None
        for _ in range(2):
            stats["market_gets"] += 1
            ok, d = get(f"/markets/{tk}")
            if ok and isinstance(d, dict):
                got = d.get("market", d) or {}
                break
        if got is None:
            stats["market_get_failed"] += 1
        cache[tk] = got
        return got
    return market_of


# ---------------------------------------------------------------- the join + the tables

def join_orders(orders: List[dict], fills: dict, market_of: Callable, now: datetime) -> List[dict]:
    """placement.join.records over every placed order, then the horizon rule: a record with no fill row whose order was placed
    before the oldest fill the venue still returns (or whose fills pull was incomplete) is UNRESOLVED (filled None), never unfilled."""
    rows = [{**o, "event": "arm_order"} for o in orders]
    recs = pj.records(rows, fills["fills"] if fills["complete"] or fills["fills"] else None, market_of, None, now)
    by_id = {str(o["order_id"]): o for o in orders}
    oldest = fills.get("oldest")
    for r in recs:
        o = by_id.get(str(r["order_id"]), {})
        r["ordered"] = o.get("ordered")
        r["unresolved"] = False
        if r["filled"] is None:  # no fill answer at all (pull failed, or placed inside the rest window): never counted unfilled
            r["unresolved"] = True
        elif r["filled"] is False:
            t = parse_ts(r["ts"])
            if (not fills["complete"]) or oldest is None or t is None or t < oldest - HORIZON_MARGIN:
                r["filled"] = None
                r["unresolved"] = True
    return recs


def _blank() -> dict:
    return {"placed": 0, "unresolved": 0, "filled": 0, "full": 0, "partial": 0, "contracts": 0.0, "settled": 0, "pending": 0,
            "gross": 0.0, "net": 0.0, "k_settled": 0.0, "k_net": 0.0, "fee_unknown": 0, "lookup_failed": 0,
            "won_f": [], "won_n": []}


def _add(c: dict, r: dict) -> None:
    c["placed"] += 1
    if r["unresolved"]:
        c["unresolved"] += 1
        return
    if r["outcome"] == "lookup_failed":
        c["lookup_failed"] += 1
    if r["filled"]:
        c["filled"] += 1
        k = float(r["contracts"])
        c["contracts"] += k
        o = r.get("ordered")
        c["full" if (o is None or k + 1e-9 >= o) else "partial"] += 1
        if r["won"] is None:
            c["pending"] += 1
            return
        w = 1.0 if r["won"] else 0.0
        c["settled"] += 1
        c["won_f"].append(w)
        c["k_settled"] += k
        c["gross"] += k * (w - r["fill_price"])
        if r["fee_per_contract"] is None:
            c["fee_unknown"] += 1
        else:
            c["k_net"] += k
            c["net"] += k * (w - r["fill_price"] - r["fee_per_contract"])
    elif r["filled"] is False and r["won"] is not None:
        c["won_n"].append(1.0 if r["won"] else 0.0)


def _fin(c: dict) -> dict:
    def m(v):
        return round(sum(v) / len(v), 4) if v else None
    known = c["placed"] - c["unresolved"]
    return {"placed": c["placed"], "unresolved": c["unresolved"], "filled": c["filled"], "filled_full": c["full"],
            "filled_partial": c["partial"], "fill_rate": round(c["filled"] / known, 4) if known else None, "fill_rate_n": known,
            "contracts_filled": round(c["contracts"], 2), "settled": c["settled"], "pending": c["pending"],
            "E2_before_fees": round(c["gross"] / c["k_settled"], 4) if c["k_settled"] else None,
            "E2_after_fees": round(c["net"] / c["k_net"], 4) if c["k_net"] else None, "E2_contracts": round(c["k_settled"], 2),
            "E3_win_fills": m(c["won_f"]), "E3_n_fills": len(c["won_f"]),
            "E3_win_nonfills": m(c["won_n"]), "E3_n_nonfills": len(c["won_n"]),
            "fee_unknown": c["fee_unknown"], "lookup_failed": c["lookup_failed"]}


def tables(recs: Iterable[dict]) -> dict:
    """Per book (sport x family x arm x side) and per sport / all totals. E2 is per filled CONTRACT (contract-weighted), before and
    after fees; E3 is the win rate of filled orders against the SAME book's non-filled orders at settlement (the side it would have
    bought). n is carried on every number.
    W152.4 (GG-2064): an earned-leaf taker order is NEVER in a book, a sport or ALL (it crosses to the far touch and is expected to
    fill: pooled, it would move the resting RIDE book's fill rate, E2 and E3). It is its own row per (sport, family), under
    ``earned_leaf_taker``, present only when such an order exists, so a log without one prints exactly what it printed before."""
    books: Dict[Tuple[str, str, str, str], dict] = defaultdict(_blank)
    sports: Dict[str, dict] = defaultdict(_blank)
    takers: Dict[Tuple[str, str], dict] = defaultdict(_blank)
    allc = _blank()
    for r in recs:
        sp = str(r.get("sport") or "?").upper()
        if pj.is_taker(r):
            _add(takers[(sp, family_of(r.get("series")))], r)
            continue
        key = (sp, family_of(r.get("series")), str(r.get("arm")), str(r.get("side")))
        _add(books[key], r)
        _add(sports[sp], r)
        _add(allc, r)
    rows = [{"sport": k[0], "family": k[1], "arm": k[2], "side": k[3], **_fin(v)} for k, v in books.items()]
    rows.sort(key=lambda x: (-x["placed"], x["sport"], x["family"], x["arm"], x["side"]))
    out = {"books": rows, "sports": {s: _fin(v) for s, v in sorted(sports.items())}, "all": _fin(allc)}
    if takers:
        out["earned_leaf_taker"] = [{"label": pj.taker_label(k[0], k[1]), "sport": k[0], "family": k[1], **_fin(v)}
                                    for k, v in sorted(takers.items(), key=lambda kv: (-kv[1]["placed"], kv[0]))]
    return out


def horizon_report(fills: dict, setts: dict, orders: List[dict]) -> dict:
    """What the venue still returns, and how many placed orders that leaves unresolvable."""
    def iso(t):
        return t.strftime("%Y-%m-%dT%H:%M:%SZ") if t else None
    oldest = fills.get("oldest")
    unres = sum(1 for o in orders if oldest is None or (parse_ts(o["ts"]) or EPOCH) < oldest - HORIZON_MARGIN)
    return {"fills_pulled": fills["n_total"], "fills_pages": fills["pages"], "fills_complete": fills["complete"], "fills_error": fills.get("error"),
            "oldest_fill": iso(oldest), "newest_fill": iso(fills.get("newest")),
            "oldest_fill_newer_than_epoch": bool(oldest and oldest > EPOCH + HORIZON_MARGIN),
            "settlements_pulled": setts["n_total"], "settlements_pages": setts["pages"], "settlements_complete": setts["complete"],
            "settlements_error": setts.get("error"), "oldest_settlement": iso(setts.get("oldest")),
            "orders_before_fill_horizon": unres, "orders_joined": len(orders)}


def run(orders: List[dict], get: Callable, now: Optional[datetime] = None) -> dict:
    """The whole read: two pulls, the join, the tables. ``get`` is KalshiMarketClient._get (demo, authenticated)."""
    now = now or datetime.now(timezone.utc)
    mine = {str(o["order_id"]) for o in orders}
    fills = pull_fills(get, mine)
    setts = pull_settlements(get, {o["ticker"] for o in orders if o.get("ticker")})
    stats = {"from_settlements": 0, "market_gets": 0, "market_get_failed": 0}
    recs = join_orders(orders, fills, make_market_of(get, setts["by_ticker"], stats), now)
    out = {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "epoch": EPOCH.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "horizon": horizon_report(fills, setts, orders), "market_lookups": stats, **tables(recs)}
    out["records"] = recs
    return out


def fills_for_from(recs: List[dict]) -> Callable[[str, Optional[str]], Optional[dict]]:
    """An order-level answer for D6 layer 7 (d6_layers' ``fills_for``), taken from the join - no per-order GETs. None = unresolved."""
    ans = {str(r["order_id"]): ({"fills": r["contracts"] if r["filled"] else 0.0, "status": "joined"} if r["filled"] is not None else None)
           for r in recs}
    return lambda oid, tk: ans.get(str(oid))
