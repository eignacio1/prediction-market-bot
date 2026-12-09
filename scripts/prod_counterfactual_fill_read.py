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
Kalshi's live / historical tier cut for older markets is tried in both paths and counted when both fail."""
from __future__ import annotations

import argparse
import json
import math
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


def stratified_sample(orders: List[dict], per_stratum: int) -> List[dict]:
    """Deterministic: per (day, family, arm) the orders sorted by (ts, id), evenly spaced, at most ``per_stratum``. No randomness, no outcome."""
    strata: Dict[tuple, List[dict]] = defaultdict(list)
    for o in orders:
        strata[(o["day"], o["family"], o["arm"])].append(o)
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


def fetch_candles(prod: ProductionPublic, ticker: str, t0: float, t1: float, budget: Budget) -> Optional[List[dict]]:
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
            j, _st = prod.get(path, start_ts=a, end_ts=b, period_interval=1)
            if j is not None:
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


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--policy", type=Path, default=POLICY)
    ap.add_argument("--thin", type=Path, default=THIN)
    ap.add_argument("--from", dest="lo", default=DEFAULT_FROM)
    ap.add_argument("--to", dest="hi", default=DEFAULT_TO)
    ap.add_argument("--per-stratum", type=int, default=6)
    ap.add_argument("--seconds", type=float, default=780.0, help="wall-clock budget for the production fetches (box timeout is 900 s)")
    ap.add_argument("--no-detail-days", action="store_true")
    a = ap.parse_args(argv)
    print(render(run(a.orders, a.policy, ProductionPublic(), a.lo, a.hi, a.per_stratum, a.seconds, a.thin), not a.no_detail_days))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
