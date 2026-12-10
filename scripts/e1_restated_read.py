#!/usr/bin/env python3
"""W157.3: E1 restated from the DEMO venue's own records, plus the earned leaf's taker question. READ-ONLY, counts and prices only
(COMMON_RULES_W157 rule 3: no settlement, outcome, markout or P&L is read or joined). Streams; keeps counters and small tuples; peak <= 60 MB.

Part 1  E1 PER BOOK (family) x DAY since the epoch, every number from authenticated demo GETs:
          /portfolio/orders  -> placed, filled (fill_count > 0), cancelled (canceled / expired with no fill), still resting, other
          /portfolio/fills   -> fill rows, taker rows, contracts, taker contracts
        Both pulls print the OLDEST row the venue still returns (the demo API drops old orders, W115.2): days before that horizon are
        unmeasured on that endpoint and say so. Beside them, the LOCAL arm-order log's placed count per day x family (labelled local), so a
        reader sees where the venue and our own log differ. Production is never read in this part.
Part 2  EARNED LEAF (NFL|NFL_SPREAD|T3|4|down, RIDE, placement earned_leaf_taker), since the taker's own NOT_BEFORE (2026-12-08T10:00Z):
        its skip / placed counts from the local log (GG-1935), its placed orders with the venue's order status and fill rows, and the DEMO book
        NOW for its tickers and for every open NFL spread market (the superset): resting size at or through the price a taker order pays,
        where that price is the PRODUCTION far touch (T-114: the order path reads production's book). The demo book at submit time was never
        recorded (book_at_submit is production's), so 'at submit' is not claimed: only 'now', labelled.
Output: text, then ONE line  E1_JSON: {...}  for the Thursday readback to print (`--from-result FILE` extracts it)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_model as fm  # noqa: E402
from prediction_market_bot.c5_execution.placement.join import EPOCH  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
MAX_OUT = 55_000
JSON_TAG = "E1_JSON: "
SCHEMA = "e1_restated/1"
FILLED_STATUS = frozenset({"executed", "filled"})
CANCEL_STATUS = frozenset({"canceled", "cancelled", "expired"})
SPREAD_SERIES = "KXNFLSPREAD"
PER_COLS = ["day", "family", "placed", "filled", "cancelled", "resting", "other", "fill_rows", "taker_rows", "contracts", "taker_contracts",
            "local_placed"]
LABEL = ("Every number below is a demo venue record (authenticated GETs) unless it says LOCAL (our own arm-order log) or PRODUCTION "
         "(separate exchange, counterfactual, GG-527). No settlement, outcome or P&L is read.")


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def fam_of_ticker(tk) -> str:
    return fm.family_of(str(tk or "").split("-")[0])


def qty(row: dict, base: str) -> float:
    """Contracts from ``<base>_fp`` (decimal string) or the legacy integer field; 0 when absent."""
    v = _f(row.get(base + "_fp"))
    if v is None:
        v = _f(row.get(base))
    return v or 0.0


def _page(get: Callable, path: str, key: str, params: dict, cursor: Optional[str], tries: int = 3):
    p = {"limit": 1000, **params}
    if cursor:
        p["cursor"] = cursor
    for i in range(tries):
        ok, data = get(path, params=p, authenticated=True)
        if ok and isinstance(data, dict):
            return data.get(key) or [], data.get("cursor"), None
        time.sleep(1.0 * (i + 1))
    return [], None, str(data)[:200]


def new_ledger() -> dict:
    return {"orders": defaultdict(Counter), "fills": defaultdict(Counter), "o_oldest": None, "o_newest": None, "o_n": 0, "o_pages": 0,
            "o_complete": False, "o_error": None, "f_oldest": None, "f_newest": None, "f_n": 0, "f_pages": 0, "f_complete": False,
            "f_error": None, "leaf_orders": {}, "leaf_fills": defaultdict(list)}


def _bounds(cur_lo, cur_hi, t):
    return (t if cur_lo is None or t < cur_lo else cur_lo), (t if cur_hi is None or t > cur_hi else cur_hi)


def add_order(led: dict, o: dict, since_ts: float, leaf_ids: set) -> None:
    t = parse_ts(o.get("created_time"))
    if t is None:
        return
    led["o_n"] += 1
    led["o_oldest"], led["o_newest"] = _bounds(led["o_oldest"], led["o_newest"], t)
    if t.timestamp() < since_ts:
        return
    key = (day_of(t.timestamp()), fam_of_ticker(o.get("ticker")))
    c = led["orders"][key]
    st = str(o.get("status") or "").lower()
    n_fill = qty(o, "fill_count")
    c["placed"] += 1
    if n_fill > 0:
        c["filled"] += 1
        c["contracts_filled"] += n_fill
        c["taker_contracts"] += qty(o, "taker_fill_count")
    elif st in CANCEL_STATUS:
        c["cancelled"] += 1
    elif st == "resting":
        c["resting"] += 1
    else:
        c["other"] += 1
    if str(o.get("order_id")) in leaf_ids:
        led["leaf_orders"][str(o["order_id"])] = {"status": st, "fill_count": n_fill, "initial_count": qty(o, "initial_count")}


def add_fill(led: dict, f: dict, since_ts: float, leaf_ids: set) -> None:
    t = parse_ts(f.get("created_time"))
    if t is None:
        return
    led["f_n"] += 1
    led["f_oldest"], led["f_newest"] = _bounds(led["f_oldest"], led["f_newest"], t)
    if t.timestamp() < since_ts:
        return
    c = led["fills"][(day_of(t.timestamp()), fam_of_ticker(f.get("ticker")))]
    n = qty(f, "count")
    c["fill_rows"] += 1
    c["contracts"] += n
    if f.get("is_taker"):
        c["taker_rows"] += 1
        c["taker_contracts"] += n
    oid = str(f.get("order_id"))
    if oid in leaf_ids and len(led["leaf_fills"][oid]) < 20:
        led["leaf_fills"][oid].append({"yes_price": _f(f.get("yes_price_dollars")), "count": n, "is_taker": bool(f.get("is_taker")),
                                       "t": f.get("created_time")})


def pull(get: Callable, led: dict, since_ts: float, leaf_ids: set, budget_s: float, sleep: float = 0.15,
         clock: Callable[[], float] = time.monotonic) -> None:
    """Page orders and fills to the end (or the budget). Rows are folded into counters as they arrive; nothing is kept but the leaf's own."""
    deadline = clock() + budget_s
    for kind, path, key, adder, params in (("o", "/portfolio/orders", "orders", add_order, {"min_ts": int(since_ts)}),
                                           ("f", "/portfolio/fills", "fills", add_fill, {"min_ts": int(since_ts)})):
        cursor = None
        while True:
            if clock() > deadline:
                led[kind + "_error"] = "wall-clock budget spent"
                break
            batch, cursor, err = _page(get, path, key, params, cursor)
            if err:
                led[kind + "_error"] = err
                break
            led[kind + "_pages"] += 1
            for r in batch:
                adder(led, r, since_ts, leaf_ids)
            if not cursor or not batch:
                led[kind + "_complete"] = True
                break
            time.sleep(sleep)


def local_placed(path: Path, since_ts: float) -> Tuple[Dict[tuple, int], dict, List[dict]]:
    """One streaming pass over the arm-order log: placed per (day, family) [LOCAL], the earned leaf's tallies (GG-1935), and its taker orders."""
    per: Dict[tuple, int] = defaultdict(int)
    leaf_rows = Counter()
    taker: List[dict] = []
    not_before = elt.NOT_BEFORE.timestamp()
    if not path.exists():
        return per, {}, taker
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            t = parse_ts(r.get("ts"))
            if t is None or t.timestamp() < since_ts:
                continue
            if r.get("event") == "arm_order" and r.get("ok") and r.get("order_id"):
                per[(day_of(t.timestamp()), fam_of_ticker(r.get("ticker")))] += 1
            if t.timestamp() >= not_before:
                for k, v in elt.skip_counts([r]).items():
                    leaf_rows[k] += v
                if r.get("event") == "arm_order" and r.get("ok") and r.get("placement") == elt.PLACEMENT and len(taker) < 400:
                    taker.append({k: r.get(k) for k in ("order_id", "ts", "ticker", "side", "price_yes", "far_touch_paid", "taker_book_yes_bid",
                                                        "taker_book_yes_ask", "taker_lifetime_s", "stake_usd")})
    return per, dict(leaf_rows), taker


# ---------------------------------------------------------------- the demo book NOW

def parse_book(raw: dict) -> Tuple[List[Tuple[int, float]], List[Tuple[int, float]]]:
    """(yes bid levels, no bid levels) as (cents, size); accepts the dollars shape and the legacy cents shape."""
    ob = raw.get("orderbook_fp") or raw.get("orderbook") or raw
    if not isinstance(ob, dict):
        return [], []
    try:
        if "yes_dollars" in ob or "no_dollars" in ob:
            return ([(round(float(p) * 100), float(s)) for p, s in (ob.get("yes_dollars") or []) if float(s)],
                    [(round(float(p) * 100), float(s)) for p, s in (ob.get("no_dollars") or []) if float(s)])
        return ([(round(float(p)), float(s)) for p, s in (ob.get("yes") or []) if float(s)],
                [(round(float(p)), float(s)) for p, s in (ob.get("no") or []) if float(s)])
    except (TypeError, ValueError):
        return [], []


def through_size(side: str, limit_c: int, yes: List[Tuple[int, float]], no: List[Tuple[int, float]]) -> float:
    """Contracts resting at or through a BUY limit of ``limit_c`` cents on ``side``. A YES buy at L meets YES asks <= L, which are NO bids
    >= 100 - L; a NO buy at L meets NO asks <= L, which are YES bids >= 100 - L."""
    levels = no if side == "yes" else yes
    return sum(s for p, s in levels if p >= 100 - limit_c)


def own_limit_c(side: str, price_yes) -> Optional[int]:
    p = _f(price_yes)
    if p is None or side not in ("yes", "no"):
        return None
    return round((p if side == "yes" else 1.0 - p) * 100)


def prod_far_touch(prod_get: Callable, ticker: str) -> Optional[dict]:
    """PRODUCTION public quote (counterfactual label): the price a taker order pays on each side, whole cents."""
    ok, d = prod_get("/markets/" + ticker, None)
    if not ok or not isinstance(d, dict):
        return None
    m = d.get("market", d) or {}

    def c(k):
        v = _f(m.get(k + "_dollars"))
        v = _f(m.get(k)) if v is None else v * 100
        return None if v is None else round(v)
    yb, ya = c("yes_bid"), c("yes_ask")
    if not yb or not ya or ya <= yb or ya > 99:
        return None
    return {"yes_pays": ya, "no_pays": 100 - yb}


def book_now(demo_get: Callable, ticker: str, stats: Counter) -> Optional[tuple]:
    ok, d = demo_get("/markets/" + ticker + "/orderbook", None)
    time.sleep(0.05)
    if not ok or not isinstance(d, dict):
        stats["book_failed"] += 1
        return None
    stats["book_calls"] += 1
    return parse_book(d)


def superset_now(demo_get: Callable, prod_get: Callable, tickers: List[str], cap: int, stats: Counter, deadline: float,
                 clock: Callable[[], float] = time.monotonic) -> dict:
    """Every open NFL spread market (capped, evenly spread): is the demo book two-sided, and is there any resting size at or through the
    price a taker order pays (production far touch)? The earned leaf is a subset of these, so 0 here means it cannot fill now."""
    pick = tickers if len(tickers) <= cap else [tickers[int(i * len(tickers) / cap)] for i in range(cap)]
    out = Counter()
    rows: List[dict] = []
    for tk in pick:
        if clock() > deadline:
            stats["skipped_budget"] += 1
            break
        bk = book_now(demo_get, tk, stats)
        if bk is None:
            continue
        yes, no = bk
        out["books_read"] += 1
        out["two_sided"] += 1 if (yes and no) else 0
        out["empty"] += 1 if (not yes and not no) else 0
        pt = prod_far_touch(prod_get, tk)
        time.sleep(0.05)
        if pt is None:
            out["no_production_quote"] += 1
            continue
        out["with_production_quote"] += 1
        sy, sn = through_size("yes", pt["yes_pays"], yes, no), through_size("no", pt["no_pays"], yes, no)
        out["yes_taker_has_size"] += 1 if sy > 0 else 0
        out["no_taker_has_size"] += 1 if sn > 0 else 0
        out["any_taker_has_size"] += 1 if (sy > 0 or sn > 0) else 0
        if (sy > 0 or sn > 0) and len(rows) < 12:
            rows.append({"ticker": tk, "yes_pays_c": pt["yes_pays"], "yes_through": sy, "no_pays_c": pt["no_pays"], "no_through": sn})
    d = dict(out)
    d.update({"listed": len(tickers), "sampled": len(pick), "examples": rows})
    return d


def leaf_orders_now(demo_get: Callable, taker: List[dict], stats: Counter, deadline: float, cap: int = 30,
                    clock: Callable[[], float] = time.monotonic) -> List[dict]:
    """For the earned leaf's own placed taker orders: the limit, the demo book NOW, and the size at or through that limit NOW."""
    out = []
    seen = set()
    for o in taker:
        tk = str(o.get("ticker") or "")
        if tk in seen or len(seen) >= cap or clock() > deadline:
            continue
        seen.add(tk)
        lim = own_limit_c(str(o.get("side")), o.get("price_yes"))
        bk = book_now(demo_get, tk, stats)
        row = {"ticker": tk, "side": o.get("side"), "limit_c": lim}
        if bk is not None and lim is not None:
            row["through_size_now"] = through_size(str(o["side"]), lim, *bk)
            row["book_two_sided_now"] = bool(bk[0] and bk[1])
        out.append(row)
    return out


# ---------------------------------------------------------------- run / render

def run(orders_path: Path, demo_get: Callable, prod_get: Callable, since: str, seconds: float, nfl_cap: int = 40,
        clock: Callable[[], float] = time.monotonic, now: Optional[datetime] = None) -> dict:
    now = now or datetime.now(timezone.utc)
    since_ts = max(parse_ts(since + "T00:00:00Z").timestamp(), EPOCH.timestamp()) if since else EPOCH.timestamp()
    deadline = clock() + seconds
    local, leaf_tally, taker = local_placed(orders_path, since_ts)
    leaf_ids = {str(o["order_id"]) for o in taker}
    led = new_ledger()
    pull(demo_get, led, since_ts, leaf_ids, budget_s=seconds * 0.6, clock=clock)
    stats: Counter = Counter()
    listed: List[str] = []
    cursor = None
    for _ in range(3):
        p = {"series_ticker": SPREAD_SERIES, "status": "open", "limit": 1000}
        if cursor:
            p["cursor"] = cursor
        ok, d = demo_get("/markets", p)
        if not ok or not isinstance(d, dict):
            stats["list_failed"] += 1
            break
        listed += [str(m["ticker"]) for m in d.get("markets") or [] if m.get("ticker")]
        cursor = d.get("cursor")
        if not cursor or not d.get("markets"):
            break
    sup = superset_now(demo_get, prod_get, listed, nfl_cap, stats, deadline, clock)
    leaf_now = leaf_orders_now(demo_get, taker, stats, deadline, clock=clock)
    days = sorted({k[0] for k in led["orders"]} | {k[0] for k in led["fills"]} | {k[0] for k in local})
    per = []
    for d in days:
        for fam in sorted({k[1] for k in list(led["orders"]) + list(led["fills"]) + list(local) if k[0] == d}):
            o, f = led["orders"].get((d, fam), Counter()), led["fills"].get((d, fam), Counter())
            per.append([d, fam, o["placed"], o["filled"], o["cancelled"], o["resting"], o["other"], f["fill_rows"], f["taker_rows"],
                        f["contracts"], f["taker_contracts"], local.get((d, fam), 0)])
    leaf_rows = []
    for o in taker:
        v = led["leaf_orders"].get(str(o["order_id"]))
        leaf_rows.append({"order_id": str(o["order_id"])[:8], "ts": o.get("ts"), "ticker": o.get("ticker"), "side": o.get("side"),
                          "limit_c": own_limit_c(str(o.get("side")), o.get("price_yes")), "prod_book_at_submit_yes_bid_ask":
                          [o.get("taker_book_yes_bid"), o.get("taker_book_yes_ask")], "venue_status": (v or {}).get("status"),
                          "venue_fill_count": (v or {}).get("fill_count"), "venue_fills": led["leaf_fills"].get(str(o["order_id"]), [])})
    horizon = lambda t: None if t is None else t.strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    return {"schema": SCHEMA, "read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "label": LABEL, "since_epoch": EPOCH.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "venue": {"orders": {"rows_seen": led["o_n"], "pages": led["o_pages"], "oldest": horizon(led["o_oldest"]),
                                 "newest": horizon(led["o_newest"]), "complete": led["o_complete"], "error": led["o_error"]},
                      "fills": {"rows_seen": led["f_n"], "pages": led["f_pages"], "oldest": horizon(led["f_oldest"]),
                                "newest": horizon(led["f_newest"]), "complete": led["f_complete"], "error": led["f_error"]}},
            "per_day_family_cols": PER_COLS, "per_day_family": per,
            "earned_leaf": {"leaf_id": elt.LEAF_ID, "not_before": elt.NOT_BEFORE.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "local_tally": leaf_tally, "placed_taker_orders": len(taker), "orders": leaf_rows[:60],
                            "demo_book_now_for_its_tickers": leaf_now, "nfl_spread_superset_now": sup, "stats": dict(stats)}}


def answer(res: dict) -> str:
    """The one-line answer, derived from the numbers and from nothing else."""
    el = res["earned_leaf"]
    sup, placed = el["nfl_spread_superset_now"], el["placed_taker_orders"]
    filled = sum(1 for o in el["orders"] if (o.get("venue_fill_count") or 0) > 0)
    if sup.get("with_production_quote", 0) == 0:
        return "UNDETERMINED: no open NFL spread market with a usable production quote and a demo book was read."
    head = (f"{placed} taker order(s) placed since {el['not_before'][:10]}, {filled} with a venue fill. ")
    if sup.get("any_taker_has_size", 0) == 0:
        return head + (f"On the demo book NOW, 0 of {sup['with_production_quote']} open NFL spread markets with a production quote have any "
                       "resting size at or through the price a taker order pays: the leaf (a subset) cannot fill now.")
    return head + (f"On the demo book NOW, {sup['any_taker_has_size']} of {sup['with_production_quote']} open NFL spread markets have size at "
                   "or through the taker price: it can fill on those tickers only; see the leaf's own tickers.")


def render(res: dict, max_out: int = MAX_OUT) -> str:
    v = res["venue"]
    L = [f"e1 restated {res['read_utc']}  epoch {res['since_epoch']}", res["label"], "",
         f"VENUE HORIZON  orders: oldest {v['orders']['oldest']} newest {v['orders']['newest']} rows {v['orders']['rows_seen']} pages "
         f"{v['orders']['pages']} complete={v['orders']['complete']} err={v['orders']['error']}",
         f"               fills:  oldest {v['fills']['oldest']} newest {v['fills']['newest']} rows {v['fills']['rows_seen']} pages "
         f"{v['fills']['pages']} complete={v['fills']['complete']} err={v['fills']['error']}",
         "(a day before the oldest row is UNMEASURED on that endpoint, not zero)", "",
         "PER DAY x BOOK: placed filled cancelled resting other | fill_rows taker_rows taker_share contracts | LOCAL placed"]
    for d, fam, pl, fi, ca, re_, ot, fr, tr, ct, tc, lp in res["per_day_family"]:
        sh = f"{tr / fr:.2f}" if fr else "na"
        L.append(f"  {d[5:]} {fam:<10} {pl:>4} {fi:>3} {ca:>4} {re_:>2} {ot:>2} | {fr:>3} {tr:>3} {sh:>5} {ct:g} | {lp}")
        if sum(len(x) for x in L) > max_out - 20_000:
            L.append("  ... truncated at the bridge cap; the JSON line carries every row")
            break
    el = res["earned_leaf"]
    L += ["", f"EARNED LEAF {el['leaf_id']} since {el['not_before']}", f"  LOCAL tally (log rows): {el['local_tally']}",
          f"  taker orders placed {el['placed_taker_orders']}; venue status / fills for each (first 60) in the JSON",
          f"  demo book NOW for its tickers: {el['demo_book_now_for_its_tickers'][:10]}",
          f"  all open NFL spread, demo book NOW vs the PRODUCTION taker price: {el['nfl_spread_superset_now']}",
          "", "ANSWER: " + answer(res), "", JSON_TAG + json.dumps(res, separators=(",", ":"), default=str)]
    return "\n".join(L)


def from_result(path: Path) -> Optional[dict]:
    """Extract the JSON line from a saved box result (what the Thursday readback prints)."""
    with open(path) as fh:
        for line in fh:
            if line.startswith(JSON_TAG):
                return json.loads(line[len(JSON_TAG):])
    return None


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--since", default=None, help="YYYY-MM-DD (default: the epoch, 2026-11-06)")
    ap.add_argument("--seconds", type=float, default=700.0)
    ap.add_argument("--nfl-cap", type=int, default=40)
    ap.add_argument("--from-result", type=Path, default=None, help="print the answer and the JSON from a saved box result; no network")
    a = ap.parse_args(argv)
    if a.from_result:
        res = from_result(a.from_result)
        print("no E1_JSON line in that result" if res is None else json.dumps(res, indent=1, default=str) + "\nANSWER: " + answer(res))
        return 0 if res else 1
    import demo_fill_counterparty_read as dfc
    demo_get, prod_get, why = dfc.make_getters()
    if demo_get is None:
        print("e1_restated_read: " + why)
        return 1
    print(render(run(a.orders, demo_get, prod_get, a.since or "", a.seconds, a.nfl_cap)))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
