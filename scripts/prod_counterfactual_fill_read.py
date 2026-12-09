#!/usr/bin/env python3
"""W155.2: would PRODUCTION have filled our demo arm orders? A labelled COUNTERFACTUAL, READ-ONLY, counts and cents only.

LABEL (first line of every output): COUNTERFACTUAL - production prints, NOT execution evidence (GG-527). In no E1-E3 row and no H-EXEC-4 row.

Why it exists (ruling 12-08 22:14 PT (2)(b); GG-2073): demo liquidity at our prices stopped, so the demo book can no longer say whether our
orders would fill at prices that keep the edge. Production can, as a counterfactual: for each demo arm order, did the production book trade at
or through our limit, on the same ticker, while the order would have rested (its logged submit -> cancel)?

Production only, through ONE named getter: ``ProductionPublic`` below = the public unauthenticated production API of
``board_survey_sports_store.Client`` (``API`` = api.elections.kalshi.com). It holds no key and has no demo path, so a demo number cannot reach
it and a production number cannot be mistaken for demo (the GG-2073 error ran the other way: an unauthenticated KalshiMarketClient call
that routes to production was read as demo).

Sections, each over a deterministic STRATIFIED sample (day x family x arm, at most --per-stratum orders each; the population is printed):
  MATCH       per family: sampled orders whose ticker exists on production (GET /markets/<ticker> is 200) AND has book evidence (a
              thin_market_depth_capture book within +-30 min, or a production 1-min candle carrying bid/ask in the rest window). Below 50% for a
              family: that family is "no counterfactual" and no fill / markout number is printed for it. Production keeps no historical order
              book, so "has a book" can only mean a recorded snapshot or a quoted candle.
  FILL        per family x arm (and per day): n, and the share of orders for which production printed, during the order's rest, ...
                a_thr   strictly THROUGH our limit (a print price below it) on the hitting side: a fill whatever the queue
                a       AT OR THROUGH our limit on the side that hits a resting buy (taker on the other side): rule (a)
                b       one print at or through our limit on that side with size >= our contracts: rule (b)
                a_any   at or through, ignoring taker_side (the fill_cause convention, for comparison only)
              with the Wilson 95% interval. Rest = submit -> the logged cancel_ok; an order with no logged cancel uses its own lifetime (60 s
              by default) and is counted as ``nominal``, never dropped.
  TOUCH       the production own-side touch vs our limit over the rest, from 1-min candles: behind (bid > limit) / at / inside (bid < limit) /
              crosses (ask <= limit), at the last quoted candle of the rest.
  MARKOUT     production 1-min candle, the first whose period ends at or after submit + 60 s and within 180 s of it, own-side mid minus our
              limit in cents (positive = the price moved to a buyer's favour). No candle in that range: counted, never filled in.
              Per family x arm, split by the rule-(a) flag (the counterfactual adverse-selection read).

What it never does: read a demo fill, settlement, close, outcome or P&L (rule 3; tests pin it), touch Look 3 or H-EXEC-4 code, or use the demo
venue. Streams everything; keeps small tuples; peak <= 60 MB; a wall-clock budget bounds the fetches and every skip is a printed number.
Not verified: the +-30 min book coverage and the 1-min candle bid/ask on production are public-API behaviours checked only on fixtures here;
Kalshi's live / historical tier cut for older markets is tried in both paths and counted when both fail.

W156.1 (--variants): the same production tape and the same stratified sampler, asked a different question: which PLACEMENT RULE would have
filled, and at what cost, on the orders we will place once real execution starts (G6)? Per sampled order, five variants priced off the
production own-side touch at submit (the last quoted 1-min candle ending at or before submit, at most 120 s old; mid = the touch mid):
  X0    cross at the production touch (pay the ask). Taker: counted as filled whenever a quote exists (candles carry no depth, so size is
        assumed, not tested).
  R20 / R60 / R300   rest at the touch (our bid) for 20 / 60 / 300 s. FILL counts only prints STRICTLY THROUGH our price on the hitting side
        (queue priority: a print at our price may have gone to the orders ahead of us); at-price prints are reported beside it.
  I60   rest one tick inside the touch (bid + 1 tick) for 60 s. We would be alone at that price, so a print AT or through it is its main fill;
        strictly-through is beside it. A spread of one tick leaves no room inside: counted ``no_room``, never filled in.
Per family x arm x variant: n, counterfactual fill rate, cost vs the production mid at submit (cents, buyer pays +), markouts at +1 and +5 min
(own-side mid of the production 1-min candle at fill time + horizon, minus our price; X0's clock starts at submit), and the expected markout
per quoted order (an unfilled order is 0). Every interval is a game-clustered 95% (bootstrap over games, fixed seed); under MIN_GAMES_CI games
the point is printed with no interval. No quote at submit, no candle at the horizon, a failed read: counted, never filled in. Counts, prices
and markouts only; no demo fill, settlement, outcome or P&L is read. 155.2's own output (no --variants) is unchanged, byte for byte (tested).
Not verified: the live Kalshi candle / trade shapes and the historical tier for older markets; tick = 1 cent; queue position beyond "strictly
through"; whether our own order would have moved the price."""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import math
import random
import re
import statistics
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

import board_survey_sports_store as bs  # noqa: E402  (the public production API client; no key, no demo path)
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402  (read-only: load_orders, cancel_times, touch_of, LIFE_S)
from prediction_market_bot.c5_execution.placement.fill_model import family_of  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

LABEL = ("COUNTERFACTUAL - production prints, NOT execution evidence (GG-527). In no E1-E3 row and no H-EXEC-4 row. "
         "Production prints only; the demo venue is not read.")
ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
POLICY = REPO / "logs" / "demo_fill_policy.jsonl"
THIN = REPO / "exp_output" / "KALSHI_HISTORY" / "thin_capture"
MAX_OUT = 55_000                 # the box bridge cuts the middle of an output over 60,000 B
DEFAULT_FROM, DEFAULT_TO = "2026-11-18", "2026-12-08"
MATCH_MIN = 0.50                 # below this a family is "no counterfactual" (the block's bar)
MARKOUT_S = 60                   # the markout looks one minute after submit
MARKOUT_MAX_GAP_S = 180          # a candle further than this past +60 s is "no candle", not a stand-in
BOOK_NEAR_S = 1800               # a recorded thin-capture book counts within +-30 min of the rest
MERGE_GAP_S = 300                # rest windows of one ticker closer than this share one trades call
MAX_REST_S = 900                 # a logged rest longer than this is capped and counted (``rest_capped``)
NOMINAL_REST_S = fc.LIFE_S       # ADR-0072: the life every arm order is given when no cancel was logged


# ---------------------------------------------------------------- the one production getter

class ProductionPublic:
    """The explicitly named production getter (GG-2073). Public unauthenticated GETs against bs.API only."""

    base = bs.API

    def __init__(self, client: Optional["bs.Client"] = None):
        self.client = client or bs.Client()
        self.stats: Counter = Counter()

    def get(self, path: str, **params) -> Tuple[Optional[dict], str]:
        """(json, "ok") | (None, "404") | (None, "error"). A 404 is a fact (not on production); an error is a failed call."""
        try:
            j, _url = self.client.get(path, **params)
            self.stats["calls"] += 1
            return j, "ok"
        except bs.FetchFailed as e:
            if str(e).startswith("404"):
                self.stats["404"] += 1
                return None, "404"
            self.stats["failed"] += 1
            self.stats["last_error"] = str(e)[:120]
            return None, "error"


# ---------------------------------------------------------------- small helpers

def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def cents(d: Any, key: str) -> Optional[float]:
    """Cents of ``d[key]`` or ``d[key + '_dollars']`` (the API serves either); None when neither is there."""
    if not isinstance(d, dict):
        return None
    v = _f(d.get(key + "_dollars"))
    if v is not None:
        return v * 100.0
    return _f(d.get(key))


def wilson(k: int, n: int, z: float = 1.96) -> Tuple[Optional[float], Optional[float]]:
    if n <= 0:
        return None, None
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def pct_ci(k: int, n: int) -> str:
    if n <= 0:
        return "-"
    lo, hi = wilson(k, n)
    return f"{100.0 * k / n:.0f}% [{100 * lo:.0f},{100 * hi:.0f}]"


def _pct(a, b) -> str:
    return "-" if not b else f"{100.0 * a / b:.0f}%"


def series_of(ticker: str) -> str:
    return str(ticker).split("-", 1)[0]


# ---------------------------------------------------------------- orders and the sample

def load_orders(orders_path, policy_path, lo: float, hi: float) -> Tuple[List[dict], Counter]:
    """Placed arm orders in [lo, hi) with the rest window the logs give: submit -> first cancel_ok. Only the order's own submit, price, size and cancel are read."""
    olist, _meta = fc.load_orders(orders_path)
    cancels = fc.cancel_times(policy_path)
    meta: Counter = Counter()
    out: List[dict] = []
    for o in olist:
        t = parse_ts(o.get("ts"))
        e = _f(o.get("entry_price"))
        if t is None or e is None or not o.get("ticker") or o.get("side") not in ("yes", "no"):
            meta["unusable"] += 1
            continue
        ts = t.timestamp()
        if not (lo <= ts < hi):
            continue
        c = cancels.get(str(o["order_id"]))
        end, src = ts + (_f(o.get("lifetime_s")) or NOMINAL_REST_S), "nominal"
        if c is not None and c.timestamp() > ts:
            end, src = c.timestamp(), "logged"
        if end - ts > MAX_REST_S:
            end = ts + MAX_REST_S
            meta["rest_capped"] += 1
        meta[src] += 1
        out.append({"id": str(o["order_id"]), "ts": ts, "end": end, "src": src, "day": day_of(ts), "ticker": str(o["ticker"]),
                    "side": o["side"], "limit": round(e * 100), "n": o.get("ordered") or 1, "arm": str(o.get("arm") or "?"),
                    "sport": str(o.get("sport") or "?").upper(), "family": family_of(series_of(o["ticker"]))})
    return out, meta


def week_of(day: str) -> str:
    y, w, _d = datetime.strptime(day, "%Y-%m-%d").isocalendar()
    return f"{y}-W{w:02d}"


def stratified_sample(orders: List[dict], per_stratum: int, period: str = "day") -> List[dict]:
    """Deterministic: per (day, family, arm) the orders sorted by (ts, id), evenly spaced, at most ``per_stratum``. No randomness, no outcome.
    ``period="week"`` (W156.1) strata by ISO week instead of day; the default is 155.2's."""
    strata: Dict[tuple, List[dict]] = defaultdict(list)
    for o in orders:
        strata[(o["day"] if period == "day" else week_of(o["day"]), o["family"], o["arm"])].append(o)
    out: List[dict] = []
    for k in sorted(strata):
        rows = sorted(strata[k], key=lambda x: (x["ts"], x["id"]))
        if len(rows) <= per_stratum:
            out.extend(rows)
        else:
            step = len(rows) / per_stratum
            out.extend(rows[int(i * step)] for i in range(per_stratum))
    return out


# ---------------------------------------------------------------- production data: trades, candles, recorded books

class Budget:
    def __init__(self, seconds: float, clock: Callable[[], float] = time.monotonic):
        self.clock, self.deadline = clock, clock() + seconds

    def left(self) -> float:
        return self.deadline - self.clock()

    def ok(self) -> bool:
        return self.left() > 0


def norm_trade(t: dict) -> Optional[dict]:
    ts = parse_ts(t.get("created_time"))
    yc, nc = cents(t, "yes_price"), cents(t, "no_price")
    if ts is None or (yc is None and nc is None):
        return None
    if yc is None:
        yc = 100.0 - nc
    if nc is None:
        nc = 100.0 - yc
    n = _f(t.get("count_fp"))
    if n is None:
        n = _f(t.get("count"))
    return {"ts": ts.timestamp(), "yes": yc, "no": nc, "n": n, "taker": t.get("taker_side")}


def fetch_trades(prod: ProductionPublic, ticker: str, t0: float, t1: float, budget: Budget, max_pages: int = 4) -> Optional[List[dict]]:
    """Production prints on ``ticker`` in [t0, t1]. None = the read failed or ran out of budget (counted), never an empty guess."""
    out: List[dict] = []
    cursor = None
    for _ in range(max_pages):
        if not budget.ok():
            prod.stats["skipped_budget"] += 1
            return None
        j, _st = prod.get("/markets/trades", ticker=ticker, min_ts=int(t0), max_ts=int(t1) + 1, limit=1000, cursor=cursor)
        if j is None:
            return None
        rows = j.get("trades") or []
        out.extend(x for x in (norm_trade(r) for r in rows) if x is not None)
        cursor = j.get("cursor")
        if not cursor or not rows:
            return out
    prod.stats["trades_truncated"] += 1
    return out


def norm_candle(c: dict) -> Optional[dict]:
    end = _f(c.get("end_period_ts"))
    if end is None:
        return None
    return {"end": end, "yes_bid": cents(c.get("yes_bid"), "close"), "yes_ask": cents(c.get("yes_ask"), "close")}


def fetch_candles(prod: ProductionPublic, ticker: str, t0: float, t1: float, budget: Budget, retry_empty: bool = False) -> Optional[List[dict]]:
    """Production 1-min candles for ``ticker`` over [t0, t1], live path first then historical, chunked at 48 h. None on failure / no budget."""
    out: List[dict] = []
    a = int(t0)
    while a < t1:
        b = min(int(t1), a + 48 * 3600)
        if not budget.ok():
            prod.stats["skipped_budget"] += 1
            return None
        j = None
        for path in (f"/series/{series_of(ticker)}/markets/{ticker}/candlesticks", f"/historical/markets/{ticker}/candlesticks"):
            jj, _st = prod.get(path, start_ts=a, end_ts=b, period_interval=1)
            if jj is not None:
                j = jj
                if jj.get("candlesticks") or not retry_empty:  # W156.1: an empty live answer may mean "older than the live tier": try historical
                    break
        if j is None:
            return None
        out.extend(x for x in (norm_candle(c) for c in (j.get("candlesticks") or [])) if x is not None)
        a = b
    return sorted(out, key=lambda c: c["end"])


_TK = re.compile(r'"ticker":\s*"([^"]+)"')


def best_bids(book: dict) -> Tuple[Optional[float], Optional[float]]:
    """(best yes bid, best no bid) in cents from an /orderbook payload (``orderbook`` cents or ``orderbook_fp`` dollars)."""
    ob = book.get("orderbook") if isinstance(book, dict) else None
    ob_fp = book.get("orderbook_fp") if isinstance(book, dict) else None
    yes = no = None
    if isinstance(ob, dict):
        ys = [lv[0] for lv in (ob.get("yes") or []) if lv]
        ns = [lv[0] for lv in (ob.get("no") or []) if lv]
        yes, no = (max(ys) if ys else None), (max(ns) if ns else None)
    elif isinstance(ob_fp, dict):
        ys = [float(lv[0]) * 100 for lv in (ob_fp.get("yes_dollars") or []) if lv]
        ns = [float(lv[0]) * 100 for lv in (ob_fp.get("no_dollars") or []) if lv]
        yes, no = (max(ys) if ys else None), (max(ns) if ns else None)
    return yes, no


def read_recorded_books(store: Path, days: List[str], tickers: set) -> Dict[str, List[tuple]]:
    """Stream the thin_market_depth_capture book files for ``days`` (+- 1 day) and keep, only for ``tickers``, (retrieved ts, yes bid, no bid).
    An 'unchanged' row repeats its ticker's last book. Reuse of the existing capture; nothing is fetched or written."""
    out: Dict[str, List[tuple]] = defaultdict(list)
    last: Dict[str, Tuple[Optional[float], Optional[float]]] = {}
    names = set()
    for d in days:
        t0 = datetime.strptime(d, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
        for k in (-1, 0, 1):
            names.add(day_of(t0 + k * 86400))
    for name in sorted(names):
        f = Path(store) / f"books_{name}.jsonl"
        if not f.exists():
            continue
        with open(f) as fh:
            for line in fh:
                m = _TK.search(line)
                if not m or m.group(1) not in tickers:
                    continue
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ts = parse_ts(r.get("retrieved_utc"))
                if ts is None:
                    continue
                tk = r["ticker"]
                if "book" in r:
                    last[tk] = best_bids(r["book"])
                elif tk not in last:
                    continue
                yb, nb = last[tk]
                out[tk].append((ts.timestamp(), yb, nb))
    for v in out.values():
        v.sort()
    return out


# ---------------------------------------------------------------- per-order evaluation

def evaluate(o: dict, prints: Optional[List[dict]], candles: Optional[List[dict]], books: List[tuple]) -> dict:
    """One order's counterfactual facts. ``prints`` / ``candles`` None = the production read failed (counted, never guessed)."""
    side, lim, t0, t1 = o["side"], float(o["limit"]), o["ts"], o["end"]
    opp = "no" if side == "yes" else "yes"
    r: Dict[str, Any] = {"read_prints": prints is not None, "a_thr": None, "a": None, "b": None, "a_any": None, "touch": None,
                         "markout": None, "markout_why": None, "book_evidence": False}
    near_book = [b for b in books if t0 - BOOK_NEAR_S <= b[0] <= t1 + BOOK_NEAR_S]
    quoted = [c for c in (candles or []) if t0 - 60 <= c["end"] <= t1 + 120 and c["yes_bid"] is not None and c["yes_ask"] is not None]
    r["book_evidence"] = bool(near_book or quoted)
    if prints is not None:
        thr = at = at_any = big = 0
        for p in prints:
            if not (t0 <= p["ts"] <= t1):
                continue
            px = p["yes"] if side == "yes" else p["no"]
            if px > lim:
                continue
            at_any += 1
            if p["taker"] in (None, "", opp):  # the taker bought the other side = sold ours: it hit a resting buy
                at += 1
                thr += 1 if px < lim else 0
                if p["n"] is not None and p["n"] >= o["n"]:
                    big += 1
        r.update(a_thr=thr > 0, a=at > 0, b=big > 0, a_any=at_any > 0)
    in_rest = [c for c in quoted if t0 < c["end"] <= t1 + 60]
    if in_rest:
        c = in_rest[-1]
        bid = c["yes_bid"] if side == "yes" else 100.0 - c["yes_ask"]
        ask = c["yes_ask"] if side == "yes" else 100.0 - c["yes_bid"]
        r["touch"] = "crosses" if ask <= lim else ("inside" if bid < lim else ("at" if bid == lim else "behind"))
        r["touch_c"] = bid - lim
    if candles is None:
        r["markout_why"] = "read_failed"
    else:
        cand = [c for c in candles if c["end"] >= t0 + MARKOUT_S]
        c = cand[0] if cand else None
        if c is None or c["end"] - (t0 + MARKOUT_S) > MARKOUT_MAX_GAP_S:
            r["markout_why"] = "no_candle"
        elif c["yes_bid"] is None or c["yes_ask"] is None:
            r["markout_why"] = "no_quote"
        else:
            bid = c["yes_bid"] if side == "yes" else 100.0 - c["yes_ask"]
            ask = c["yes_ask"] if side == "yes" else 100.0 - c["yes_bid"]
            r["markout"] = (bid + ask) / 2.0 - lim
    return r


# ---------------------------------------------------------------- run

def run(orders_path, policy_path, prod: ProductionPublic, lo_day: str, hi_day: str, per_stratum: int = 6, seconds: float = 780.0,
        thin_store: Optional[Path] = THIN, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    lo = datetime.strptime(lo_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    hi = datetime.strptime(hi_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + 86400
    days = [day_of(lo + i * 86400) for i in range(int((hi - lo) // 86400))]
    population, meta = load_orders(orders_path, policy_path, lo, hi)
    sample = stratified_sample(population, per_stratum)
    by_tk: Dict[str, List[dict]] = defaultdict(list)
    for o in sample:
        by_tk[o["ticker"]].append(o)
    books = read_recorded_books(thin_store, days, set(by_tk)) if thin_store is not None and Path(thin_store).exists() else {}
    budget = Budget(seconds)
    exists: Counter = Counter()
    rows: List[Tuple[dict, dict]] = []
    skipped: Counter = Counter()
    for tk in sorted(by_tk):
        os_ = sorted(by_tk[tk], key=lambda x: x["ts"])
        if not budget.ok():
            skipped["budget_tickers"] += 1
            skipped["budget_orders"] += len(os_)
            continue
        _j, st = prod.get(f"/markets/{tk}")
        exists[st] += 1
        if st != "ok":
            for o in os_:
                rows.append((o, {"read_prints": False, "absent": st == "404", "failed": st == "error"}))
            continue
        wins: List[List[float]] = []  # trades: one call per merged rest window; candles: one span over the ticker's sampled orders
        for o in os_:
            if wins and o["ts"] - wins[-1][1] <= MERGE_GAP_S:
                wins[-1][1] = max(wins[-1][1], o["end"])
            else:
                wins.append([o["ts"], o["end"]])
        prints: Optional[List[dict]] = []
        for a, b in wins:
            got = fetch_trades(prod, tk, a, b, budget)
            if got is None:
                prints = None
                break
            prints.extend(got)
        candles = fetch_candles(prod, tk, os_[0]["ts"] - 60, max(o["end"] for o in os_) + MARKOUT_S + MARKOUT_MAX_GAP_S + 60, budget)
        for o in os_:
            rows.append((o, evaluate(o, prints, candles, books.get(tk, []))))
    return {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "days": days, "population": len(population), "orders_meta": dict(meta),
            "sampled": len(sample), "per_stratum": per_stratum, "rows": rows, "skipped": dict(skipped), "tickers": len(by_tk),
            "books_tickers": len(books), "prod_stats": dict(prod.stats), "exists": dict(exists)}


# ---------------------------------------------------------------- aggregate / render

def match_by_family(rows: List[Tuple[dict, dict]]) -> Dict[str, Counter]:
    out: Dict[str, Counter] = defaultdict(Counter)
    for o, r in rows:
        c = out[o["family"]]
        c["sampled"] += 1
        if r.get("absent"):
            c["absent"] += 1
        elif r.get("failed"):
            c["read_failed"] += 1
        else:
            c["exists"] += 1
            if r.get("book_evidence"):
                c["matched"] += 1
    return out


def counterfactual_families(match: Dict[str, Counter]) -> Dict[str, bool]:
    return {f: (c["sampled"] > 0 and c["matched"] / c["sampled"] >= MATCH_MIN) for f, c in match.items()}


def fill_counts(rows: List[Tuple[dict, dict]]) -> Counter:
    c: Counter = Counter()
    for _o, r in rows:
        if not r.get("book_evidence") or not r.get("read_prints"):
            c["unread"] += 1
            continue
        c["n"] += 1
        for k in ("a_thr", "a", "b", "a_any"):
            c[k] += 1 if r.get(k) else 0
    return c


def _med(xs: List[float]) -> str:
    return "-" if not xs else f"{statistics.median(xs):+.1f}"


def render(res: dict, detail_days: bool = True) -> str:
    match = match_by_family(res["rows"])
    ok_fam = counterfactual_families(match)
    meta = res["orders_meta"]
    L = [LABEL,
         f"production counterfactual fill read {res['read_utc']}  days {res['days'][0]}..{res['days'][-1]}  orders in range {res['population']}  "
         f"sampled {res['sampled']} (<= {res['per_stratum']} per day x family x arm)  tickers {res['tickers']}  recorded-book tickers {res['books_tickers']}",
         f"rest window: {meta.get('logged', 0)} logged cancel, {meta.get('nominal', 0)} nominal ({NOMINAL_REST_S} s, no cancel logged), "
         f"{meta.get('rest_capped', 0)} capped at {MAX_REST_S} s; unusable orders {meta.get('unusable', 0)}; not fetched (budget) "
         f"{res['skipped'].get('budget_orders', 0)}",
         "production getter: board_survey_sports_store.Client (public, unauthenticated, " + bs.API + "); no demo call, no demo fill, no outcome.", "",
         "MATCH (ticker on production AND book evidence: a recorded book +-30 min or a quoted 1-min candle in the rest)",
         "family        sampled exists matched match%  absent read_failed  verdict"]
    for f in sorted(match):
        c = match[f]
        L.append(f"{f:<13} {c['sampled']:>7} {c['exists']:>6} {c['matched']:>7} {_pct(c['matched'], c['sampled']):>6} {c['absent']:>7} "
                 f"{c['read_failed']:>11}  {'counterfactual' if ok_fam[f] else 'no counterfactual'}")
    L += ["", "FILL (share of read orders with a production print during the rest; n and Wilson 95% [lo,hi]; a_thr strictly through, a at or through on the "
          "hitting side, b a print >= our size, a_any ignores taker side)", "family/arm                n  a_thr                a                    b                    a_any"]
    by_fa: Dict[tuple, List[tuple]] = defaultdict(list)
    for o, r in res["rows"]:
        if ok_fam.get(o["family"]):
            by_fa[(o["family"], o["arm"])].append((o, r))
    cells: Dict[str, dict] = {}
    for k in sorted(by_fa):
        c = fill_counts(by_fa[k])
        L.append(f"{k[0] + '/' + k[1]:<22} {c['n']:>4}  " + "  ".join(f"{pct_ci(c[x], c['n']):<20}" for x in ("a_thr", "a", "b", "a_any")).rstrip() +
                 (f"   (unread {c['unread']})" if c["unread"] else ""))
        cells[f"{k[0]}/{k[1]}"] = {x: c[x] for x in ("n", "a_thr", "a", "b", "a_any")}
    fams = {f: {"sampled": match[f]["sampled"], "matched": match[f]["matched"], "counterfactual": ok_fam[f]} for f in sorted(match)}
    L += ["", "TOUCH (production own-side touch vs our limit at the last quoted candle of the rest)",
          "family/arm            n_quoted behind    at inside crosses bid-limit_median_c"]
    for k in sorted(by_fa):
        t = Counter(r.get("touch") for _o, r in by_fa[k] if r.get("touch"))
        L.append(f"{k[0] + '/' + k[1]:<22} {sum(t.values()):>7} {t['behind']:>6} {t['at']:>5} {t['inside']:>6} {t['crosses']:>7} "
                 f"{_med([r['touch_c'] for _o, r in by_fa[k] if r.get('touch_c') is not None]):>12}")
    L += ["", f"MARKOUT (own-side mid of the production 1-min candle at +{MARKOUT_S} s minus our limit, cents; no candle = counted, not filled in)",
          "family/arm            n_markout no_candle no_quote read_failed  med_all  med_flag_a  med_noflag_a (n flag/noflag)"]
    for k in sorted(by_fa):
        rs = [r for _o, r in by_fa[k]]
        m_all = [r["markout"] for r in rs if r.get("markout") is not None]
        m_f = [r["markout"] for r in rs if r.get("markout") is not None and r.get("a")]
        m_n = [r["markout"] for r in rs if r.get("markout") is not None and r.get("a") is False]
        why = Counter(r.get("markout_why") for r in rs if r.get("markout_why"))
        L.append(f"{k[0] + '/' + k[1]:<22} {len(m_all):>9} {why['no_candle']:>9} {why['no_quote']:>8} {why['read_failed']:>11}  {_med(m_all):>7}  "
                 f"{_med(m_f):>10}  {_med(m_n):>12} ({len(m_f)}/{len(m_n)})")
    tail = [f"production calls: {res['prod_stats']}  | exists: {res['exists']}  | skipped: {res['skipped']}",
            "SUMMARY_JSON: " + json.dumps({"read_utc": res["read_utc"], "families": fams, "cells": cells, "sampled": res["sampled"],
                                           "orders": res["population"], "from": res["days"][0], "to": res["days"][-1]}, separators=(",", ":")),
            LABEL]
    day_lines: List[str] = []
    if detail_days:
        day_lines = ["", "FILL per day (family/arm day: n, a, b with Wilson 95%)", "family/arm            day            n  a                    b"]
        by_fad: Dict[tuple, List[tuple]] = defaultdict(list)
        for o, r in res["rows"]:
            if ok_fam.get(o["family"]):
                by_fad[(o["family"], o["arm"], o["day"])].append((o, r))
        for k in sorted(by_fad):
            c = fill_counts(by_fad[k])
            if c["n"]:
                day_lines.append(f"{k[0] + '/' + k[1]:<22} {k[2]} {c['n']:>4}  {pct_ci(c['a'], c['n']):<20} {pct_ci(c['b'], c['n'])}")
    head = "\n".join(L)
    foot = "\n" + "\n".join(tail)
    room = MAX_OUT - len(head) - len(foot) - 120
    body = "\n".join(day_lines)
    if len(body) > room:  # the cap cuts the per-day detail first (counted), never the summary, the label or the JSON line
        kept: List[str] = []
        used = 0
        for ln in day_lines:
            if used + len(ln) + 1 > max(room, 0):
                break
            kept.append(ln)
            used += len(ln) + 1
        body = "\n".join(kept) + f"\n... per-day detail cut: {len(day_lines) - len(kept)} lines omitted (re-run with --from/--to for a narrower span)"
    return head + ("\n" + body if body else "") + foot


# ================================================================ W156.1: placement variants (--variants)
# Everything below is new; 155.2's run() / render() above are not called by it and are not changed by it.

VARIANTS = ("X0", "R20", "R60", "R300", "I60")
VARIANT_NOTE = {"X0": "cross at the touch (pay the ask)", "R20": "rest at the touch 20 s", "R60": "rest at the touch 60 s",
                "R300": "rest at the touch 300 s", "I60": "rest 1 tick inside the touch 60 s"}
REST_S = {"R20": 20, "R60": 60, "R300": 300, "I60": 60}
QUOTE_MAX_AGE_S = 120            # the touch at submit is the last quoted 1-min candle ending at or before submit, at most this old
HORIZONS = (60, 300)             # markouts at +1 min and +5 min
MIN_GAMES_CI = 8                 # under this many games a point is printed with no interval
BOOT_B = 400                     # bootstrap resamples of games (fixed seed per cell, so a re-run prints the same intervals)
VAR_DEFAULT_FROM, VAR_DEFAULT_TO = "2026-11-06", "2026-12-14"   # the arm-order epoch to the day before Look 3 (12-15)
VAR_MAX_TICKERS = 600            # ~4 calls per ticker at 0.3 s each: ~700 s of the 780 s box budget
VAR_SECONDS = 700.0              # leaves the bootstrap and the render room inside the 900 s box timeout


def game_key(ticker: str) -> str:
    """The game segment of the ticker (KXNBASPREAD-26NOV30AAABBB-AAA5 -> 26NOV30AAABBB): spread, total, moneyline and props of one game share it."""
    parts = str(ticker).upper().split("-")
    return parts[1] if len(parts) > 1 else parts[0]


def own_quote(c: dict, side: str) -> Tuple[Optional[float], Optional[float]]:
    """(own-side bid, own-side ask) in cents from a normalised candle; (None, None) when the candle carries no quote."""
    yb, ya = c.get("yes_bid"), c.get("yes_ask")
    if yb is None or ya is None:
        return None, None
    return (yb, ya) if side == "yes" else (100.0 - ya, 100.0 - yb)


def valid_quote(bid: Optional[float], ask: Optional[float]) -> bool:
    """Two-sided and uncrossed: a one-sided or locked book has no mid, so it is not a touch."""
    return bid is not None and ask is not None and bid > 0 and ask < 100 and ask > bid


def quote_at_submit(candles: List[dict], ends: List[float], side: str, t0: float) -> Tuple[Optional[Tuple[float, float]], Optional[str]]:
    """((bid, ask), None) from the last quoted candle ending at or before submit and at most QUOTE_MAX_AGE_S old; (None, why) otherwise.
    Never a later candle: nothing after submit is used to price the order."""
    i = bisect.bisect_right(ends, t0) - 1
    while i >= 0 and t0 - candles[i]["end"] <= QUOTE_MAX_AGE_S:
        bid, ask = own_quote(candles[i], side)
        if bid is not None:
            return ((bid, ask), None) if valid_quote(bid, ask) else (None, "one_sided")
        i -= 1
    return None, "no_candle"


def mid_after(candles: List[dict], ends: List[float], side: str, t: float, dt: float) -> Optional[float]:
    """Own-side mid of the first candle whose period ends at or after t + dt and within MARKOUT_MAX_GAP_S of it; None = no candle (counted)."""
    i = bisect.bisect_left(ends, t + dt)
    if i >= len(ends) or candles[i]["end"] - (t + dt) > MARKOUT_MAX_GAP_S:
        return None
    bid, ask = own_quote(candles[i], side)
    return (bid + ask) / 2.0 if valid_quote(bid, ask) else None


def first_prints(prints: List[dict], side: str, price: float, t0: float, t1: float) -> Tuple[Optional[float], Optional[float]]:
    """(time of the first print STRICTLY THROUGH ``price``, time of the first print AT OR THROUGH it) on the hitting side within [t0, t1].
    Hitting side = the taker bought the other side (it sold ours) or the tape did not say, as in 155.2. Prices compare at 0.01 c."""
    opp = "no" if side == "yes" else "yes"
    p = round(price, 2)
    thr = at = None
    for pr in prints:
        if pr["ts"] < t0 or pr["ts"] > t1 or pr["taker"] not in (None, "", opp):
            continue
        px = round(pr["yes"] if side == "yes" else pr["no"], 2)
        if px < p:
            thr = pr["ts"] if thr is None else min(thr, pr["ts"])
            at = pr["ts"] if at is None else min(at, pr["ts"])
        elif px == p:
            at = pr["ts"] if at is None else min(at, pr["ts"])
    return thr, at


def evaluate_variants(o: dict, prints: Optional[List[dict]], candles: Optional[List[dict]]) -> dict:
    """One order, five placement variants. ``prints`` / ``candles`` None = the production read failed (counted, never guessed)."""
    side, t0 = o["side"], o["ts"]
    r: Dict[str, Any] = {"game": game_key(o["ticker"]), "quote": None, "why": None, "v": {}}
    if candles is None:
        r["why"] = "read_failed"
        return r
    ends = [c["end"] for c in candles]
    q, why = quote_at_submit(candles, ends, side, t0)
    if q is None:
        r["why"] = why
        return r
    bid, ask = q
    mid = (bid + ask) / 2.0
    r["quote"] = {"bid": bid, "ask": ask, "mid": mid}
    for v in VARIANTS:
        if v == "X0":
            price = ask
        elif v == "I60":
            price = bid + 1.0
        else:
            price = bid
        d: Dict[str, Any] = {"price": price, "cost": price - mid, "placeable": True, "thr": None, "at": None, "primary": None, "mk": {}}
        if v == "I60" and price >= ask:
            d["placeable"] = False  # a one-tick spread leaves no room inside the touch: counted, not filled in
            r["v"][v] = d
            continue
        ft: Optional[float] = None
        if v == "X0":
            d["primary"], ft = True, t0  # a taker at the touch; candles carry no depth, so size is assumed, not tested
        elif prints is not None:
            thr_t, at_t = first_prints(prints, side, price, t0, t0 + REST_S[v])
            d["thr"], d["at"] = thr_t is not None, at_t is not None
            d["primary"] = d["thr"] if v != "I60" else d["at"]   # queue priority at the touch; alone at the price inside
            ft = thr_t if v != "I60" else at_t
        for h in HORIZONS:
            if d["primary"] and ft is not None:
                m = mid_after(candles, ends, side, ft, h)
                d["mk"][h] = None if m is None else m - price
        r["v"][v] = d
    return r


def cluster_ci(pairs: List[Tuple[str, float]], key: str, boot: int = BOOT_B) -> Tuple[Optional[float], Optional[float], Optional[float], int]:
    """(mean, lo, hi, games): the mean of the values and a game-clustered 95% percentile bootstrap (games resampled whole, seed fixed by ``key``).
    Fewer than MIN_GAMES_CI games: lo = hi = None. No values: (None, None, None, 0)."""
    if not pairs:
        return None, None, None, 0
    per: Dict[str, List[float]] = {}
    for g, v in pairs:
        a = per.setdefault(g, [0.0, 0])
        a[0] += v
        a[1] += 1
    S = [a[0] for a in per.values()]
    C = [a[1] for a in per.values()]
    G = len(S)
    mean = sum(S) / sum(C)
    if G < MIN_GAMES_CI:
        return mean, None, None, G
    rng = random.Random(key)
    idx = range(G)
    ms = []
    for _ in range(boot):
        pick = rng.choices(idx, k=G)
        ms.append(sum(S[i] for i in pick) / sum(C[i] for i in pick))
    ms.sort()
    return mean, ms[int(0.025 * boot)], ms[int(0.975 * boot) - 1], G


def size_sample(population: List[dict], max_tickers: int, period: str = "week") -> int:
    """The largest per-stratum cap whose sample touches at most ``max_tickers`` distinct tickers (the fetch cost), at least 1. Deterministic."""
    best = 1
    for k in range(1, 61):
        if len({o["ticker"] for o in stratified_sample(population, k, period)}) > max_tickers:
            break
        best = k
    return best


def ticker_order(tickers) -> List[str]:
    """A fixed pseudo-random order, so a wall-clock cut drops tickers evenly across families and arms, not the alphabet's tail."""
    return sorted(tickers, key=lambda t: hashlib.sha1(t.encode()).hexdigest())


def run_variants(orders_path, policy_path, prod: ProductionPublic, lo_day: str, hi_day: str, max_tickers: int = VAR_MAX_TICKERS,
                 seconds: float = VAR_SECONDS, period: str = "week", now: Optional[datetime] = None, family: Optional[str] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    lo = datetime.strptime(lo_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    hi = datetime.strptime(hi_day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + 86400
    population, meta = load_orders(orders_path, policy_path, lo, hi)
    if family:
        population = [o for o in population if o["family"] == family]
    k = size_sample(population, max_tickers, period)
    sample = stratified_sample(population, k, period)
    by_tk: Dict[str, List[dict]] = defaultdict(list)
    for o in sample:
        by_tk[o["ticker"]].append(o)
    budget = Budget(seconds)
    rows: List[Tuple[dict, dict]] = []
    skipped: Counter = Counter()
    horizon = max(REST_S.values()) + max(HORIZONS) + MARKOUT_MAX_GAP_S + 60
    for tk in ticker_order(by_tk):
        os_ = sorted(by_tk[tk], key=lambda x: x["ts"])
        if not budget.ok():
            skipped["budget_tickers"] += 1
            skipped["budget_orders"] += len(os_)
            continue
        candles = fetch_candles(prod, tk, os_[0]["ts"] - QUOTE_MAX_AGE_S - 60, os_[-1]["ts"] + horizon, budget, retry_empty=True)
        prints: Optional[List[dict]] = None
        if candles is not None:  # no candles = no touch = no variant to price: the trades call is not spent
            prints = []
            wins: List[List[float]] = []
            for o in os_:
                if wins and o["ts"] - wins[-1][1] <= MERGE_GAP_S:
                    wins[-1][1] = max(wins[-1][1], o["ts"] + max(REST_S.values()))
                else:
                    wins.append([o["ts"], o["ts"] + max(REST_S.values())])
            for a, b in wins:
                got = fetch_trades(prod, tk, a, b, budget)
                if got is None:
                    prints = None
                    break
                prints.extend(got)
            if prints is not None:
                prints.sort(key=lambda p: p["ts"])
        for o in os_:
            rows.append((o, evaluate_variants(o, prints, candles)))
    return {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "from": lo_day, "to": hi_day, "population": len(population), "orders_meta": dict(meta),
            "sampled": len(sample), "per_stratum": k, "period": period, "max_tickers": max_tickers, "tickers": len(by_tk), "rows": rows,
            "skipped": dict(skipped), "prod_stats": dict(prod.stats), "family": family}


def _fp(m, lo, hi) -> str:
    if m is None:
        return "-"
    return f"{100 * m:.0f}%" + ("" if lo is None else f" [{100 * lo:.0f},{100 * hi:.0f}]")


def _fc(m, lo, hi) -> str:
    if m is None:
        return "-"
    return f"{m:+.1f}" + ("" if lo is None else f" [{lo:+.1f},{hi:+.1f}]")


def variant_cell(rs: List[dict], v: str, key: str) -> dict:
    """Every printed number of one family x arm x variant cell, from the per-order results ``rs`` (placed orders with a quote at submit)."""
    q = [r for r in rs if r["quote"] and r["v"][v]["placeable"]]
    pairs: Dict[str, List[Tuple[str, float]]] = {"cost": [(r["game"], r["v"][v]["cost"]) for r in q]}
    unread = 0
    if v != "X0":
        for name in ("thr", "at"):
            pairs[name] = [(r["game"], 1.0 if r["v"][v][name] else 0.0) for r in q if r["v"][v][name] is not None]
        unread = sum(1 for r in q if r["v"][v]["thr"] is None)
    for h in HORIZONS:
        pairs[f"mk{h}"] = [(r["game"], r["v"][v]["mk"][h]) for r in q if r["v"][v]["primary"] and r["v"][v]["mk"].get(h) is not None]
    ev, ev_excl = [], 0
    for r in q:
        d = r["v"][v]
        if d["primary"] is None or (d["primary"] and d["mk"].get(300) is None):
            ev_excl += 1                      # a read that failed, or a fill with no +5 min candle: counted, not filled in
        else:
            ev.append((r["game"], d["mk"][300] if d["primary"] else 0.0))
    pairs["ev5"] = ev
    out = {"n": len(q), "games": len({r["game"] for r in q}), "unread": unread, "ev_excl": ev_excl,
           "no_room": sum(1 for r in rs if r["quote"] and not r["v"][v]["placeable"])}
    for name, pr in pairs.items():
        out[name] = cluster_ci(pr, f"{key}/{name}")
        out[name + "_n"] = len(pr)
    return out


def sample_table(rows: List[Tuple[dict, dict]]) -> Dict[tuple, Counter]:
    t: Dict[tuple, Counter] = defaultdict(Counter)
    games: Dict[tuple, set] = defaultdict(set)
    for o, r in rows:
        k = (o["family"], o["arm"])
        c = t[k]
        c["sampled"] += 1
        if r["quote"]:
            c["quoted"] += 1
            games[k].add(r["game"])
        else:
            c[r["why"] or "no_candle"] += 1
    for k, g in games.items():
        t[k]["games"] = len(g)
    return t


def render_variants(res: dict) -> str:
    tab = sample_table(res["rows"])
    fam: Dict[str, Counter] = defaultdict(Counter)
    for (f, _a), c in tab.items():
        fam[f]["sampled"] += c["sampled"]
        fam[f]["quoted"] += c["quoted"]
    ok_fam = {f: c["sampled"] > 0 and c["quoted"] / c["sampled"] >= MATCH_MIN for f, c in fam.items()}
    meta = res["orders_meta"]
    L = [LABEL,
         f"production counterfactual PLACEMENT VARIANTS {res['read_utc']}  orders {res['from']}..{res['to']}  in range {res['population']}  "
         f"sampled {res['sampled']} (<= {res['per_stratum']} per {res['period']} x family x arm, sized to <= {res['max_tickers']} tickers)  tickers {res['tickers']}"
         + (f"  family {res['family']} only" if res.get("family") else ""),
         f"not fetched (budget) {res['skipped'].get('budget_orders', 0)} orders; unusable orders {meta.get('unusable', 0)}; "
         f"production calls {res['prod_stats']}",
         "production getter: board_survey_sports_store.Client (public, unauthenticated, " + bs.API + "); no demo call, no demo fill, no outcome.",
         f"touch at submit = last quoted production 1-min candle ending at or before submit (<= {QUOTE_MAX_AGE_S} s old); price vs that mid; cents; buyer pays + .",
         "", "SAMPLE (n per family x arm: sampled, quoted at submit, why not, games)",
         "family/arm                sampled quoted games  no_candle one_sided read_failed  quoted%"]
    for k in sorted(tab):
        c = tab[k]
        L.append(f"{k[0] + '/' + k[1]:<26} {c['sampled']:>6} {c['quoted']:>6} {c['games']:>5} {c['no_candle']:>10} {c['one_sided']:>9} {c['read_failed']:>11}  "
                 f"{_pct(c['quoted'], c['sampled']):>6}")
    L += ["", "FAMILY BAR (quoted at submit >= 50% of sampled, else 'no counterfactual' and no variant row)",
          "family          sampled quoted  quoted%  verdict"]
    for f in sorted(fam):
        L.append(f"{f:<15} {fam[f]['sampled']:>7} {fam[f]['quoted']:>6} {_pct(fam[f]['quoted'], fam[f]['sampled']):>8}  "
                 f"{'counterfactual' if ok_fam[f] else 'no counterfactual'}")
    L += ["", "VARIANTS " + "; ".join(f"{v} = {VARIANT_NOTE[v]}" for v in VARIANTS),
          "thr = a print STRICTLY through our price on the hitting side (queue-safe fill); at+ = at or through (the at-price print may have gone to "
          "the queue ahead of us); cost = our price minus the mid at submit; mk1 / mk5 = own-side mid at fill + 1 / 5 min minus our price, over "
          "primary fills (R: thr; I60: at+; X0: every quoted order); ev5 = mean mk5 per quoted order, an unfilled order counting 0. "
          f"[95% game-clustered bootstrap; no interval under {MIN_GAMES_CI} games]",
          "family/arm   var  n_q  games  thr                at+                cost               mk1 (n)                 mk5 (n)                 ev5"]
    cells: Dict[str, dict] = {}
    by_fa: Dict[tuple, List[dict]] = defaultdict(list)
    for o, r in res["rows"]:
        if ok_fam.get(o["family"]):
            by_fa[(o["family"], o["arm"])].append(r)
    var_lines: List[str] = []
    for k in sorted(by_fa):
        for v in VARIANTS:
            c = variant_cell(by_fa[k], v, f"{k[0]}/{k[1]}/{v}")
            cells[f"{k[0]}/{k[1]}/{v}"] = {"n": c["n"], "games": c["games"]}
            thr = "(taker; size assumed)" if v == "X0" else _fp(*c["thr"][:3])
            at = "" if v == "X0" else _fp(*c["at"][:3])
            tail = f"  (unread {c['unread']})" if c["unread"] else ""
            tail += f"  (no_room {c['no_room']})" if c["no_room"] else ""
            tail += f"  (ev excl {c['ev_excl']})" if c["ev_excl"] else ""
            var_lines.append(f"{k[0] + '/' + k[1]:<18} {v:<4} {c['n']:>4} {c['games']:>6}  {thr:<18} {at:<18} {_fc(*c['cost'][:3]):<18} "
                             f"{_fc(*c['mk60'][:3])} ({c['mk60_n']}){'':<3} {_fc(*c['mk300'][:3])} ({c['mk300_n']}){'':<3} {_fc(*c['ev5'][:3])}{tail}")
    tail_lines = [f"skipped: {res['skipped']}",
                  "SUMMARY_JSON: " + json.dumps({"read_utc": res["read_utc"], "mode": "variants", "from": res["from"], "to": res["to"],
                                                 "orders": res["population"], "sampled": res["sampled"], "per_stratum": res["per_stratum"],
                                                 "families": {f: {"sampled": fam[f]["sampled"], "quoted": fam[f]["quoted"], "counterfactual": ok_fam[f]}
                                                              for f in sorted(fam)},
                                                 "cells": {f"{k[0]}/{k[1]}": {"sampled": tab[k]["sampled"], "quoted": tab[k]["quoted"], "games": tab[k]["games"]}
                                                           for k in sorted(tab)}}, separators=(",", ":")),
                  LABEL]
    head = "\n".join(L)
    foot = "\n" + "\n".join(tail_lines)
    room = MAX_OUT - len(head) - len(foot) - 160
    body = "\n".join(var_lines)
    if len(body) > room:  # the cap cuts variant rows from the end (counted), never the sample table, the label or the JSON line
        kept: List[str] = []
        used = 0
        for ln in var_lines:
            if used + len(ln) + 1 > max(room, 0):
                break
            kept.append(ln)
            used += len(ln) + 1
        body = "\n".join(kept) + f"\n... variant rows cut by the output cap: {len(var_lines) - len(kept)} lines omitted (re-run with --family for one family)"
    return head + "\n" + body + foot


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--policy", type=Path, default=POLICY)
    ap.add_argument("--thin", type=Path, default=THIN)
    ap.add_argument("--from", dest="lo", default=None)
    ap.add_argument("--to", dest="hi", default=None)
    ap.add_argument("--per-stratum", type=int, default=6)
    ap.add_argument("--seconds", type=float, default=None, help="wall-clock budget for the production fetches (box timeout is 900 s); 780 s, 700 s with --variants")
    ap.add_argument("--no-detail-days", action="store_true")
    ap.add_argument("--variants", action="store_true", help="W156.1: the placement-variant table (cross / rest 20, 60, 300 s / one tick inside) instead of 155.2's read")
    ap.add_argument("--max-tickers", type=int, default=VAR_MAX_TICKERS, help="--variants: size the sample to at most this many tickers")
    ap.add_argument("--family", default=None, help="--variants: one market family only (spread, total, moneyline, ...)")
    a = ap.parse_args(argv)
    if a.variants:
        res = run_variants(a.orders, a.policy, ProductionPublic(), a.lo or VAR_DEFAULT_FROM, a.hi or VAR_DEFAULT_TO, a.max_tickers,
                           a.seconds or VAR_SECONDS, family=a.family)
        print(render_variants(res))
    else:
        print(render(run(a.orders, a.policy, ProductionPublic(), a.lo or DEFAULT_FROM, a.hi or DEFAULT_TO, a.per_stratum, a.seconds or 780.0, a.thin),
                     not a.no_detail_days))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
