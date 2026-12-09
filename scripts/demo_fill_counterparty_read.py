#!/usr/bin/env python3
"""W154.1: who is on the other side of the demo arm-order fills, and did the demo venue's flow dry up? READ-ONLY, counts only.

Why it exists (W153.2 / GG-2067 / GG-2072): demo fills went from 53 of 657 orders (12-01) to ~0 a day (12-04..12-08). fill_cause_read
(20261209T053826Z) said the tape showed almost no trade prints at our price. BUT fill_cause fetches /markets/trades with
``authenticated=False``, and KalshiMarketClient._get sends every unauthenticated call to PRODUCTION (``_price_discovery_url``, T-114). Those
prints were the production tape, a separate exchange with a separate book. This reader fetches the DEMO tape with ``authenticated=True``
(demo base URL, BOT_ENV=paper) and the PRODUCTION tape through a separately named getter, and never mixes the two.

Sections (per day, 11-29..12-08 by default):
  FILLS      from the demo fills endpoint: our arm fills, taker vs maker (``is_taker``), fill latency from the order's own submit time,
             and the account's OTHER fills on our tickers (orders that are not arm orders).
  WINDOW     for each of our fills, the demo prints within +-2 s: is there a print at our price, does its ``taker_side`` agree with our
             ``is_taker``, is there an opposite-side order of ours in the same +-2 s (self-cross), a paired own fill of the opposite side.
  FLOW       demo prints per day across a deterministic sample of our tickers, and the share of sampled orders that had >= 1 demo print at
             or through their limit during their 60 s life (the direct test of "the demo flow dried up").
  PRODUCTION context only: a sample of our orders vs the production tape in the same minute (ticker match, print rate, gap between the
             demo touch at submit and the production last print as a PRINT-BASED PROXY: production books are not recorded historically).
             COUNTERFACTUAL, not execution evidence (GG-527): it enters no E1-E3 row and no H-EXEC-4 row.

What it never does: join a settlement, close, markout, outcome or P&L field (rule 3; tests pin it); touch Look 3 (12-15) or its code.
What the public API cannot say: the counterparty's identity. A demo market maker and real flow look the same in a print (price, count,
taker_side, time). The reader reports the signatures that CAN be told apart (our own crossing orders / paired fills; the print's size
regularity) and labels any further inference as inference. Streams everything; keeps small tuples; peak <= 60 MB; a wall-clock budget bounds
the sampled sections and every skip is a printed number."""
from __future__ import annotations

import argparse
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402  (read-only: LIFE_S, EXTENSION_S, touch_of)
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402  (read-only: _page, FILL_KEYS)
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
MAX_OUT = 55_000          # the box bridge cuts the middle of an output over 60,000 B
WINDOW_S = 2.0            # +-2 s around a fill (the block's self-cross window)
LIFE_S = fc.LIFE_S        # 60 s order life (ADR-0072); lifetime_s on the row is not needed for a +-2 s / 60 s count
FAST_S = 1.0              # "fast" fill: within 1 s of submit (the 0.5 s median in fill_cause_read)
DEFAULT_FROM, DEFAULT_TO = "2026-11-29", "2026-12-08"
OTHER_KEEP_DAYS = 1       # other-account fills are kept only on our tickers and only inside the day range +- this many days


# ---------------------------------------------------------------- helpers

def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def cents_of(row: dict, key: str) -> Optional[int]:
    """Whole cents from ``<key>_dollars`` (preferred) or the legacy ``<key>`` cents field."""
    v = _f(row.get(key + "_dollars"))
    if v is not None:
        return round(v * 100)
    v = _f(row.get(key))
    return None if v is None else round(v)


def own_cents(side: str, yes_c: Optional[int], no_c: Optional[int]) -> Optional[int]:
    if side == "yes":
        return yes_c if yes_c is not None else (None if no_c is None else 100 - no_c)
    return no_c if no_c is not None else (None if yes_c is None else 100 - yes_c)


def norm_trade(t: dict) -> Optional[dict]:
    """Slim a public trade to (ts, yes cents, no cents, count, taker_side); None when it has no time or no price."""
    ts = parse_ts(t.get("created_time"))
    yc, nc = cents_of(t, "yes_price"), cents_of(t, "no_price")
    if ts is None or (yc is None and nc is None):
        return None
    if yc is None:
        yc = 100 - nc
    if nc is None:
        nc = 100 - yc
    n = _f(t.get("count_fp"))
    if n is None:
        n = _f(t.get("count"))
    return {"ts": ts.timestamp(), "yes": yc, "no": nc, "n": n, "taker": t.get("taker_side")}


def at_or_through(trades: List[dict], side: str, limit_c: int, t0: float, t1: float) -> Tuple[int, int]:
    """(strictly through, at limit) public prints in [t0, t1] that hit a resting buy of ``side`` at ``limit_c`` cents. fill_cause.trade_through's rule."""
    thr = at = 0
    for t in trades:
        if not (t0 <= t["ts"] <= t1):
            continue
        p = t["yes"] if side == "yes" else t["no"]
        if p < limit_c:
            thr += 1
        elif p == limit_c:
            at += 1
    return thr, at


class Budget:
    def __init__(self, seconds: float, clock: Callable[[], float] = time.monotonic):
        self.clock = clock
        self.deadline = clock() + seconds

    def left(self) -> float:
        return self.deadline - self.clock()

    def ok(self) -> bool:
        return self.left() > 0


def fetch_trades(get: Callable, ticker: str, t0: float, t1: float, stats: Counter, budget: Optional[Budget] = None,
                 max_pages: int = 3, sleep: float = 0.05) -> Optional[List[dict]]:
    """Public prints for one ticker in [t0, t1], slimmed as they arrive. None on a failed call (counted), never a guess."""
    out: List[dict] = []
    cursor = None
    for _ in range(max_pages):
        if budget is not None and not budget.ok():
            stats["skipped_budget"] += 1
            return None
        params = {"ticker": ticker, "min_ts": int(t0), "max_ts": int(t1) + 1, "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        ok, data = get("/markets/trades", params)
        if not ok or not isinstance(data, dict):
            stats["failed"] += 1
            stats["last_error"] = str(data)[:120]
            return None
        stats["calls"] += 1
        for raw in data.get("trades") or []:
            t = norm_trade(raw)
            if t is not None:
                out.append(t)
        cursor = data.get("cursor")
        time.sleep(sleep)
        if not cursor or not data.get("trades"):
            return out
    stats["truncated"] += 1
    return out


# ---------------------------------------------------------------- orders and fills

def load_orders(path, lo: float, hi: float) -> List[dict]:
    """Placed arm orders (post-epoch) slimmed to what this read needs: id, ts, day, ticker, side, own-side cents, book_at_submit."""
    orders, _meta = fc.load_orders(path)
    out = []
    for o in orders:
        t = parse_ts(o.get("ts"))
        e = _f(o.get("entry_price"))
        if t is None or e is None or not o.get("ticker") or o.get("side") not in ("yes", "no"):
            continue
        ts = t.timestamp()
        if not (lo - 86400 <= ts <= hi + 86400):  # a day of margin each way for the self-cross index
            continue
        out.append({"id": str(o["order_id"]), "ts": ts, "day": day_of(ts), "ticker": str(o["ticker"]), "side": o["side"],
                    "cents": round(e * 100), "book": o.get("book_at_submit"), "sport": str(o.get("sport") or "?").upper()})
    return out


def pull_all_fills(get: Callable, mine: set, tickers: set, lo: float, hi: float, sleep: float = 0.15) -> dict:
    """Page /portfolio/fills to the end ONCE. Keeps (a) every fill of one of our arm orders (slim), (b) for every OTHER fill on one of our
    tickers inside the day range, only a small tuple (ticker, ts, side, action, count, is_taker). Everything else is dropped as it arrives."""
    ours: List[dict] = []
    other: Dict[str, List[tuple]] = defaultdict(list)
    n = pages = n_other_total = 0
    oldest = newest = None
    cursor, err = None, None
    while True:
        batch, cursor, err = fj._page(get, "/portfolio/fills", "fills", cursor)
        if err:
            break
        pages += 1
        for f in batch:
            n += 1
            t = parse_ts(f.get("created_time"))
            ts = t.timestamp() if t else None
            if ts is not None:
                oldest = ts if oldest is None or ts < oldest else oldest
                newest = ts if newest is None or ts > newest else newest
            oid = str(f.get("order_id"))
            if oid in mine:
                ours.append({"order_id": oid, "ts": ts, "ticker": f.get("ticker"), "side": f.get("side"), "action": f.get("action"),
                             "yes": cents_of(f, "yes_price"), "no": cents_of(f, "no_price"),
                             "n": _f(f.get("count_fp")) if f.get("count_fp") is not None else _f(f.get("count")),
                             "taker": f.get("is_taker")})
            else:
                n_other_total += 1
                tk = f.get("ticker")
                if ts is not None and tk in tickers and lo - OTHER_KEEP_DAYS * 86400 <= ts <= hi + OTHER_KEEP_DAYS * 86400:
                    other[tk].append((ts, f.get("side"), f.get("action"),
                                      _f(f.get("count_fp")) if f.get("count_fp") is not None else _f(f.get("count")), f.get("is_taker")))
        if not cursor or not batch:
            break
        time.sleep(sleep)
    for v in other.values():
        v.sort()
    return {"ours": ours, "other": other, "n_total": n, "n_other_total": n_other_total, "pages": pages, "oldest": oldest,
            "newest": newest, "complete": err is None, "error": err}


# ---------------------------------------------------------------- per-day sections

def fills_by_day(orders: Dict[str, dict], fills: List[dict], other: Dict[str, List[tuple]], days: List[str]) -> Dict[str, dict]:
    out = {d: {"orders": 0, "fills": 0, "taker": 0, "maker": 0, "fast": 0, "lat": [], "other_on_our_tickers": 0} for d in days}
    for o in orders.values():
        if o["day"] in out:
            out[o["day"]]["orders"] += 1
    for f in fills:
        o = orders.get(f["order_id"])
        if o is None or o["day"] not in out:
            continue
        r = out[o["day"]]
        r["fills"] += 1
        r["taker" if f["taker"] else "maker"] += 1
        if f["ts"] is not None:
            lat = f["ts"] - o["ts"]
            r["lat"].append(lat)
            r["fast"] += 1 if lat <= FAST_S else 0
    for tk, rows in other.items():
        for row in rows:
            d = day_of(row[0])
            if d in out:
                out[d]["other_on_our_tickers"] += 1
    return out


def classify_fill(o: dict, f: dict, prints: Optional[List[dict]], orders_by_ticker: Dict[str, List[dict]],
                  ours_by_ticker: Dict[str, List[dict]], other_rows: List[tuple], order_by_id: Dict[str, dict]) -> dict:
    """One fill -> its window facts. ``prints`` is None when the demo tape could not be read for it (counted, not guessed)."""
    t = f["ts"]
    own_c = own_cents(o["side"], f["yes"], f["no"])
    opp = "no" if o["side"] == "yes" else "yes"
    res = {"day": o["day"], "tape": prints is not None, "print_at_price": False, "taker_side_ok": None, "window_prints": 0,
           "self_cross_submit": False, "self_live_cross": False, "paired_own_fill": False, "other_acct_opp_fill": False,
           "match_n": None, "fill_n": f["n"]}
    if t is None or own_c is None:
        return res
    # self-cross: an order of ours on the opposite side of the same ticker whose own price crosses ours (p + p2 >= 100)
    for x in orders_by_ticker.get(o["ticker"], ()):
        if x["id"] == o["id"] or x["side"] != opp or x["cents"] + own_c < 100:
            continue
        if abs(x["ts"] - t) <= WINDOW_S:
            res["self_cross_submit"] = True
        if x["ts"] <= t <= x["ts"] + LIFE_S:
            res["self_live_cross"] = True
    for g in ours_by_ticker.get(o["ticker"], ()):
        if g is f or g["order_id"] == f["order_id"] or g["ts"] is None:
            continue
        oo = order_by_id.get(g["order_id"])
        if oo is not None and oo["side"] == opp and abs(g["ts"] - t) <= WINDOW_S:
            res["paired_own_fill"] = True
    for row in other_rows:  # fills of orders that are NOT arm orders, opposite side, +-2 s
        if row[1] == opp and abs(row[0] - t) <= WINDOW_S:
            res["other_acct_opp_fill"] = True
    if prints is not None:
        near = [p for p in prints if abs(p["ts"] - t) <= WINDOW_S]
        res["window_prints"] = len(near)
        hit = [p for p in near if (p["yes"] if o["side"] == "yes" else p["no"]) == own_c]
        if hit:
            res["print_at_price"] = True
            best = min(hit, key=lambda p: abs(p["ts"] - t))
            res["match_n"] = best["n"]
            if best["taker"] in ("yes", "no"):
                want = o["side"] if f["taker"] else opp  # a taker buys its own side; a maker's counterparty bought the opposite side
                res["taker_side_ok"] = best["taker"] == want
    return res


def window_by_day(rows: List[dict], days: List[str]) -> Dict[str, dict]:
    out = {d: Counter() for d in days}
    for r in rows:
        c = out.get(r["day"])
        if c is None:
            continue
        c["fills"] += 1
        if not r["tape"]:
            c["no_tape"] += 1
            continue
        c["checked"] += 1
        c["print_at_price"] += 1 if r["print_at_price"] else 0
        c["no_print"] += 0 if r["print_at_price"] else 1
        if r["taker_side_ok"] is True:
            c["taker_ok"] += 1
        elif r["taker_side_ok"] is False:
            c["taker_bad"] += 1
        c["self_cross_submit"] += 1 if r["self_cross_submit"] else 0
        c["self_live_cross"] += 1 if r["self_live_cross"] else 0
        c["paired_own_fill"] += 1 if r["paired_own_fill"] else 0
        c["other_acct_opp_fill"] += 1 if r["other_acct_opp_fill"] else 0
        c["win_prints_sum"] += r["window_prints"]
    return out


def pattern_of(r: dict) -> str:
    """The signature this fill carries, first match. A signature, not an identity: the public API has no counterparty field."""
    if not r["tape"]:
        return "no_tape"
    if r["self_cross_submit"] or r["paired_own_fill"]:
        return "own_cross"
    if r["other_acct_opp_fill"]:
        return "other_account_order"
    if r["print_at_price"]:
        return "external_print"
    return "no_print_at_price"


def flow_by_day(orders: List[dict], filled_ids: set, get: Callable, days: List[str], per_day: int, budget: Budget, stats: Counter) -> Dict[str, dict]:
    """Per day: demo prints across a deterministic evenly-spaced sample of our tickers, and the share of sampled orders with >= 1 demo print at or
    through their limit in their 60 s life. The same cap on every day, so days compare."""
    by_day_tk: Dict[str, Dict[str, List[dict]]] = {d: defaultdict(list) for d in days}
    for o in orders:
        if o["day"] in by_day_tk:
            by_day_tk[o["day"]][o["ticker"]].append(o)
    out = {}
    for d in days:
        tks = sorted(by_day_tk[d])
        step = max(1, len(tks) // per_day) if per_day > 0 else 1
        pick = tks[::step][:per_day] if per_day > 0 else []
        r = Counter(tickers_total=len(tks), tickers_sampled=0, tickers_read=0)
        for tk in pick:
            os_ = by_day_tk[d][tk]
            t0 = min(x["ts"] for x in os_)
            t1 = max(x["ts"] for x in os_) + LIFE_S
            r["tickers_sampled"] += 1
            tr = fetch_trades(get, tk, t0, t1, stats, budget)
            if tr is None:
                continue
            r["tickers_read"] += 1
            r["prints"] += len(tr)
            for x in os_:
                r["orders"] += 1
                thr, at = at_or_through(tr, x["side"], x["cents"], x["ts"], x["ts"] + LIFE_S)
                has = (thr + at) > 0
                r["orders_with_print"] += 1 if has else 0
                r["filled"] += 1 if x["id"] in filled_ids else 0
                r["filled_with_print"] += 1 if (has and x["id"] in filled_ids) else 0
        out[d] = r
    return out


def prod_by_day(orders: List[dict], prod_get: Callable, days: List[str], per_day: int, budget: Budget, stats: Counter) -> Dict[str, dict]:
    """COUNTERFACTUAL production context for an evenly-spaced sample of our orders per day. Ticker match = the production exchange knows the
    ticker (GET /markets/<ticker> is 200); print rate = >= 1 production print on it in the order's minute; gap = (demo own-side touch at submit)
    minus (production last print, own side, that minute), in cents, a print-based proxy."""
    by_day: Dict[str, List[dict]] = {d: [] for d in days}
    for o in orders:
        if o["day"] in by_day:
            by_day[o["day"]].append(o)
    out = {}
    for d in days:
        os_ = sorted(by_day[d], key=lambda x: x["ts"])
        step = max(1, len(os_) // per_day) if per_day > 0 else 1
        pick = os_[::step][:per_day] if per_day > 0 else []
        r = Counter(sampled=len(pick))
        gaps: List[int] = []
        for o in pick:
            if not budget.ok():
                r["skipped_budget"] += 1
                continue
            ok, _ = prod_get("/markets/" + o["ticker"], None)
            time.sleep(0.05)
            if not ok:
                r["ticker_absent"] += 1
                continue
            r["ticker_on_prod"] += 1
            minute = int(o["ts"] // 60) * 60
            tr = fetch_trades(prod_get, o["ticker"], minute, minute + 59, stats, budget, max_pages=1)
            if tr is None:
                continue
            if tr:
                r["print_in_minute"] += 1
                last = max(tr, key=lambda p: p["ts"])
                tch = fc.touch_of({"side": o["side"], "entry_price": o["cents"] / 100.0, "book_at_submit": o["book"]})
                if tch is not None:
                    gaps.append(round(tch["bid"] * 100) - (last["yes"] if o["side"] == "yes" else last["no"]))
        r["gap_n"] = len(gaps)
        r["gap_median_c"] = round(statistics.median(gaps), 1) if gaps else None
        r["gap_abs_median_c"] = round(statistics.median([abs(g) for g in gaps]), 1) if gaps else None
        out[d] = r
    return out


# ---------------------------------------------------------------- run / render

def run(orders_path, demo_get: Callable, prod_get: Callable, lo_day: str, hi_day: str, seconds: float = 780.0,
        flow_per_day: int = 60, prod_per_day: int = 12, max_fill_checks: int = 700, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    lo = datetime.strptime(lo_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    hi = datetime.strptime(hi_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + 86400
    days = [day_of(lo + i * 86400) for i in range(int((hi - lo) // 86400))]
    olist = load_orders(orders_path, lo, hi)
    inrange = [o for o in olist if o["day"] in set(days)]
    orders = {o["id"]: o for o in olist}
    tickers = {o["ticker"] for o in olist}
    pulled = pull_all_fills(demo_get, set(orders), tickers, lo, hi)
    fills = [f for f in pulled["ours"] if orders.get(f["order_id"]) and orders[f["order_id"]]["day"] in set(days)]
    by_t: Dict[str, List[dict]] = defaultdict(list)
    for o in olist:
        by_t[o["ticker"]].append(o)
    ours_by_t: Dict[str, List[dict]] = defaultdict(list)
    for f in pulled["ours"]:
        if f.get("ticker"):
            ours_by_t[f["ticker"]].append(f)
    budget_all = Budget(seconds)
    b_win = Budget(seconds * 0.35)
    stats_demo, stats_prod = Counter(), Counter()
    rows = []
    for f in sorted(fills, key=lambda f: (f["ts"] or 0))[:max_fill_checks]:
        o = orders[f["order_id"]]
        t = f["ts"]
        prints = fetch_trades(demo_get, o["ticker"], t - WINDOW_S, t + WINDOW_S, stats_demo, b_win, max_pages=1) if t is not None else None
        rows.append(classify_fill(o, f, prints, by_t, ours_by_t, pulled["other"].get(o["ticker"], []), orders))
    skipped_fills = max(0, len(fills) - len(rows))
    filled_ids = {f["order_id"] for f in pulled["ours"]}
    b_flow = Budget(min(seconds * 0.35, max(budget_all.left() - seconds * 0.15, 1)))
    flow = flow_by_day(inrange, filled_ids, demo_get, days, flow_per_day, b_flow, stats_demo)
    b_prod = Budget(max(budget_all.left(), 1))
    prod = prod_by_day(inrange, prod_get, days, prod_per_day, b_prod, stats_prod)
    return {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "days": days, "orders_in_range": len(inrange), "fills_pull": {
            k: pulled[k] for k in ("n_total", "n_other_total", "pages", "complete", "error")} | {
            "oldest": None if pulled["oldest"] is None else datetime.fromtimestamp(pulled["oldest"], timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
            "newest": None if pulled["newest"] is None else datetime.fromtimestamp(pulled["newest"], timezone.utc).strftime("%Y-%m-%dT%H:%MZ")},
            "fills": fills_by_day(orders, fills, pulled["other"], days), "window": window_by_day(rows, days),
            "patterns": Counter(pattern_of(r) for r in rows), "window_skipped_fills": skipped_fills,
            "flow": flow, "prod": prod, "demo_stats": dict(stats_demo), "prod_stats": dict(stats_prod)}


def _pct(a, b) -> str:
    return "-" if not b else f"{100.0 * a / b:.0f}%"


def render(res: dict) -> str:
    fp = res["fills_pull"]
    L = [f"demo fill counterparty read {res['read_utc']}  days {res['days'][0]}..{res['days'][-1]}  arm orders in range {res['orders_in_range']}",
         f"demo fills endpoint: {fp['n_total']} fills paged ({fp['pages']} pages), {fp['n_other_total']} not arm orders; oldest {fp['oldest']} newest "
         f"{fp['newest']} complete={fp['complete']}" + (f" ERROR {fp['error']}" if fp["error"] else ""),
         "demo tape = DEMO base URL, authenticated GET /markets/trades. production = separate exchange, COUNTERFACTUAL (GG-527), in no E1-E3 row.", ""]
    L.append("FILLS (our arm fills; taker = is_taker; fast = within 1 s of submit; other = non-arm fills on our tickers)")
    L.append("day         orders fills taker maker taker%  fast  lat_med_s  other_on_our_tickers")
    for d in res["days"]:
        r = res["fills"][d]
        lat = round(statistics.median(r["lat"]), 2) if r["lat"] else None
        L.append(f"{d}  {r['orders']:>6} {r['fills']:>5} {r['taker']:>5} {r['maker']:>5} {_pct(r['taker'], r['fills']):>6} {r['fast']:>5}  "
                 f"{str(lat):>9}  {r['other_on_our_tickers']}")
    L += ["", "WINDOW (demo prints +-2 s of each fill)",
          "day         fills checked print@price no_print taker_side_ok/bad self_cross(sub) self_live paired_own other_acct_opp prints_med"]
    for d in res["days"]:
        c = res["window"][d]
        med = round(c["win_prints_sum"] / c["checked"], 1) if c["checked"] else None
        L.append(f"{d}  {c['fills']:>5} {c['checked']:>7} {c['print_at_price']:>11} {c['no_print']:>8} {c['taker_ok']:>10}/{c['taker_bad']:<4} "
                 f"{c['self_cross_submit']:>13} {c['self_live_cross']:>9} {c['paired_own_fill']:>10} {c['other_acct_opp_fill']:>14} {str(med):>10}")
    pt = res["patterns"]
    L.append("signature per fill: " + " ".join(f"{k}={pt.get(k, 0)}" for k in ("own_cross", "other_account_order", "external_print",
                                                                              "no_print_at_price", "no_tape")) +
             f"  (fills not checked, budget/cap: {res['window_skipped_fills']})")
    L += ["", "FLOW (demo prints in our order windows, deterministic ticker sample; the same cap every day)",
          "day         tickers(sampled/read/all) orders prints orders_with_print  share  filled filled_with_print"]
    for d in res["days"]:
        c = res["flow"][d]
        L.append(f"{d}  {c['tickers_sampled']:>6}/{c['tickers_read']:<4}/{c['tickers_total']:<5} {c['orders']:>12} {c['prints']:>6} {c['orders_with_print']:>16} "
                 f"{_pct(c['orders_with_print'], c['orders']):>6} {c['filled']:>6} {c['filled_with_print']:>17}")
    L += ["", "PRODUCTION context only (counterfactual; sample of our orders vs production tape in the same minute)",
          "day         sampled ticker_on_prod print_in_minute  match%  gap_med_c gap_abs_med_c (n)"]
    for d in res["days"]:
        c = res["prod"][d]
        L.append(f"{d}  {c['sampled']:>7} {c['ticker_on_prod']:>14} {c['print_in_minute']:>15} {_pct(c['ticker_on_prod'], c['sampled']):>7} "
                 f"{str(c['gap_median_c']):>9} {str(c['gap_abs_median_c']):>13} ({c['gap_n']})")
    L += ["", f"demo tape calls: {res['demo_stats']}", f"production calls: {res['prod_stats']}",
          "Not in the public API: the counterparty's identity. 'external_print' = a print at our price with no own-order signature; a demo market "
          "maker and real flow look the same there."]
    return "\n".join(L)[:MAX_OUT]


def make_getters():
    """(demo_get, prod_get, note). demo_get is ALWAYS authenticated=True (-> the demo base URL, whatever flag the caller passes, so
    fill_join._page can use it); prod_get is ALWAYS authenticated=False (-> production). Neither falls back to the other."""
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        return None, None, why
    return (lambda path, params=None, authenticated=True: client._get(path, params=params, authenticated=True),
            lambda path, params=None, authenticated=False: client._get(path, params=params, authenticated=False), "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--from", dest="lo", default=DEFAULT_FROM)
    ap.add_argument("--to", dest="hi", default=DEFAULT_TO)
    ap.add_argument("--seconds", type=float, default=780.0, help="wall-clock budget for the sampled sections (box timeout is 900 s)")
    ap.add_argument("--flow-per-day", type=int, default=60)
    ap.add_argument("--prod-per-day", type=int, default=12)
    a = ap.parse_args(argv)
    demo_get, prod_get, why = make_getters()
    if demo_get is None:
        print("demo_fill_counterparty_read: " + why)
        return 1
    print(render(run(a.orders, demo_get, prod_get, a.lo, a.hi, a.seconds, a.flow_per_day, a.prod_per_day)))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
