#!/usr/bin/env python3
"""READ-ONLY (W130.2, EXP-NBAPROPS-002): summarise logs/props_arm_orders/orders.jsonl.

Prints: every skip reason as a counted number; orders / would-orders / rejects; and, from the per-order fills + settlement join
(placement/join.py, same as arm_orders_read.py), E1 fill rate, E2 per filled contract after exact fees, E3 win rate on fills vs the
counterfactual win rate of non-fills, pooled and per leaf. Pre-epoch YES-only and post-epoch all-sides are reported separately
(GG-1771 epoch 2026-11-06T01:03:42Z). Markets that finalize with no yes/no result (the player sat: void / refund) leave E2 and E3
and are counted under join_health.void. Judged n and the verdict rule are in PREREG s6/s7: nothing here is a verdict below n*.
Writes nothing.

``--counts`` (W156.5, rule 3): COUNTS AND PRICES ONLY - no settlement, no P&L, no join. Streams the order log and the demo-fill-policy
cancel log once each (bounded by the placed order ids), pages the demo fills keeping only our order ids, and prints per UTC day per prop cell
since --since (default 2026-12-04): placed / rejected / would-order / skipped, orders filled, contracts filled, TAKER share of fill contracts,
cancels by outcome, and the price source of every order. Price source is fixed by code: ``pol.decide`` -> ``client.get_market_book`` ->
``_get`` WITHOUT authenticated=True -> ``_price_discovery_url()`` = PRODUCTION (T-114); a pinned test fails if that changes. A taker fill
means the production-priced limit crossed the DEMO book (GG-2073).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))
import arm_orders_read as aor  # noqa: E402

LOG = REPO / "logs" / "props_arm_orders" / "orders.jsonl"


PRICE_SOURCE = ("rows with book_at_submit.book_source == \"demo\": the signed DEMO book (DEMO_BOOK_PRICING=demo_book, ON from 2026-12-17); "
                "rows without it: production touch via unauthenticated getter (T-114): decide -> get_market_book -> _get(authenticated=False)")
CANCEL_OUTCOMES = ("cancel_ok", "cancel_already_terminal", "cancel_failed")


def _day(ts) -> str:
    return str(ts or "")[:10] or "?"


def _stream(path: Path):
    from prediction_market_bot import io_jsonl
    try:
        with io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                if isinstance(r, dict):
                    yield r
    except (OSError, EOFError):
        return


def counts_from_log(path: Path, since: str) -> tuple:
    """(per_day_cell, orders): per (day, market_type, band) event counts, and {order_id: (day, cell, side, price_yes, touch)} for placed orders."""
    cells: dict = {}
    orders: dict = {}
    for r in _stream(path):
        ts = str(r.get("ts") or "")
        if ts[:10] < since:
            continue
        cell = (_day(ts), r.get("market_type"), r.get("band"))
        c = cells.setdefault(cell, Counter())
        ev = r.get("event")
        if ev == "arm_order":
            if r.get("ok") and r.get("order_id"):
                c["placed"] += 1
                b = r.get("book_at_submit") or {}
                orders[str(r["order_id"])] = (cell, r.get("side"), r.get("price_yes"), b.get("yes_bid") if r.get("side") == "yes" else b.get("yes_ask"))
            else:
                c["rejected"] += 1
        elif ev == "arm_would_order":
            c["would_order"] += 1
        elif ev == "arm_skip":
            c["skipped"] += 1
            c["why:" + str(r.get("reason"))] += 1   # SW-12 12-24: 98,000 skips and 0 orders since 12-04, with no reason in this read
    return cells, orders


def cancel_outcomes(path: Path, ids: set) -> dict:
    """order_id -> the last cancel event outcome in the demo-fill-policy log (only ids we placed)."""
    out: dict = {}
    for r in _stream(path):
        if r.get("event") in CANCEL_OUTCOMES and str(r.get("order_id")) in ids:
            out[str(r["order_id"])] = r["event"]
    return out


def page_fills(client, min_ts: int, ids: set) -> tuple:
    """Our fills only (kept as they arrive): {order_id: [contracts, taker_contracts]}; ok flag. Pages of 1000, nothing else retained."""
    import time
    got: dict = {}
    cursor = None
    while True:
        params = {"limit": 1000, "min_ts": min_ts}
        if cursor:
            params["cursor"] = cursor
        ok, data = client._get("/portfolio/fills", params=params, authenticated=True)
        if not ok:
            return got, False
        batch = data.get("fills", [])
        for f in batch:
            oid = str(f.get("order_id") or "")
            if oid in ids:
                try:
                    n = float(f.get("count_fp") or f.get("count") or 0)
                except (TypeError, ValueError):
                    n = 0.0
                g = got.setdefault(oid, [0.0, 0.0])
                g[0] += n
                g[1] += n if f.get("is_taker") else 0.0
        cursor = data.get("cursor")
        del batch
        if not cursor or not data.get("fills"):
            return got, True
        time.sleep(0.15)


def counts_report(cells: dict, orders: dict, cancels: dict, fills: dict) -> dict:
    rows = []
    for (day, mt, band), c in sorted(cells.items(), key=lambda kv: tuple(str(x) for x in kv[0])):
        ids = [o for o, v in orders.items() if v[0] == (day, mt, band)]
        fo = [o for o in ids if fills.get(o, [0, 0])[0] > 0]
        n = sum(fills[o][0] for o in fo)
        tk = sum(fills[o][1] for o in fo)
        cc = Counter(cancels.get(o, "no_cancel_event") for o in ids)
        rows.append({"day": day, "market_type": mt, "band": band, **{k: c.get(k, 0) for k in ("placed", "rejected", "would_order", "skipped")},
                     "orders_filled": len(fo), "contracts_filled": n, "taker_contracts": tk,
                     "taker_share": round(tk / n, 4) if n else None, "cancels": dict(cc)})
    taker_orders = sum(1 for o, g in fills.items() if o in orders and g[1] > 0)
    placed = len(orders)
    why: dict = {}
    for (_day_, _mt, band), c in cells.items():
        for k, n in c.items():
            if str(k).startswith("why:"):
                why.setdefault(k[4:], Counter())[str(band)] += n
    skips = {k: {"total": sum(v.values()), **dict(v)} for k, v in sorted(why.items(), key=lambda kv: -sum(kv[1].values()))}
    return {"skip_reasons": skips, "price_source": PRICE_SOURCE, "per_day_cell": rows,
            "totals": {"placed": placed, "orders_filled": sum(1 for o in orders if fills.get(o, [0])[0] > 0), "orders_with_taker_fill": taker_orders,
                       "fill_contracts": sum(g[0] for o, g in fills.items() if o in orders), "taker_contracts": sum(g[1] for o, g in fills.items() if o in orders)}}


def counts_main(a) -> int:
    import resource
    from datetime import timedelta
    cells, orders = counts_from_log(Path(a.log), a.since)
    rep = {"mode": "counts", "since": a.since, "source": a.log, "prereg": "EXP-NBAPROPS-002", "rule3": "counts and prices only; no settlement, no P&L",
           "read_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    from prediction_market_bot.c5_execution import demo_fill_policy as pol
    cancels = cancel_outcomes(pol.log_path(), set(orders))
    fills, note = {}, "fills not read (--no-fills)"
    if not a.no_fills:
        client, why = aor.demo_client()
        if client is None:
            note = why
        else:
            fills, ok = page_fills(client, int(datetime.fromisoformat(a.since + "T00:00:00+00:00").timestamp()) - 60, set(orders))
            note = "ok" if ok else "fills pull failed (partial)"
    rep.update(counts_report(cells, orders, cancels, fills), fills_note=note)
    rep["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)
    print(json.dumps(rep, indent=1, sort_keys=True, default=str))
    return 0


def skip_counts(rows: list) -> dict:
    c = Counter(r.get("reason") for r in rows if r.get("event") == "arm_skip")
    return {"total": sum(c.values()), "by_reason": dict(c.most_common())}


def summarise(rows: list, recs: list) -> dict:
    from prediction_market_bot.c5_execution.placement import join as pj
    ev = Counter(r.get("event") for r in rows)
    rej = sum(1 for r in rows if r.get("event") == "arm_order" and not r.get("ok"))
    out = {"events": dict(ev), "orders_rejected": rej, "skips": skip_counts(rows),
           "join_health": pj.join_health(recs), "pooled": pj.per_arm(recs)}
    per_leaf = []
    for r in recs:
        q = dict(r)
        q["arm"] = "%s|%s" % (r.get("leaf") or r.get("leaf_id") or "?", r["arm"])
        per_leaf.append(q)
    out["per_leaf"] = pj.per_arm(per_leaf)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(LOG))
    ap.add_argument("--no-fills", action="store_true")
    ap.add_argument("--counts", action="store_true", help="W156.5: per-day per-cell counts and price source only; no settlement join")
    ap.add_argument("--since", default="2026-12-04")
    a = ap.parse_args(argv)
    if a.counts:
        return counts_main(a)
    rows = aor.load_rows(Path(a.log))
    now = datetime.now(timezone.utc)
    rep = {"source": a.log, "read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "rows": len(rows), "prereg": "EXP-NBAPROPS-002"}
    if a.no_fills:
        rep.update(events=dict(Counter(r.get("event") for r in rows)), skips=skip_counts(rows), note="fills skipped: --no-fills")
    else:
        client, why = aor.demo_client()
        if client is None:
            rep.update(events=dict(Counter(r.get("event") for r in rows)), skips=skip_counts(rows), note=why)
        else:
            from prediction_market_bot.c5_execution.placement import join as pj
            fills, market_of, candles_of, note = aor.make_join_inputs(rows, client, now)
            recs = pj.records(rows, fills, market_of, candles_of, now)
            rep.update(summarise(rows, recs), join_note=note)
    print(json.dumps(rep, indent=1, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
