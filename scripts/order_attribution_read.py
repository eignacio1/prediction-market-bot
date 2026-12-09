#!/usr/bin/env python3
"""W153.2: per-day order attribution. READ-ONLY, counts and descriptives only. Peak <= 60 MB (streams both logs once, keeps one small tuple per
placed order), no network but the fills page (and --no-venue skips that).

For every placed arm order since the epoch, by day x sport x family x arm x placement: orders SENT, FILLED, CANCELLED (our own sweeper's
cancel_ok), ENDED (the venue's own terminal status at cancel time: canceled / expired), CANCEL_FAILED, NO_CANCEL_ROW (no cancel record at all),
and, for the non-fills, how far the order rested from its own touch and how long it lived before the cancel landed.

What it never does: it joins NO settlement, close, markout or won field (H-EXEC-4 Look 3 is 2026-12-15; its forward rows are not to be scored
before it). "Filled" is the venue's fill row for the order id (order id + time only), or, with --no-venue, the local terminal status the
cancel path logged (a labelled proxy). Same-day numbers are counts, never a rate with a verdict."""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, Optional, Tuple

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_model as fm  # noqa: E402
from prediction_market_bot.c5_execution.placement.join import EPOCH  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
POLICY = REPO / "logs" / "demo_fill_policy.jsonl"
MAX_OUT = 55_000  # the bridge cuts the middle of an output over 60,000 B
FILLED_STATUS = frozenset({"executed", "filled"})
DIST_EDGES = (0.0, 1.0, 2.0, 5.0)  # cents from the order's own touch, toward crossing positive
LIFE_EDGES = (30.0, 65.0, 120.0)  # seconds from submit to the cancel landing
OUTCOMES = ("sent", "filled", "cancelled", "ended", "cancel_failed", "no_cancel_row")
NF = ("cancelled", "ended", "cancel_failed", "no_cancel_row")


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def dist_cents(side: str, price_yes, book: dict) -> Optional[float]:
    """Cents the order sits past its OWN touch toward crossing (0 = at the touch, negative = behind it). YES rests on the bid, NO on the ask."""
    p = _f(price_yes)
    if p is None or not isinstance(book, dict):
        return None
    t = _f(book.get("yes_bid")) if side == "yes" else _f(book.get("yes_ask"))
    if t is None:
        return None
    return round(((p - t) if side == "yes" else (t - p)) * 100.0, 2)


def bucket(v: Optional[float], edges: Tuple[float, ...], unit: str) -> str:
    if v is None:
        return "na"
    lo = None
    for e in edges:
        if v <= e:
            return f"<={e:g}{unit}" if lo is None else f"({lo:g},{e:g}]{unit}"
        lo = e
    return f">{edges[-1]:g}{unit}"


def _fill_count(resp) -> float:
    """Contracts already filled when the cancel landed, from the cancel response's order object (0 when absent)."""
    o = resp.get("order", resp) if isinstance(resp, dict) else None
    if not isinstance(o, dict):
        return 0.0
    for k in ("fill_count", "fill_count_fp", "taker_fill_count", "taker_fill_count_fp", "maker_fill_count", "maker_fill_count_fp"):
        v = _f(o.get(k))
        if v:
            return v
    return 0.0


def local_filled(c: Optional[tuple]) -> bool:
    """The cancel path's own evidence of a fill: a terminal status of executed / filled, or a cancel that found part of the order filled."""
    return bool(c) and ((c[0] == "terminal" and c[2] in FILLED_STATUS) or (c[0] == "cancelled" and c[2] == "partial"))


HOURS_EDGES = (2.0, 6.0, 12.0, 24.0)  # hours to start
SPREAD_EDGES = (1.0, 2.0, 4.0)  # cents


def _spread_c(book) -> Optional[float]:
    if not isinstance(book, dict):
        return None
    sp = _f(book.get("spread"))
    if sp is None and _f(book.get("yes_ask")) is not None and _f(book.get("yes_bid")) is not None:
        sp = _f(book["yes_ask"]) - _f(book["yes_bid"])
    return None if sp is None else round(sp * 100.0, 2)


def load_orders(path: Path, epoch: datetime = EPOCH) -> Dict[str, tuple]:
    """order_id -> (day, sport, family, arm, placement, dist_cents, submit_ts_epoch_s, day_hours_bucket). One pass, nothing else kept."""
    out: Dict[str, tuple] = {}
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict) or r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id"):
                continue
            t = parse_ts(r.get("ts"))
            if t is None or t < epoch:
                continue
            tk = str(r.get("ticker") or "")
            series = tk.split("-")[0]
            side = str(r.get("side") or "")
            out[str(r["order_id"])] = (t.strftime("%Y-%m-%d"), str(r.get("sport") or "?"), fm.family_of(series), str(r.get("arm") or "?"),
                                       str(r.get("placement") or "rest_touch"), dist_cents(side, r.get("price_yes"), r.get("book_at_submit")),
                                       t.timestamp(), _f(r.get("hours_to_start")), _spread_c(r.get("book_at_submit")))
    return out


def load_cancels(path: Path, ids: set) -> Dict[str, tuple]:
    """order_id -> (kind, seconds_after_submit_is_computed_later_ts, status). kind: cancel_ok / ended / cancel_failed. The last word wins,
    except that a transient cancel_failed followed by a cancel row is overridden by it."""
    out: Dict[str, tuple] = {}
    if not path.exists():
        return out
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if not isinstance(r, dict):
                continue
            oid, ev = str(r.get("order_id") or ""), r.get("event")
            if oid not in ids:
                continue
            t = parse_ts(r.get("ts"))
            ts = t.timestamp() if t else None
            if ev == "cancel_ok":
                out[oid] = ("cancelled", ts, "partial" if _fill_count(r.get("response")) > 0 else None)
            elif ev == "cancel_already_terminal":
                out[oid] = ("terminal", ts, str(r.get("order_status") or "").lower())
            elif ev == "cancel_failed" and (oid not in out or out[oid][0] == "cancel_failed"):
                out[oid] = ("cancel_failed", ts, None)
    return out


def classify(oid: str, filled_ids: Optional[set], cancels: Dict[str, tuple]) -> Tuple[str, Optional[float]]:
    c = cancels.get(oid)
    if filled_ids is not None and oid in filled_ids:
        return "filled", None
    if c is None:
        return "no_cancel_row", None
    kind, ts, status = c
    if kind == "terminal":
        if filled_ids is None and status in FILLED_STATUS:  # local proxy, only when the venue fills were not pulled
            return "filled", None
        return "ended", ts
    return kind, ts


def aggregate(orders: Dict[str, tuple], cancels: Dict[str, tuple], filled_ids: Optional[set]):
    cells: Dict[tuple, Counter] = defaultdict(Counter)
    for oid, o in orders.items():  # the cross-check: fills the local cancel path saw, whatever the venue pull says
        if local_filled(cancels.get(oid)):
            cells[(o[0], o[1], o[2], o[3], o[4])]["local_filled"] += 1
    nf_dist: Dict[tuple, Counter] = defaultdict(Counter)
    nf_life: Dict[tuple, Counter] = defaultdict(Counter)
    for oid, (day, sport, fam, arm, plc, dist, t0, _h, _sp) in orders.items():
        k = (day, sport, fam, arm, plc)
        out, ts = classify(oid, filled_ids, cancels)
        cells[k]["sent"] += 1
        cells[k][out] += 1
        if out != "filled":
            nf_dist[k][bucket(dist, DIST_EDGES, "c")] += 1
            nf_life[k]["na" if ts is None else bucket(ts - t0, LIFE_EDGES, "s")] += 1
    return cells, nf_dist, nf_life


def by_context(orders: Dict[str, tuple], cancels: Dict[str, tuple], filled_ids: Optional[set]):
    """(day, 'h:<bucket>' or 's:<bucket>') -> [sent, filled]: how the day's orders split by hours to start and by spread at submit."""
    out: Dict[tuple, list] = defaultdict(lambda: [0, 0])
    for oid, o in orders.items():
        f = 1 if classify(oid, filled_ids, cancels)[0] == "filled" else 0
        for key in ("h:" + bucket(o[7], HOURS_EDGES, "h"), "s:" + bucket(o[8], SPREAD_EDGES, "c")):
            out[(o[0], key)][0] += 1
            out[(o[0], key)][1] += f
    return out


def render_context(ctx) -> str:
    lines = ["\nPER DAY x CONTEXT (sent/filled): h = hours to start, s = spread at submit"]
    keys = sorted({k[1] for k in ctx})
    for d in sorted({k[0] for k in ctx}):
        lines.append(f"  {d[5:]} " + " ".join(f"{k}={ctx[(d, k)][0]}/{ctx[(d, k)][1]}" for k in keys if (d, k) in ctx))
    return "\n".join(lines)


def _fmt_counter(c: Counter) -> str:
    return " ".join(f"{k}:{v}" for k, v in sorted(c.items()))


def render(cells, nf_dist, nf_life, meta: dict, max_out: int = MAX_OUT) -> str:
    lines = [f"order attribution {meta['read_utc']}  epoch {meta['epoch']}  fills source: {meta['fills_source']}",
             f"orders read {meta['orders']}  cancel rows matched {meta['cancel_rows']}  (no settlement / close / markout / won field is read)"]
    days = sorted({k[0] for k in cells})
    lines.append("\nPER DAY (all sports): " + " ".join(OUTCOMES) + " local_filled (the cancel path's own fill evidence, cross-check of 'filled')")
    for d in days:
        c = Counter()
        for k, v in cells.items():
            if k[0] == d:
                c.update(v)
        lines.append(f"  {d}  " + " ".join(f"{o}={c[o]}" for o in OUTCOMES) + f" local_filled={c['local_filled']}")
    lines.append("\nPER DAY x SPORT x FAMILY: " + " ".join(OUTCOMES) + " local_filled")
    agg: Dict[tuple, Counter] = defaultdict(Counter)
    for k, v in cells.items():
        agg[(k[0], k[1], k[2])].update(v)
    for k in sorted(agg):
        lines.append("  %s %-3s %-10s " % k + " ".join(f"{agg[k][o]}" for o in OUTCOMES + ("local_filled",)))
    lines.append("\nPER DAY x SPORT x FAMILY x ARM x PLACEMENT (non-fill distance from own touch | cancel delay buckets)")
    head = len("\n".join(lines))
    for k in sorted(cells):
        v = cells[k]
        row = "  %s %s %s %s %s  " % (k[0][5:], k[1], k[2], k[3], k[4]) + " ".join(f"{v[o]}" for o in OUTCOMES)
        if any(v[o] for o in NF):
            row += "  | " + _fmt_counter(nf_dist[k]) + " | " + _fmt_counter(nf_life[k])
        head += len(row) + 1
        if head > max_out:
            lines.append("  ... truncated at the bridge cap; narrow with --since")
            break
        lines.append(row)
    return "\n".join(lines)


def pull_filled(orders: Dict[str, tuple]) -> Tuple[Optional[set], str]:
    """(set of filled order ids, source). Pages the venue's fills once; keeps order ids only. (None, why) when there is no demo client."""
    try:
        import arm_orders_read as aor
        from prediction_market_bot.c5_execution.placement import fill_join as fj
        client, why = aor.demo_client()
        if client is None:
            return None, why or "no demo client"
        got = fj.pull_fills(client._get, set(orders))
        if not got["complete"]:
            return None, "venue fills pull incomplete: " + str(got.get("error"))
        return {str(f["order_id"]) for f in got["fills"]}, "venue /portfolio/fills (order id + time only)"
    except Exception as e:  # noqa: BLE001
        return None, "venue fills unavailable: " + type(e).__name__


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--orders", type=Path, default=ORDERS)
    ap.add_argument("--policy", type=Path, default=POLICY)
    ap.add_argument("--since", default=None, help="YYYY-MM-DD: only orders on or after this day (default: last 21 days)")
    ap.add_argument("--no-venue", action="store_true", help="use the local cancel-path terminal status as the fill proxy; no network")
    a = ap.parse_args(argv)
    now = datetime.now(timezone.utc)
    orders = load_orders(a.orders)
    since = a.since or datetime.fromtimestamp(now.timestamp() - 21 * 86400, timezone.utc).strftime("%Y-%m-%d")
    orders = {k: v for k, v in orders.items() if v[0] >= since}
    cancels = load_cancels(a.policy, set(orders))
    filled, src = (None, "local terminal status (proxy)") if a.no_venue else pull_filled(orders)
    if filled is None and not a.no_venue:
        src = "local terminal status (proxy); " + src
    cells, nd, nl = aggregate(orders, cancels, filled)
    print(render_context(by_context(orders, cancels, filled)))
    print(render(cells, nd, nl, {"read_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "epoch": EPOCH.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                 "fills_source": src, "orders": len(orders), "cancel_rows": len(cancels)}))
    try:
        import resource
        rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        print(f"\npeak RSS {rss / (1024 * 1024 if sys.platform == 'darwin' else 1024):.0f} MB")
    except Exception:  # noqa: BLE001
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
