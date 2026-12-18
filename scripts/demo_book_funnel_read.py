#!/usr/bin/env python3
"""W162.4 item 4: the demo-book order funnel since the DEMO_BOOK_PRICING flip, per night. READ-ONLY, COUNTS ONLY (no price, outcome, settlement, markout or
P&L column is read or printed: no peeking at a population whose PREREG is still a draft, PREREG_DRAFT_DEMO_BOOK_EXEC_1.md).

Population: orders whose log row carries ``book_at_submit.book_source == "demo"`` (DEMO_BOOK_PRICING=demo_book, ON 2026-12-17), from the arm-order log (game
arms) and the props arm-order log. The flip is DERIVED from the logs: the first row of either log that carries the demo book marker or a demo_book_* skip
reason (override with --since). A night = the 24 h from 04Z (so a run after 04Z closes the night before); it is labelled by the date it starts.

Per night, per log:
  orders            arm_order rows with ok = True and book_source demo         (the orders sent to the demo exchange)
  refused           arm_order rows with ok = False and book_source demo
  demo_book_empty   skip rows whose reason ends demo_book_empty                 (one-sided or zero-size demo book: no order, no production fallback)
  demo_book_read_failed  skip rows whose reason ends demo_book_read_failed      (signed demo read failed: no order)
  filled_orders     of those orders (by the night the ORDER was placed), the ones the venue shows a fill for        (authenticated GET /portfolio/fills, joined on order_id)
  fill_rows / taker_rows / taker_share    the venue's fill rows for those orders, and the share with is_taker
Nothing is written. Python 3.9-safe (the box). Stdout is bounded; one DBF_JSON line carries the table."""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, Optional, Set, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

LOGS = {"game_arms": REPO / "logs" / "arm_orders" / "orders.jsonl", "props": REPO / "logs" / "props_arm_orders" / "orders.jsonl"}
SCHEMA = "demo_book_funnel/1"
JSON_TAG = "DBF_JSON: "
ORDER_EVENT, SKIP_EVENT = "arm_order", "arm_skip"
EMPTY, FAILED = "demo_book_empty", "demo_book_read_failed"
NIGHT_SHIFT = timedelta(hours=4)
LABEL = ("COUNTS ONLY. Population = orders priced off the signed DEMO book (book_at_submit.book_source = demo). A night runs 04Z to 04Z and is labelled by its start date. "
         "No price, outcome, settlement or P&L is read. Fills are the venue's own rows joined on order_id.")


def night_of(ts: datetime) -> str:
    return (ts - NIGHT_SHIFT).strftime("%Y-%m-%d")


def _demo_marker(r: dict) -> bool:
    b = r.get("book_at_submit")
    if isinstance(b, dict) and b.get("book_source") == "demo":
        return True
    m = r.get("meta")
    return isinstance(m, dict) and m.get("book_source") == "demo"


def _reason_kind(r: dict) -> Optional[str]:
    why = str(r.get("reason") or "")
    for k in (EMPTY, FAILED):
        if why == k or why.endswith(":" + k):
            return k
    return None


def classify(r: dict) -> Optional[str]:
    """One log row -> 'order' | 'refused' | 'empty' | 'failed' | None (not part of the demo-book population)."""
    ev = r.get("event")
    if ev == ORDER_EVENT and _demo_marker(r):
        return "order" if r.get("ok") else "refused"
    if ev == SKIP_EVENT:
        k = _reason_kind(r)
        return None if k is None else ("empty" if k == EMPTY else "failed")
    return None


def scan(paths: Dict[str, Path], since: Optional[datetime]) -> Tuple[Optional[datetime], Dict[tuple, Counter], Dict[str, Set[str]], Counter]:
    """One streaming pass per log. Returns (flip time, per (night, log) counters, order ids per night, row counts). The flip is the first classified row
    unless ``since`` is given; rows before it are not counted."""
    rows: list = []
    for name, p in paths.items():
        if not p.exists():
            continue
        with io_jsonl.open_jsonl(p) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(r, dict):
                    continue
                k = classify(r)
                t = parse_ts(r.get("ts"))
                if k is None or t is None:
                    continue
                rows.append((t, name, k, str(r.get("order_id") or "")))
    flip = since or (min(t for t, *_ in rows) if rows else None)
    per: Dict[tuple, Counter] = defaultdict(Counter)
    ids: Dict[str, Set[str]] = defaultdict(set)
    seen: Counter = Counter()
    for t, name, k, oid in rows:
        if flip is not None and t < flip:
            continue
        n = night_of(t)
        per[(n, name)][{"order": "orders", "refused": "refused", "empty": EMPTY, "failed": FAILED}[k]] += 1
        seen[name] += 1
        if k == "order" and oid:
            ids[n].add(oid)
    return flip, per, ids, seen


def _page(get: Callable, path: str, key: str, params: dict, cursor: Optional[str], tries: int = 3):
    p = {"limit": 1000, **params}
    if cursor:
        p["cursor"] = cursor
    data: object = None
    for i in range(tries):
        ok, data = get(path, params=p, authenticated=True)
        if ok and isinstance(data, dict):
            return data.get(key) or [], data.get("cursor"), None
        time.sleep(1.0 * (i + 1))
    return [], None, str(data)[:200]


def fills_for(get: Callable, since_ts: float, order_ids: Dict[str, Set[str]], budget_s: float, clock: Callable[[], float] = time.monotonic,
              sleep: float = 0.15) -> Tuple[Dict[str, Counter], dict]:
    """Page /portfolio/fills from ``since_ts`` and count, per night, the fill rows of OUR demo-book orders (joined on order_id). Keeps only counters."""
    where = {oid: n for n, s in order_ids.items() for oid in s}
    out: Dict[str, Counter] = defaultdict(Counter)
    filled: Dict[str, Set[str]] = defaultdict(set)
    meta = {"pages": 0, "rows_seen": 0, "complete": False, "error": None, "oldest": None}
    deadline, cursor = clock() + budget_s, None
    while True:
        if clock() > deadline:
            meta["error"] = "wall-clock budget spent"
            break
        batch, cursor, err = _page(get, "/portfolio/fills", "fills", {"min_ts": int(since_ts)}, cursor)
        if err:
            meta["error"] = err
            break
        meta["pages"] += 1
        for f in batch:
            meta["rows_seen"] += 1
            t = parse_ts(f.get("created_time"))
            if t is not None and (meta["oldest"] is None or t < meta["oldest"]):
                meta["oldest"] = t
            n = where.get(str(f.get("order_id")))
            if n is None:
                continue
            out[n]["fill_rows"] += 1
            if f.get("is_taker"):
                out[n]["taker_rows"] += 1
            filled[n].add(str(f.get("order_id")))
        if not cursor or not batch:
            meta["complete"] = True
            break
        time.sleep(sleep)
    for n, s in filled.items():
        out[n]["filled_orders"] = len(s)
    meta["oldest"] = None if meta["oldest"] is None else meta["oldest"].strftime("%Y-%m-%dT%H:%M:%SZ")
    return out, meta


def run(paths: Dict[str, Path], get: Optional[Callable], since: Optional[datetime], seconds: float, now: Optional[datetime] = None,
        clock: Callable[[], float] = time.monotonic) -> dict:
    now = now or datetime.now(timezone.utc)
    flip, per, ids, seen = scan(paths, since)
    fills, fmeta = ({}, {"pages": 0, "rows_seen": 0, "complete": False, "error": "no demo client" if get is None else "no demo-book orders"})
    if get is not None and flip is not None and any(ids.values()):
        fills, fmeta = fills_for(get, flip.timestamp(), ids, seconds, clock)
    nights = sorted({n for n, _ in per})
    per_night = []
    for n in nights:
        o = sum(per[(n, m)]["orders"] for m in paths if (n, m) in per)
        f = fills.get(n, Counter())
        fr, tr = f["fill_rows"], f["taker_rows"]
        per_night.append({"night": n, "orders": o, "refused": sum(per[(n, m)]["refused"] for m in paths if (n, m) in per),
                          EMPTY: sum(per[(n, m)][EMPTY] for m in paths if (n, m) in per), FAILED: sum(per[(n, m)][FAILED] for m in paths if (n, m) in per),
                          "filled_orders": f["filled_orders"], "fill_rows": fr, "taker_rows": tr, "taker_share": None if not fr else round(tr / fr, 3),
                          "fills_per_order": None if not o else round(f["filled_orders"] / o, 3)})
    by_log = [{"night": n, "log": m, **{k: per[(n, m)][k] for k in ("orders", "refused", EMPTY, FAILED)}} for (n, m) in sorted(per)]
    return {"schema": SCHEMA, "read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "label": LABEL,
            "flip_derived_utc": None if flip is None else flip.strftime("%Y-%m-%dT%H:%M:%SZ"), "rows_classified": dict(seen),
            "fills_pull": fmeta, "per_night": per_night, "per_night_log": by_log}


def render(res: dict) -> str:
    L = [f"demo book funnel {res['read_utc']}  flip (first demo-book row in the logs) {res['flip_derived_utc']}", res["label"], "",
         f"FILLS PULL pages {res['fills_pull'].get('pages')} rows {res['fills_pull'].get('rows_seen')} complete={res['fills_pull'].get('complete')} "
         f"err={res['fills_pull'].get('error')}  (a night before the oldest fill row is UNMEASURED, not zero)", "",
         "NIGHT (04Z start)   orders refused | demo_book_empty read_failed | filled_orders fill_rows taker_rows taker_share"]
    for r in res["per_night"]:
        sh = "na" if r["taker_share"] is None else f"{r['taker_share']:.2f}"
        L.append(f"  {r['night']}  {r['orders']:>6} {r['refused']:>5} | {r[EMPTY]:>6} {r[FAILED]:>6} | {r['filled_orders']:>4} {r['fill_rows']:>5} {r['taker_rows']:>4} {sh:>5}")
    if not res["per_night"]:
        L.append("  no demo-book row in either log: the flip has not reached these logs")
    L += ["", JSON_TAG + json.dumps(res, separators=(",", ":"), default=str)]
    return "\n".join(L)


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default=None, help="UTC ISO time; default: the first demo-book row in the logs")
    ap.add_argument("--seconds", type=float, default=600.0)
    ap.add_argument("--game-log", type=Path, default=LOGS["game_arms"])
    ap.add_argument("--props-log", type=Path, default=LOGS["props"])
    a = ap.parse_args(argv)
    import demo_fill_counterparty_read as dfc
    demo_get, _prod, why = dfc.make_getters()
    if demo_get is None:
        print("demo_book_funnel_read: " + why + " (logs only; no fill counts)")
    print(render(run({"game_arms": a.game_log, "props": a.props_log}, demo_get, parse_ts(a.since) if a.since else None, a.seconds)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
