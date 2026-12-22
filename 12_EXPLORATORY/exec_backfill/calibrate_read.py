#!/usr/bin/env python3
"""W164.5 item 2: CALIBRATE the backfill against what the demo venue actually did. READ-ONLY, COSTS ONLY: counts and prices, NO outcome, settlement,
markout or P&L field is read or printed (rule 3; tests pin it). LABEL: BACKFILL vs DEMO, never execution evidence (GG-527).

Population: every placed game-arm order since the 2026-11-06 epoch (fill_cause.load_orders; the props arm-order log is NOT read here, said in the
output). Each order is sent through ``backfill.backfill`` against the PRODUCTION archive and tape, as the decision it was: limit = its logged own-side
price, lifetime 60 s, contracts = the client's own sizing rule (fill_join.ordered_contracts). The prediction is compared with the demo venue's
authenticated fills joined on order_id (fill_join's horizon rule: an order older than the oldest fill the venue still returns is unresolved, left out).

Two venues, one comparison. The demo exchange is a separate book from production (GG-2073); orders since 2026-12-17 are priced off the DEMO book
(DEMO_BOOK_PRICING). So a miss is a mix of backfill error and venue difference; the table cannot split them and says so. Read it as "how far is
history-on-production from what demo did", per arm family.

Per arm x placement (rest | taker), resolved orders only:
  demo        orders, filled, taker-flagged fills, mean demo fill price vs the order's limit (cents)
  predicted   taker yes / no / unknown_depth / no_book ; resting sure / maybe / no / unknown_tape
  agreement   LOWER prediction (taker yes or resting sure) and UPPER prediction (that plus maybe) against the demo's filled / not filled:
              TP, FP (backfill filled, demo did not = OVER-fill), FN (demo filled, backfill did not = under-fill), TN; undecidable (no_book,
              or unknown_tape / unknown_depth with no fill predicted) counted apart and never in a rate
  price       on orders both filled, mean (demo fill price - predicted price), cents
STRETCH (depth coverage): per market family, the share of decisions with a depth sample / a book row / a tape within N s, so a proposal for the archiver can be sized.
Streams; one UTC day of tickers in memory at a time; a wall-clock budget bounds the days read and every skipped day is a printed number.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(HERE))

import backfill as bf  # noqa: E402
import data as dd  # noqa: E402

SCHEMA = "exec_backfill_calibrate/1"
JSON_TAG = "EBC_JSON: "
ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
ARCHIVE = REPO / "exp_output" / "PRICE_ARCHIVE"
DENSE = REPO / "exp_output" / "PRICE_ARCHIVE_DENSE"
TAPE = REPO / "exp_output" / "TRADE_PRINTS"
MAX_OUT = 55_000
DEPTH_NS = (60, 300, 900)
BOOK_NS = (60, 300, 1200)


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def prepare(orders: List[dict]) -> List[dict]:
    """Placed orders -> decisions with the fields this read needs. An order with no ticker / price / side / ts is counted by the caller."""
    from prediction_market_bot.c5_execution.placement import fill_join as fj
    from prediction_market_bot.c5_execution.placement import join as pj
    from prediction_market_bot.timeparse import parse_ts
    out = []
    for o in orders:
        t = parse_ts(o.get("ts"))
        e = _f(o.get("entry_price"))
        if t is None or e is None or not o.get("ticker") or o.get("side") not in ("yes", "no"):
            continue
        out.append({"id": str(o["order_id"]), "ts": t.timestamp(), "ticker": str(o["ticker"]), "side": o["side"], "limit": e,
                    "arm": str(o.get("arm") or "?"), "sport": str(o.get("sport") or "?").upper(),
                    "contracts": fj.ordered_contracts(o) or 1, "placement": "taker" if pj.is_taker(o) else "rest",
                    "life": float(pj.lifetime_of(o) or bf.LIFE_S)})
    return out


def dfc_own_cents(side: str, yes_c, no_c):
    """Own-side cents of a fill (demo_fill_counterparty_read.own_cents' rule, kept here so the pure compare has no scripts import)."""
    if side == "yes":
        return yes_c if yes_c is not None else (None if no_c is None else 100 - no_c)
    return no_c if no_c is not None else (None if yes_c is None else 100 - yes_c)


def actual_by_order(fills: List[dict]) -> Dict[str, dict]:
    """order_id -> {n, taker, price_own} from the demo fills (price on the order's own side is resolved by the caller)."""
    by: Dict[str, dict] = {}
    for f in fills:
        r = by.setdefault(f["order_id"], {"n": 0.0, "taker": False, "yes": f.get("yes"), "no": f.get("no")})
        r["n"] += f.get("n") or 0.0
        r["taker"] = r["taker"] or bool(f.get("taker"))
    return by


def compare(decisions: List[dict], actual: Dict[str, dict], oldest_fill_ts: Optional[float], day_cache, coverage: Optional[dict] = None) -> dict:
    """Backfill each decision (``day_cache(day, tickers)`` -> (books, depths, prints, alive)), compare with ``actual``. Pure given its inputs."""
    from prediction_market_bot.c5_execution.placement import fill_join as fj
    from archive_dense_capture import PRINT_SERIES
    from prediction_market_bot.c5_execution.placement.fill_model import family_of
    T = defaultdict(Counter)       # key -> counters
    PX = defaultdict(lambda: [0.0, 0])
    COV = defaultdict(Counter)     # market family -> coverage counters
    by_day: Dict[str, List[dict]] = defaultdict(list)
    for d in decisions:
        by_day[dd.day_of(d["ts"])].append(d)
    horizon = (oldest_fill_ts - fj.HORIZON_MARGIN.total_seconds()) if oldest_fill_ts else None
    for day in sorted(by_day):
        ds = by_day[day]
        books, depths, prints, alive = day_cache(day, {d["ticker"] for d in ds})
        for d in ds:
            k = d["arm"] + "|" + d["placement"]
            c = T[k]
            c["orders"] += 1
            resolved = horizon is not None and d["ts"] >= horizon
            if not resolved:
                c["unresolved"] += 1
            dec = bf.Decision(d["ticker"], d["side"], d["limit"], d["arm"], d["ts"], d["life"], d["contracts"])
            covered = dd.covered(d["ticker"], d["ts"], d["life"], alive, PRINT_SERIES, coverage or {})
            r = bf.backfill(dec, books.get(d["ticker"], []), depths.get(d["ticker"], []), prints.get(d["ticker"], []), tape_covered=covered)
            fam = family_of(d["ticker"].split("-")[0])
            cv = COV[fam]
            cv["decisions"] += 1
            bk, dp = books.get(d["ticker"], []), depths.get(d["ticker"], [])
            for n in BOOK_NS:
                cv["book_%ds" % n] += 1 if bf.latest_at_or_before(bk, d["ts"], n) is not None else 0
            for n in DEPTH_NS:
                cv["depth_%ds" % n] += 1 if bf.latest_at_or_before(dp, d["ts"], n, key=lambda s: s["ts"]) is not None else 0
            cv["tape"] += 1 if covered else 0
            c["taker_" + r["taker_fill"]] += 1
            c["rest_" + r["resting"]] += 1
            if not resolved:
                continue
            a = actual.get(d["id"])
            filled = a is not None and a["n"] > 0
            c["demo_filled"] += 1 if filled else 0
            c["demo_taker"] += 1 if (filled and a["taker"]) else 0
            lo = r["taker_fill"] == bf.YES or r["resting"] == bf.SURE
            hi = lo or r["resting"] == bf.MAYBE
            gap = r["taker_fill"] in (bf.NO_BOOK, bf.UNKNOWN_DEPTH) or r["resting"] == bf.UNKNOWN_TAPE   # the history cannot say
            for tag, pred in (("lo", lo), ("hi", hi)):
                if (not pred) and gap:
                    c[tag + "_undecidable"] += 1
                else:
                    c["%s_%s" % (tag, ("TP" if filled else "FP") if pred else ("FN" if filled else "TN"))] += 1
            if filled and hi:
                own = dfc_own_cents(d["side"], a["yes"], a["no"])
                pred_px = r["taker_price"] if r["taker_fill"] == bf.YES else r["resting_price"]
                if own is not None and pred_px is not None:
                    PX[k][0] += own - pred_px * 100.0
                    PX[k][1] += 1
    return {"table": {k: dict(v) for k, v in sorted(T.items())},
            "price_gap_cents": {k: (round(s / n, 3) if n else None, n) for k, (s, n) in sorted(PX.items())},
            "coverage": {k: dict(v) for k, v in sorted(COV.items())}}


def rates(tbl: dict) -> dict:
    """Agreement / over-fill / under-fill per key from the counters (decidable orders only)."""
    out = {}
    for k, c in tbl.items():
        row = {}
        for tag in ("lo", "hi"):
            tp, fp, fn, tn = (c.get("%s_%s" % (tag, x), 0) for x in ("TP", "FP", "FN", "TN"))
            n = tp + fp + fn + tn
            row[tag] = {"n": n, "agree": round((tp + tn) / n, 3) if n else None, "overfill": round(fp / n, 3) if n else None,
                        "underfill": round(fn / n, 3) if n else None, "undecidable": c.get(tag + "_undecidable", 0)}
        out[k] = row
    return out


def run(orders_path: Path, demo_get, archive: Path, dense: Path, tape: Path, lo: str, hi: str, seconds: float,
        clock=time.monotonic) -> dict:
    from prediction_market_bot.c5_execution.placement import fill_cause as fc
    import demo_fill_counterparty_read as dfc
    t_end = clock() + seconds
    raw, meta = fc.load_orders(orders_path)
    decs = [d for d in prepare(raw) if lo <= dd.day_of(d["ts"]) <= hi]
    lo_ts = min((d["ts"] for d in decs), default=0.0)
    hi_ts = max((d["ts"] for d in decs), default=0.0)
    pulled = dfc.pull_all_fills(demo_get, {d["id"] for d in decs}, set(), lo_ts, hi_ts)
    actual = actual_by_order(pulled["ours"])
    skipped_days: List[str] = []

    def day_cache(day: str, tickers: set):
        if clock() > t_end:
            skipped_days.append(day)
            return {}, {}, {}, set()
        days = dd.days_around(day)
        books = dd.load_books(archive, dense, tickers, days)
        depths = dd.load_depth(archive, tickers, days)
        prints, alive = dd.load_prints(tape, tickers, days)
        return books, depths, prints, alive

    res = compare(decs, actual, pulled["oldest"], day_cache, dd.load_coverage(tape))
    res.update({"schema": SCHEMA, "label": "BACKFILL vs DEMO - costs only, not execution evidence (GG-527)", "from": lo, "to": hi,
                "orders": len(decs), "demo_fills_pulled": pulled["n_total"], "demo_fills_complete": pulled["complete"],
                "demo_oldest_fill": dd.day_of(pulled["oldest"]) if pulled["oldest"] else None,
                "props_log_read": False, "meta": meta, "rates": rates(res["table"]), "days_skipped_budget": skipped_days,
                "params": {"book_max_age_s": bf.BOOK_MAX_AGE_S, "depth_max_age_s": bf.DEPTH_MAX_AGE_S, "life_s": bf.LIFE_S}})
    return res


def render(res: dict) -> str:
    lines = ["exec_backfill_calibrate_read - " + res["label"], "orders %d  %s..%s  demo fills pulled %s (complete=%s, oldest %s)  props log read: %s" % (
        res["orders"], res["from"], res["to"], res["demo_fills_pulled"], res["demo_fills_complete"], res["demo_oldest_fill"], res["props_log_read"]),
        "key = arm|placement.  lo = taker yes or resting sure;  hi = lo or maybe.  overfill = backfill filled, demo did not."]
    for k, c in res["table"].items():
        r = res["rates"][k]
        lines.append("%-22s n %-5d unres %-4d demo_filled %-4d (taker %d)  | taker %s | rest %s" % (
            k, c.get("orders", 0), c.get("unresolved", 0), c.get("demo_filled", 0), c.get("demo_taker", 0),
            {x[6:]: v for x, v in c.items() if x.startswith("taker_")}, {x[5:]: v for x, v in c.items() if x.startswith("rest_")}))
        lines.append("%-22s lo %s  hi %s  price_gap_c %s" % ("", r["lo"], r["hi"], res["price_gap_cents"].get(k)))
    lines.append("coverage by market family: " + json.dumps(res["coverage"], sort_keys=True))
    if res["days_skipped_budget"]:
        lines.append("DAYS SKIPPED (budget): %s" % res["days_skipped_budget"])
    out = "\n".join(lines) + "\n" + JSON_TAG + json.dumps(res, sort_keys=True, default=str)
    return out if len(out) <= MAX_OUT else out[:MAX_OUT - 40] + "\n...[cut at %d]" % MAX_OUT


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--from", dest="lo", default="2026-11-06")
    ap.add_argument("--to", dest="hi", default=datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    ap.add_argument("--seconds", type=float, default=780.0)
    a = ap.parse_args(argv)
    import demo_fill_counterparty_read as dfc
    demo_get, _prod, why = dfc.make_getters()
    if demo_get is None:
        print("exec_backfill_calibrate_read: " + why)
        return 0
    print(render(run(a.orders, demo_get, ARCHIVE, DENSE, TAPE, a.lo, a.hi, a.seconds)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
