"""W133.2: WHY demo arm orders do not fill - per book (sport x family x arm x side), from what the ledgers hold. READ-ONLY.

Built on the complete fill join (fill_join.py). For every post-epoch placed order it adds, from the order row's ``book_at_submit``:
limit price vs the own-side touch (offset in ticks; 0 = resting at the touch), queue ahead (``own_touch_size`` contracts) against
the contracts ordered, spread; from ``logs/demo_fill_policy.jsonl``: the actual rest time (cancel_ok ts - order ts); from the venue
fill row: fill latency. For a bounded sample of UNFILLED orders per book it asks the venue for the public trades in the order's
life and just after it, to see whether the market traded at / through the limit.

Every unfilled sampled order gets exactly one cause (first match):
  placement  limit strictly worse than the own-side touch (offset > 0 ticks: behind the best bid) - no queue position at all
  queue      trades printed AT the limit during the life but none through it: flow was there, the queue ahead absorbed it
  through    trades printed strictly THROUGH the limit during the life yet no fill: a logging / venue-side anomaly, reported not hidden
  lifetime   no trade at/through in the life, but one at/through within EXTENSION_S after the cancel: a longer life would have had flow
  market     no trade at or through the limit in the life or the extension: no flow at that price
Not logged (said so, GG-2018): the market trades themselves (fetched here from the public trades endpoint, best effort, and counted when
they fail), queue position at the venue, and ``book_at_submit`` on orders placed before it was logged (counted per book as ``no_book``).
No verdict, no frozen test reads this.

TAPE VENUE (W155.1, GG-2073): the trades are the DEMO venue's, an authenticated GET (``TAPE_VENUE``). Reads dated before 2026-12-09 (W133.2's
11-29 box read and 20261209T053826Z) used the PRODUCTION tape: their "market / no flow" cause counts are not about the demo book.
"""
from __future__ import annotations

import json
import statistics
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from prediction_market_bot import io_jsonl
from prediction_market_bot.c5_execution.placement import fill_join as fj
from prediction_market_bot.c5_execution.placement.join import TAKER
from prediction_market_bot.c5_execution.placement.fill_model import family_of
from prediction_market_bot.timeparse import parse_ts

LIFE_S = 60          # ADR-0072 DEMO_FILL_CANCEL_AFTER_S: the lifetime every arm order is given
EXTENSION_S = 120    # how far past the cancel the lifetime test looks: the 60 s life tripled (derivation: a 3x life is the largest the
                     # lifetime challenger could use without an order straddling a quote the model has already moved off, ADR-0072 gap 0.05)
THIRDS = ((0, 20), (20, 40), (40, 60))  # fill-latency hazard bins across the life
TICK = 0.01
CAUSES = ("placement", "queue", "through", "lifetime", "market")
TAPE_VENUE = "demo"  # the venue whose public trades fetch_trades reads; pinned by tests/test_w155_1_demo_liquidity.py
OFFSETS = (0, 1, 2, 3)  # ticks inside the own-side touch the flow counterfactual asks about


def load_orders(path) -> Tuple[List[dict], dict]:
    """fill_join.load_placed plus book_at_submit (the slim loader drops it). Same epoch rule."""
    orders, meta = fj.load_placed(path)
    want = {str(o["order_id"]) for o in orders}
    book: Dict[str, dict] = {}
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and r.get("event") == "arm_order" and str(r.get("order_id")) in want:
                b = r.get("book_at_submit")
                if isinstance(b, dict):
                    book[str(r["order_id"])] = b
    for o in orders:
        o["book_at_submit"] = book.get(str(o["order_id"]))
    return orders, meta


def cancel_times(path) -> Dict[str, datetime]:
    """order_id -> first cancel_ok ts from the demo fill-policy log (the real lifetime end)."""
    out: Dict[str, datetime] = {}
    p = Path(path)
    if not p.exists():
        return out
    with io_jsonl.open_jsonl(p) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict) and r.get("event") == "cancel_ok" and r.get("order_id"):
                t = parse_ts(r.get("ts"))
                if t is not None:
                    out.setdefault(str(r["order_id"]), t)
    return out


def touch_of(o: dict) -> Optional[dict]:
    """Own-side touch from book_at_submit: {bid, ask, offset_ticks, queue, spread}. offset_ticks = (own best bid - limit)/tick: 0 at the
    touch, < 0 inside the spread (better than the touch), > 0 behind it. None when the book was not logged / one-sided."""
    b = o.get("book_at_submit")
    if not isinstance(b, dict):
        return None
    try:
        yb, ya = b.get("yes_bid"), b.get("yes_ask")
        if yb is None or ya is None:
            return None
        yb, ya = float(yb), float(ya)
        limit = float(o["entry_price"])
    except (KeyError, TypeError, ValueError):
        return None
    if o.get("side") == "yes":
        bid, ask = yb, ya
    else:
        bid, ask = 1.0 - ya, 1.0 - yb
    q = b.get("own_touch_size")
    return {"bid": bid, "ask": ask, "offset_ticks": round((bid - limit) / TICK), "spread": round(ask - bid, 4),
            "queue": float(q) if q is not None else None}


def trade_through(trades: List[dict], o: dict, t0: float, t1: float) -> Tuple[int, int]:
    """(strictly through, at limit) counts of public trades in [t0, t1] epoch-seconds that would have hit a resting buy at the order's
    own-side limit. A YES buyer at p is hit by a trade at yes_price <= p; a NO buyer at q by a trade at no_price <= q."""
    limit = round(float(o["entry_price"]) * 100)
    thr = at = 0
    for t in trades:
        ts = parse_ts(t.get("created_time"))
        if ts is None or not (t0 <= ts.timestamp() <= t1):
            continue
        key = "yes_price_dollars" if o.get("side") == "yes" else "no_price_dollars"
        p = t.get(key)
        if p is None:
            p = t.get("yes_price" if o.get("side") == "yes" else "no_price")
            cents = None if p is None else float(p)
        else:
            cents = float(p) * 100
        if cents is None:
            continue
        cents = round(cents)
        if cents < limit:
            thr += 1
        elif cents == limit:
            at += 1
    return thr, at


def fetch_trades(get: Callable, ticker: str, t0: float, t1: float, stats: dict, tries: int = 2) -> Optional[List[dict]]:
    params = {"ticker": ticker, "min_ts": int(t0), "max_ts": int(t1) + 1, "limit": 1000}
    for i in range(tries):
        # W155.1 (GG-2073): authenticated=True is what routes the call to the DEMO base URL (the venue our orders live on).
        # authenticated=False goes to PRODUCTION (KalshiMarketClient._get, T-114): a different exchange with a different book.
        # Until 2026-12-09 this read passed False, so every "flow at our price" count was a production tape.
        ok, data = get("/markets/trades", params=params, authenticated=True)
        if ok and isinstance(data, dict):
            stats["trade_calls"] += 1
            return data.get("trades") or []
        time.sleep(0.5 * (i + 1))
    stats["trade_failed"] += 1
    return None


def prints_at_or_below(trades: List[dict], o: dict, t0: float, t1: float, cents_up: int) -> int:
    """Public trades in [t0, t1] that would have hit a resting buy raised ``cents_up`` ticks above the order's own-side limit
    (price <= limit + cents_up). With the order inside the spread it is first in the queue at its new price, so for cents_up >= 1 this
    is the number of trades that would have filled it (an upper bound only on size: one trade may be smaller than the order)."""
    thr, at = trade_through(trades, {**o, "entry_price": float(o["entry_price"]) + cents_up * TICK}, t0, t1)
    return thr + at


def cause_of(o: dict, tch: Optional[dict], life_trades: Tuple[int, int], ext_trades: Tuple[int, int]) -> str:
    if tch is not None and tch["offset_ticks"] > 0:
        return "placement"
    if life_trades[0] > 0:
        return "through"
    if life_trades[1] > 0:
        return "queue"
    if ext_trades[0] + ext_trades[1] > 0:
        return "lifetime"
    return "market"


def _med(v):
    v = [x for x in v if x is not None]
    return round(statistics.median(v), 3) if v else None


def hazards(latencies: List[float], placed: int) -> List[Optional[float]]:
    """Fills per order-second in each third of the life, over the orders still resting at the start of the bin
    (placed minus fills already seen); None when nobody is at risk. A flat or rising hazard says more life adds fills."""
    out, at_risk, seen = [], placed, 0
    for lo, hi in THIRDS:
        n = sum(1 for x in latencies if lo <= x < hi or (hi == LIFE_S and x == hi))
        out.append(round(n / (max(at_risk, 0) * (hi - lo)), 5) if at_risk > 0 else None)
        at_risk -= n
        seen += n
    return out


def analyse(recs: List[dict], orders: List[dict], cancels: Dict[str, datetime], get: Optional[Callable] = None,
            sample: int = 40, sleep: float = 0.05, sample_books: int = 12) -> dict:
    by_id = {str(o["order_id"]): o for o in orders}
    books: Dict[Tuple[str, str, str, str], List[dict]] = defaultdict(list)
    for r in recs:
        o = by_id.get(str(r["order_id"]))
        if o is None:
            continue
        # W152.4 (GG-2064): an earned-leaf taker order is its own book ("RIDE [earned_leaf_taker]"), never inside its arm's resting book
        arm = str(r.get("arm")) + (" [%s]" % TAKER if r.get("placement") == TAKER else "")
        key = (str(r.get("sport") or "?").upper(), family_of(r.get("series")), arm, str(r.get("side")))
        books[key].append({"r": r, "o": o})
    stats = {"trade_calls": 0, "trade_failed": 0}
    rows = []
    sampled = {k for k, _ in sorted(books.items(), key=lambda kv: -len(kv[1]))[:sample_books]}
    for key, items in books.items():
        n = len(items)
        res = [x for x in items if not x["r"].get("unresolved")]
        filled = [x for x in res if x["r"]["filled"]]
        unf = [x for x in res if x["r"]["filled"] is False]
        tch = {id(x): touch_of(x["o"]) for x in items}
        have = [x for x in items if tch[id(x)] is not None]
        offs = [tch[id(x)]["offset_ticks"] for x in have]
        lat = []
        for x in filled:
            ft, t = parse_ts(x["r"].get("fill_ts")), parse_ts(x["o"].get("ts"))
            if ft and t:
                lat.append((ft - t).total_seconds())
        rest = []
        for x in unf:
            c, t = cancels.get(str(x["o"]["order_id"])), parse_ts(x["o"].get("ts"))
            if c and t:
                rest.append((c - t).total_seconds())
        row = {"sport": key[0], "family": key[1], "arm": key[2], "side": key[3], "placed": n, "resolved": len(res),
               "filled": len(filled), "fill_rate": round(len(filled) / len(res), 4) if res else None,
               "no_book": n - len(have),
               "offset_ticks": {"median": _med(offs), "at_touch": sum(1 for v in offs if v == 0), "inside": sum(1 for v in offs if v < 0),
                                "behind": sum(1 for v in offs if v > 0), "n": len(offs)},
               "spread_median": _med([tch[id(x)]["spread"] for x in have]),
               "queue_ahead_median": _med([tch[id(x)]["queue"] for x in have]),
               "ordered_median": _med([x["o"].get("ordered") for x in items]),
               "fill_latency_s": {"median": _med(lat), "n": len(lat), "hazard_thirds": hazards(lat, len(res))},
               "unfilled_rest_s_median": _med(rest), "unfilled_rest_n": len(rest)}
        # cause: sampled trades per book (evenly spaced over the unfilled, deterministic); placement needs no trades
        cc = {c: 0 for c in CAUSES}
        cf = {k: [0, 0] for k in OFFSETS}  # k ticks inside the touch -> [eligible orders, orders with >= 1 print at/through that price]
        samp = unf[:: max(1, len(unf) // sample)][:sample] if sample > 0 and key in sampled else []
        for x in samp:
            o, t = x["o"], parse_ts(x["o"].get("ts"))
            tc = tch[id(x)]
            if t is None:
                continue
            if tc is not None and tc["offset_ticks"] > 0:
                cc["placement"] += 1
                continue
            if get is None:
                continue
            t0 = t.timestamp()
            end = cancels.get(str(o["order_id"]))
            t_end = end.timestamp() if end else t0 + LIFE_S
            tr = fetch_trades(get, str(o.get("ticker")), t0, t_end + EXTENSION_S, stats)
            time.sleep(sleep)
            if tr is None:
                continue
            c = cause_of(o, tc, trade_through(tr, o, t0, t_end), trade_through(tr, o, t_end, t_end + EXTENSION_S))
            cc[c] += 1
            if tc is not None:
                for k in OFFSETS:
                    if k == 0 or round(tc["spread"] / TICK) + tc["offset_ticks"] - 1 >= k:  # room to the ask: limit + k must stay below it
                        cf[k][0] += 1
                        cf[k][1] += 1 if prints_at_or_below(tr, o, t0, t_end, k) > 0 else 0
        row["cause_sample"] = {"n": sum(cc.values()), "unfilled": len(unf), **cc}
        row["flow_by_offset"] = {str(k): {"eligible": v[0], "with_print": v[1]} for k, v in cf.items()}
        bp: Dict[str, List[int]] = defaultdict(lambda: [0, 0])
        for x in res:
            pl = str(x["o"].get("placement"))
            bp[pl][0] += 1
            bp[pl][1] += 1 if x["r"]["filled"] else 0
        row["by_placement"] = {k: {"resolved": v[0], "filled": v[1]} for k, v in sorted(bp.items())}
        if key[2].endswith("[%s]" % TAKER):
            row["placement"] = TAKER
        rows.append(row)
    rows.sort(key=lambda r: (-r["placed"], r["sport"], r["family"], r["arm"], r["side"]))
    return {"books": rows, "trade_stats": stats}


def sport_totals(books: List[dict]) -> dict:
    out: Dict[str, dict] = {}
    for b in books:
        if b.get("placement") == TAKER:  # W152.4: the taker book is reported as its own book, never inside a sport's total
            continue
        s = out.setdefault(b["sport"], {"placed": 0, "resolved": 0, "filled": 0, "no_book": 0, **{c: 0 for c in CAUSES}, "cause_n": 0})
        for k in ("placed", "resolved", "filled", "no_book"):
            s[k] += b[k]
        for c in CAUSES:
            s[c] += b["cause_sample"][c]
        s["cause_n"] += b["cause_sample"]["n"]
    for s in out.values():
        s["fill_rate"] = round(s["filled"] / s["resolved"], 4) if s["resolved"] else None
    return out


def run(orders_path, policy_log, get: Callable, sample: int = 40, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    orders, meta = load_orders(orders_path)
    j = fj.run(orders, get, now)
    recs = j.pop("records")
    cancels = cancel_times(policy_log)
    a = analyse(recs, orders, cancels, get, sample)
    return {"tape_venue": TAPE_VENUE, "read_utc": j["read_utc"], "epoch": j["epoch"], "horizon": j["horizon"], "orders": meta,
            "cancels_logged": len(cancels), "books": a["books"], "sports": sport_totals(a["books"]),
            "trade_stats": a["trade_stats"], "all": j["all"]}
