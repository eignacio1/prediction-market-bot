#!/usr/bin/env python3
"""W155.1 (GG-2073): where did the DEMO venue's resting liquidity at our prices go, and was it us? READ-ONLY, counts only.

Three questions, each with the test that separates the candidate causes (the cause is named from the printed numbers, never in this code):

  CROSSING   (ledger + demo fills, no tape) Our arm orders are priced from the PRODUCTION touch: demo_fill_policy.decide ->
             client.get_market_book -> an unauthenticated _get -> production (T-114), so ``book_at_submit`` is production's book. A buy
             at production's best bid that fills as TAKER hit a demo ask at or below that price: the demo book sat on the far side of
             production's. Per day: fill price vs our limit and vs production's own-side ask, fill price bands, fill sizes.
  SNAPSHOT   (authenticated demo books, NOW only: Kalshi keeps no book history; order age and owner are not exposed and are not inferred)
             open markets in our families, split traded-by-us x listed-after-12-02. Per cell: two-sided share, spread, size at the touch,
             depth in the top 3 levels, and (production counterfactual) how many of our would-be production-priced buys would cross the
             demo book now.
  TAPE       (authenticated demo /markets/trades, back in time) per day, tickers we traded heavily vs same-family tickers we never traded:
             prints, contracts, median print size, extreme-price share; and OUR taker contracts as a share of every print on a ticker.

What the candidate causes predict (read the numbers against these):
  production-priced crossing  taker fills with fill < limit and production ask >> fill: the demo book was not production's; the crossing
                              stops when the demo asks move up to or past production's bid, shown by SNAPSHOT crossable-now ~ 0.
  venue-wide withdrawal       prints on never-traded tickers fall over the same days as ours; thin books in the never-traded cells.
  we depleted it              our taker share of all prints on traded tickers is near 1 while never-traded tickers keep printing and keep
                              deep books; new listings are deep too.
The public API has no counterparty field and no order age: who posted the liquidity is NOT answerable here; a market maker and real flow
look the same. Size and price-band signatures are reported and labelled inference.

Production is a separate exchange: its numbers are COUNTERFACTUAL (GG-527), in no E1-E3 or H-EXEC-4 row. Demo getters are ALWAYS authenticated,
the production getter ALWAYS unauthenticated; neither falls back to the other. Counts only: no settlement, outcome or P&L (rule 3).
Streams; small tuples; peak <= 60 MB (printed); a wall-clock budget bounds the sampled sections and every skip is a printed number."""
from __future__ import annotations

import argparse
import json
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

import demo_fill_counterparty_read as dfc  # noqa: E402  (read-only reuse: Budget, fetch_trades, norm_trade, cents_of, own_cents, make_getters)
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402  (touch_of)
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402  (pull_fills)
from prediction_market_bot.c5_execution.placement.join import EPOCH  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
MAX_OUT = 55_000
DEFAULT_FROM, DEFAULT_TO = "2026-11-25", "2026-12-08"      # CROSSING days
TAPE_FROM, TAPE_TO = "2026-11-25", "2026-12-02"            # TAPE days (the block's window)
NEW_AFTER = "2026-12-02"                                   # a listing opened after the END of this day is "new"
BANDS = ((0, 5), (6, 20), (21, 50), (51, 80), (81, 94), (95, 100))
FAMILY_SERIES_CAP = 20


def _ts(day: str, end: bool = False) -> float:
    return datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() + (86400 if end else 0)


def days_between(lo: str, hi: str) -> List[str]:
    out, t = [], _ts(lo)
    while t < _ts(hi, True):
        out.append(dfc.day_of(t))
        t += 86400
    return out


def _med(v) -> Optional[float]:
    v = [x for x in v if x is not None]
    return round(statistics.median(v), 2) if v else None


def spread_pick(items: List, k: int) -> List:
    """Deterministic evenly spaced sample of at most k from a sorted list (the same rule every run)."""
    items = sorted(items)
    if k <= 0 or len(items) <= k:
        return items[:max(k, 0)] if k > 0 else []
    step = len(items) / k
    return [items[int(i * step)] for i in range(k)]


# ---------------------------------------------------------------- orders (streamed)

def load_orders(path, lo: float, hi: float) -> Tuple[List[dict], set, Counter]:
    """Placed post-epoch arm orders inside [lo, hi] slimmed (id, ts, day, ticker, side, own-side cents, book_at_submit = PRODUCTION touch),
    the set of EVERY ticker we ever placed an order on, and orders per ticker inside the window. One streaming pass."""
    kept: List[dict] = []
    ever: set = set()
    per_tk: Counter = Counter()
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict) or r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id") or not r.get("ticker"):
                continue
            t = parse_ts(r.get("ts"))
            if t is None or t < EPOCH:
                continue
            ever.add(str(r["ticker"]))
            ts = t.timestamp()
            e = dfc._f(r.get("entry_price"))
            if e is None or r.get("side") not in ("yes", "no") or not (lo <= ts <= hi):
                continue
            per_tk[str(r["ticker"])] += 1
            b = r.get("book_at_submit")
            kept.append({"id": str(r["order_id"]), "ts": ts, "day": dfc.day_of(ts), "ticker": str(r["ticker"]), "side": r["side"],
                         "cents": round(e * 100), "book": b if isinstance(b, dict) else None})
    return kept, ever, per_tk


# ---------------------------------------------------------------- CROSSING

def band_of(c: int) -> str:
    for lo, hi in BANDS:
        if lo <= c <= hi:
            return f"{lo}-{hi}"
    return "?"


def crossing_by_day(orders: List[dict], fills: List[dict], days: List[str]) -> Dict[str, dict]:
    by_id = {o["id"]: o for o in orders}
    out = {d: {"orders": 0, "at_prod_bid": 0, "with_book": 0, "fills": 0, "taker": 0, "improved": 0, "impr_c": [], "ask_minus_fill_c": [],
               "bid_minus_fill_c": [], "fill_n": [], "bands": Counter(), "taker_bands": Counter()} for d in days}
    for o in orders:
        r = out.get(o["day"])
        if r is None:
            continue
        r["orders"] += 1
        tch = fc.touch_of({"book_at_submit": o["book"], "side": o["side"], "entry_price": o["cents"] / 100.0})
        if tch is not None:
            r["with_book"] += 1
            r["at_prod_bid"] += 1 if tch["offset_ticks"] == 0 else 0
    for f in fills:
        o = by_id.get(str(f.get("order_id")))
        if o is None or o["day"] not in out:
            continue
        r = out[o["day"]]
        fc_ = dfc.own_cents(o["side"], dfc.cents_of(f, "yes_price"), dfc.cents_of(f, "no_price"))
        if fc_ is None:
            continue
        r["fills"] += 1
        taker = bool(f.get("is_taker"))
        r["taker"] += 1 if taker else 0
        n = dfc._f(f.get("count_fp")) if f.get("count_fp") is not None else dfc._f(f.get("count"))
        if n is not None:
            r["fill_n"].append(n)
        r["bands"][band_of(fc_)] += 1
        if taker:
            r["taker_bands"][band_of(fc_)] += 1
        r["improved"] += 1 if fc_ < o["cents"] else 0
        r["impr_c"].append(o["cents"] - fc_)
        tch = fc.touch_of({"book_at_submit": o["book"], "side": o["side"], "entry_price": o["cents"] / 100.0})
        if tch is not None:
            r["ask_minus_fill_c"].append(round(tch["ask"] * 100) - fc_)
            r["bid_minus_fill_c"].append(round(tch["bid"] * 100) - fc_)
    return out


# ---------------------------------------------------------------- SNAPSHOT

def parse_book(raw: dict) -> Tuple[List[Tuple[int, float]], List[Tuple[int, float]]]:
    """(yes bid levels, no bid levels) as (cents, size). Accepts the orderbook_fp dollars shape and the legacy integer-cents shape."""
    ob = raw.get("orderbook_fp") or raw.get("orderbook") or raw
    if not isinstance(ob, dict):
        return [], []

    def conv(side_d: str, side_c: str):
        if side_d in ob:
            rows = [(round(float(p) * 100), float(s)) for p, s in (ob.get(side_d) or []) if s]
        else:
            rows = [(round(float(p)), float(s)) for p, s in (ob.get(side_c) or []) if s]
        return rows
    try:
        return conv("yes_dollars", "yes"), conv("no_dollars", "no")
    except (TypeError, ValueError):
        return [], []


def book_metrics(yes: List[Tuple[int, float]], no: List[Tuple[int, float]]) -> dict:
    if not yes or not no:
        return {"two_sided": False, "has_yes_bid": bool(yes), "has_no_bid": bool(no)}
    yb = max(p for p, _ in yes)
    nb = max(p for p, _ in no)
    ya = 100 - nb

    def depth(levels):
        top = sorted({p for p, _ in levels}, reverse=True)[:3]
        return sum(s for p, s in levels if p in top)
    return {"two_sided": True, "yes_bid": yb, "yes_ask": ya, "spread": ya - yb, "bid_size": sum(s for p, s in yes if p == yb),
            "ask_size": sum(s for p, s in no if p == nb), "depth_yes3": depth(yes), "depth_no3": depth(no), "crossed": ya <= yb}


def prod_touch(prod_get: Callable, ticker: str) -> Optional[Tuple[int, int]]:
    ok, d = prod_get("/markets/" + ticker, None)
    if not ok or not isinstance(d, dict):
        return None
    raw = d.get("market", d) or {}
    b, a = dfc.cents_of(raw, "yes_bid"), dfc.cents_of(raw, "yes_ask")
    if not b or not a or a <= b or b > 100 or a > 100:
        return None
    return b, a


def list_markets(get: Callable, series: str, params: dict, stats: Counter, budget, max_pages: int = 2) -> List[dict]:
    """Slim market rows (ticker, open_ts, close_ts) of one series; a failed call is counted, never guessed."""
    out: List[dict] = []
    cursor = None
    for _ in range(max_pages):
        if not budget.ok():
            stats["skipped_budget"] += 1
            break
        p = {"series_ticker": series, "limit": 1000, **params}
        if cursor:
            p["cursor"] = cursor
        ok, d = get("/markets", p)
        if not ok or not isinstance(d, dict):
            stats["list_failed"] += 1
            stats["last_error"] = str(d)[:120]
            break
        stats["list_calls"] += 1
        for m in d.get("markets") or []:
            if not m.get("ticker"):
                continue
            o = parse_ts(m.get("open_time") or m.get("created_time"))
            c = parse_ts(m.get("close_time"))
            out.append({"ticker": str(m["ticker"]), "open_ts": o.timestamp() if o else None, "close_ts": c.timestamp() if c else None})
        cursor = d.get("cursor")
        time.sleep(0.05)
        if not cursor or not d.get("markets"):
            break
    return out


def snapshot_now(demo_get: Callable, prod_get: Callable, series: List[str], traded_ever: set, per_cell: int, budget, stats: Counter,
                 pstats: Counter, new_after_ts: float) -> dict:
    cells: Dict[str, List[str]] = defaultdict(list)
    for s in series:
        for m in list_markets(demo_get, s, {"status": "open"}, stats, budget):
            if m["open_ts"] is None:
                cells["unknown_open_time"].append(m["ticker"])
                continue
            cells[("traded" if m["ticker"] in traded_ever else "never") + ("_new" if m["open_ts"] > new_after_ts else "_old")].append(m["ticker"])
    out = {}
    for name in ("never_old", "never_new", "traded_old", "traded_new", "unknown_open_time"):
        tks = spread_pick(cells.get(name, []), per_cell)
        mets, cross_yes, cross_no, cmp_n, prices_missing = [], 0, 0, 0, 0
        for tk in tks:
            if not budget.ok():
                stats["skipped_budget"] += 1
                break
            ok, d = demo_get("/markets/" + tk + "/orderbook", None)
            time.sleep(0.05)
            if not ok or not isinstance(d, dict):
                stats["book_failed"] += 1
                stats["last_error"] = str(d)[:120]
                continue
            stats["book_calls"] += 1
            y, n = parse_book(d)
            m = book_metrics(y, n)
            mets.append(m)
            pt = prod_touch(prod_get, tk)
            pstats["calls"] += 1
            time.sleep(0.05)
            if pt is None or not m.get("two_sided"):
                prices_missing += 1
                continue
            cmp_n += 1
            cross_yes += 1 if m["yes_ask"] <= pt[0] else 0      # a YES buy at production's best bid meets the demo ask
            cross_no += 1 if m["yes_bid"] >= pt[1] else 0       # a NO buy at production's best NO bid meets the demo NO ask
        two = [m for m in mets if m["two_sided"]]
        out[name] = {"listed": len(cells.get(name, [])), "sampled": len(tks), "books_read": len(mets), "two_sided": len(two),
                     "one_sided_or_empty": len(mets) - len(two), "spread_med": _med([m["spread"] for m in two]),
                     "bid_size_med": _med([m["bid_size"] for m in two]), "ask_size_med": _med([m["ask_size"] for m in two]),
                     "depth_yes3_med": _med([m["depth_yes3"] for m in two]), "depth_no3_med": _med([m["depth_no3"] for m in two]),
                     "vs_production_n": cmp_n, "crossable_yes_now": cross_yes, "crossable_no_now": cross_no}
    return out


# ---------------------------------------------------------------- TAPE

def tape_group(get: Callable, tickers: List[str], lo: float, hi: float, days: List[str], stats: Counter, budget,
               ours: Dict[str, Dict[str, List[float]]]) -> dict:
    """Per day: prints, contracts, median print size, extreme-price share over a ticker group; per ticker: our taker contracts / print contracts."""
    per_day = {d: {"prints": 0, "contracts": 0.0, "sizes": [], "extreme": 0, "tickers_printing": set()} for d in days}
    shares: List[float] = []
    read = failed = fills_no_prints = with_print = 0
    for tk in tickers:
        tr = dfc.fetch_trades(get, tk, lo, hi, stats, budget, max_pages=5)
        if tr is None:
            failed += 1
            continue
        read += 1
        total = 0.0
        for t in tr:
            d = dfc.day_of(t["ts"])
            r = per_day.get(d)
            if r is None:
                continue
            n = t["n"] or 0.0
            r["prints"] += 1
            r["contracts"] += n
            if len(r["sizes"]) < 5000:
                r["sizes"].append(n)
            r["extreme"] += 1 if (t["yes"] <= 5 or t["yes"] >= 95) else 0
            r["tickers_printing"].add(tk)
            total += n
        if total > 0:
            with_print += 1
        mine = sum(sum(v) for v in (ours.get(tk) or {}).values())
        if total > 0:
            shares.append(min(mine / total, 9.99))
        elif mine > 0:
            fills_no_prints += 1
    rows = {d: {"tickers_printing": len(r["tickers_printing"]), "prints": r["prints"], "contracts": round(r["contracts"]),
                "size_med": _med(r["sizes"]), "extreme_share": round(r["extreme"] / r["prints"], 3) if r["prints"] else None}
            for d, r in per_day.items()}
    return {"tickers": len(tickers), "read": read, "failed": failed, "with_print": with_print, "days": rows,
            "our_taker_share": {"n": len(shares), "median": _med(shares), "ge_0_9": sum(1 for s in shares if s >= 0.9),
                                "lt_0_1": sum(1 for s in shares if s < 0.1)} if ours else None,
            "our_fill_tickers_without_a_print": fills_no_prints}


def our_taker_contracts(fills: List[dict], orders_by_id: Dict[str, dict]) -> Dict[str, Dict[str, List[float]]]:
    """ticker -> day -> [our TAKER fill contracts]; our maker fills are not counted (we were not the one taking resting liquidity)."""
    out: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
    for f in fills:
        if not f.get("is_taker"):
            continue
        t = parse_ts(f.get("created_time"))
        n = dfc._f(f.get("count_fp")) if f.get("count_fp") is not None else dfc._f(f.get("count"))
        tk = f.get("ticker") or (orders_by_id.get(str(f.get("order_id"))) or {}).get("ticker")
        if t is not None and n is not None and tk:
            out[str(tk)][dfc.day_of(t.timestamp())].append(n)
    return out


# ---------------------------------------------------------------- the whole read

def run(orders_path, demo_get: Callable, prod_get: Callable, lo: str = DEFAULT_FROM, hi: str = DEFAULT_TO,
        tape_lo: str = TAPE_FROM, tape_hi: str = TAPE_TO, seconds: float = 700.0, per_cell: int = 25, heavy: int = 40, untraded: int = 40) -> dict:
    budget = dfc.Budget(seconds)
    days, tdays = days_between(lo, hi), days_between(tape_lo, tape_hi)
    wlo, whi = _ts(min(lo, tape_lo)), _ts(max(hi, tape_hi), True)
    orders, ever, per_tk = load_orders(orders_path, wlo, whi)
    by_id = {o["id"]: o for o in orders}
    pf = fj.pull_fills(demo_get, set(by_id))
    fills = pf["fills"]
    res: Dict[str, object] = {"read_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "days": days, "tape_days": tdays,
                              "orders_in_window": len(orders), "tickers_ever_traded": len(ever),
                              "fills_pull": {k: pf[k] for k in ("n_total", "pages", "complete", "error")}}
    res["crossing"] = crossing_by_day(orders, fills, days)
    stats, pstats = Counter(), Counter()
    fam = Counter(o["ticker"].split("-")[0] for o in orders if o["day"] in tdays or o["day"] >= NEW_AFTER)
    series = [s for s, _ in fam.most_common(FAMILY_SERIES_CAP)]
    res["series"] = series
    res["snapshot"] = snapshot_now(demo_get, prod_get, series, ever, per_cell, budget, stats, pstats, _ts(NEW_AFTER, True))
    tape_orders = [o for o in orders if o["day"] in tdays]
    tick_ct = Counter(o["ticker"] for o in tape_orders)
    heavy_tks = [t for t, _ in sorted(tick_ct.items(), key=lambda kv: (-kv[1], kv[0]))[:heavy]]
    closed: List[str] = []
    for s in series:
        for m in list_markets(demo_get, s, {"min_close_ts": int(_ts(tape_lo)), "max_close_ts": int(_ts(tape_hi, True)) + 86400}, stats, budget):
            if m["ticker"] not in ever:
                closed.append(m["ticker"])
    never_tks = spread_pick(closed, untraded)
    ours = our_taker_contracts(fills, by_id)
    tlo, thi = _ts(tape_lo), _ts(tape_hi, True)
    res["tape_traded"] = tape_group(demo_get, heavy_tks, tlo, thi, tdays, stats, budget, ours)
    res["tape_never"] = tape_group(demo_get, never_tks, tlo, thi, tdays, stats, budget, {})
    res["never_traded_listed"] = len(set(closed))
    res["demo_stats"], res["prod_stats"] = dict(stats), dict(pstats)
    return res


def render(res: dict) -> str:
    L = [f"demo liquidity read {res['read_utc']}  crossing days {res['days'][0]}..{res['days'][-1]}  tape days {res['tape_days'][0]}..{res['tape_days'][-1]}",
         f"orders in window {res['orders_in_window']}  tickers ever traded {res['tickers_ever_traded']}  fills pull {res['fills_pull']}",
         "demo = DEMO base URL, authenticated GETs. production = separate exchange, COUNTERFACTUAL (GG-527), in no E1-E3 row.", ""]
    L += ["CROSSING (our price = the PRODUCTION touch at submit; fills from the demo endpoint; cents, own side)",
          "day         orders at_prod_bid fills taker improved% impr_med ask-fill_med bid-fill_med fill_n_med  fill bands (taker fills)"]
    for d in res["days"]:
        r = res["crossing"][d]
        imp = f"{round(100 * r['improved'] / r['fills'])}%" if r["fills"] else "-"
        L.append(f"{d}  {r['orders']:>6} {r['at_prod_bid']:>10} {r['fills']:>5} {r['taker']:>5} {imp:>8} {str(_med(r['impr_c'])):>8} "
                 f"{str(_med(r['ask_minus_fill_c'])):>12} {str(_med(r['bid_minus_fill_c'])):>12} {str(_med(r['fill_n'])):>11}  "
                 + " ".join(f"{k}:{v}" for k, v in sorted(r["taker_bands"].items())))
    L += ["", "SNAPSHOT NOW (authenticated demo order books; 'new' = listed after " + NEW_AFTER + "; production comparison is counterfactual)",
          "cell               listed sampled read two_sided empty/1side spread bid_sz ask_sz depth_yes3 depth_no3 | vs_prod crossable_yes crossable_no"]
    for name, c in res["snapshot"].items():
        L.append(f"{name:<18} {c['listed']:>6} {c['sampled']:>7} {c['books_read']:>4} {c['two_sided']:>9} {c['one_sided_or_empty']:>10} "
                 f"{str(c['spread_med']):>6} {str(c['bid_size_med']):>6} {str(c['ask_size_med']):>6} {str(c['depth_yes3_med']):>10} "
                 f"{str(c['depth_no3_med']):>9} | {c['vs_production_n']:>7} {c['crossable_yes_now']:>13} {c['crossable_no_now']:>12}")
    for key, title in (("tape_traded", "TAPE traded heavily (demo prints, all participants)"),
                       ("tape_never", f"TAPE same-family tickers we NEVER traded ({res.get('never_traded_listed')} listed; sample)")):
        g = res[key]
        L += ["", f"{title}: tickers {g['tickers']} read {g['read']} failed {g['failed']} with a print {g['with_print']}",
              "day         tickers_printing prints contracts size_med extreme(<=5|>=95)"]
        for d in res["tape_days"]:
            r = g["days"][d]
            L.append(f"{d}  {r['tickers_printing']:>16} {r['prints']:>6} {r['contracts']:>9} {str(r['size_med']):>8} {str(r['extreme_share']):>16}")
        if g.get("our_taker_share"):
            s = g["our_taker_share"]
            L.append(f"our TAKER contracts / all print contracts per ticker: n {s['n']} median {s['median']} >=0.9: {s['ge_0_9']} <0.1: {s['lt_0_1']}; "
                     f"tickers where we filled but the tape shows no print: {g['our_fill_tickers_without_a_print']}")
    L += ["", f"demo calls: {res['demo_stats']}", f"production calls: {res['prod_stats']}",
          "Not answerable from the API: who posted the liquidity, and how long an order had rested. Sizes and price bands are inference only."]
    return "\n".join(L)[:MAX_OUT]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--from", dest="lo", default=DEFAULT_FROM)
    ap.add_argument("--to", dest="hi", default=DEFAULT_TO)
    ap.add_argument("--tape-from", default=TAPE_FROM)
    ap.add_argument("--tape-to", default=TAPE_TO)
    ap.add_argument("--seconds", type=float, default=700.0, help="wall-clock budget for the sampled sections (box timeout is 900 s)")
    ap.add_argument("--per-cell", type=int, default=25)
    a = ap.parse_args(argv)
    demo_get, prod_get, why = dfc.make_getters()
    if demo_get is None:
        print("demo_liquidity_read: " + why)
        return 1
    print(render(run(a.orders, demo_get, prod_get, a.lo, a.hi, a.tape_from, a.tape_to, a.seconds, a.per_cell)))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
