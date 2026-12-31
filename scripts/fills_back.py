#!/usr/bin/env python3
"""W190.4: what each string's demo orders did. Five order logs and the cancel log in, one line a string out. Reads; writes one file; no order.

A line has ``kind``:
  "fills"      orders, filled, per game, seconds until the cancel answered. Only the trade: no price beyond a 20c own-price band (orders
               before PRICE_SEAL only), no profit, no outcome.
  "sealed"     NBA player props from 2026-11-01: orders sent, nothing else is read.
  "no_string"  an order that is no arm of the frame (the shape arm, combo quotes): counted.
Fill truth is the cancel log: cancel_ok -> contracts - reduced_by; already executed -> all; anything else is "unknown", counted apart and in
no rate. A rerun on the same logs writes the same bytes. 12_EXPLORATORY/board_record_190/SPEC.md."""
from __future__ import annotations

import argparse
import json
import math
import resource
import sys
from datetime import datetime
from pathlib import Path
from typing import Iterator, Optional

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.decision_trees import one_machine as OM  # noqa: E402
from prediction_market_bot.decision_trees.game_board import record as R  # noqa: E402

STREAMS = ("arm_orders", "engine_arm_orders", "props_arm_orders", "props_shape_orders", "combo")
ORDER_STREAMS = STREAMS[:4]
CANCEL_LOG = "demo_fill_policy.jsonl"
COMBO_LOG = Path("exp_output") / "COMBO_RFQ_DEMO" / "COMBO_RFQ_DEMO.jsonl"
OUT = ROOT / "exp_output" / "FILLS_BACK" / "fills.jsonl"
PRICE_SEAL = "2026-12-17"     # H-DEMO-BOOK-EXEC-1: no price of a demo-book order from here on
PROP_SEAL = "2026-11-01"      # no fill of an NBA player prop from here on
CROSSED = ("demo_cross", "branch_cross", "earned_leaf_taker", "cross")
TRADE_ARMS = tuple(a for a in OM.ARMS if a != "NO_BET")     # both ways in: the arm chose the side, the placement says how


def rows(path: Path, needles: tuple = ()) -> Iterator[dict]:
    """Parsed rows one line at a time; ``needles`` skips lines before parsing (the arm log is mostly skips)."""
    try:
        with path.open() as fh:
            for line in fh:
                if needles and not any(n in line for n in needles):
                    continue
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except FileNotFoundError:
        return


def _ts(text: str) -> Optional[float]:
    try:
        return datetime.fromisoformat(str(text).replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def sealed_prop(order: dict) -> bool:
    return str(order.get("sport", "")).upper() == "NBA" and "PLAYER" in str(order.get("market_type", "")).upper() \
        and str(order.get("ts", ""))[:10] >= PROP_SEAL


def own_price(order: dict) -> Optional[float]:
    p = order.get("price_yes")
    if p is None:
        return None
    return float(p) if order.get("side") == "yes" else 1.0 - float(p)


def contracts_of(order: dict) -> Optional[int]:
    """What submit_order sends: floor(stake / own price in whole cents), at least 1."""
    price, stake = own_price(order), order.get("stake_usd")
    if price is None or stake is None:
        return None
    cents = max(1, min(99, round(price * 100)))
    return max(1, math.floor(float(stake) / (cents / 100.0)))


def answers(path: Path, wanted: set) -> dict:
    """{order_id: (kind, value, seconds)} for the orders we hold, from the cancel log."""
    sent: dict = {}
    out: dict = {}
    for r in rows(path, needles=("cancel_",)):
        oid = r.get("order_id")
        if oid not in wanted:
            continue
        event = r.get("event")
        if event == "cancel_scheduled":
            sent[oid] = _ts(r.get("ts"))
            continue
        if event == "cancel_ok":
            body = r.get("response") or {}
            if body.get("reduced_by") is None:
                continue
            got = ("cut", float(body["reduced_by"]))
        elif event == "cancel_already_terminal" and r.get("order_status") == "executed":
            got = ("executed", None)
        else:
            continue
        a, b = sent.get(oid), _ts(r.get("ts"))
        out[oid] = got + (None if a is None or b is None else round(b - a, 1),)
    return out


def filled_of(order: dict, answer: Optional[tuple]) -> Optional[bool]:
    """True / False, or None when the logs do not say."""
    if answer is None:
        return None
    if answer[0] == "executed":
        return True
    n = contracts_of(order)
    return None if n is None else n - answer[1] > 1e-9


def string_of(order: dict) -> Optional[tuple]:
    """(sport, market, band, arm, side, way, price band) an order is the same trade as; None when no arm of the frame sends it."""
    arm = str(order.get("arm", "")).upper()
    if arm not in TRADE_ARMS or order.get("side") not in ("yes", "no"):
        return None
    way = "take" if str(order.get("placement") or "rest_touch") in CROSSED else "rest"
    price = R.price_band(own_price(order)) if str(order.get("ts", ""))[:10] < PRICE_SEAL else ""
    return (str(order.get("sport", "")).upper(), str(order.get("market_type", "")).upper(), str(order.get("band", "")),
            arm, order["side"].upper(), way, price)


def build(logs: Path, combo: Path, since: str = "", until: str = "9999") -> tuple[list, dict]:
    """-> (rows sorted, {stream: counts}). ``since`` / ``until`` are order days, for a before / after."""
    orders, ids, stats = [], set(), {}
    for stream in ORDER_STREAMS:
        st = stats[stream] = {"sent": 0, "usable": 0, "filled": 0, "unknown": 0, "sealed": 0, "no_string": 0}
        for r in rows(logs / stream / "orders.jsonl", needles=('"arm_order"',)):
            if r.get("event") != "arm_order" or not r.get("ok") or not r.get("order_id") or not since <= str(r.get("ts", ""))[:10] <= until:
                continue
            st["sent"] += 1
            if sealed_prop(r):
                st["sealed"] += 1
            elif string_of(r) is None:
                st["no_string"] += 1
            else:
                orders.append((stream, r))
                ids.add(r["order_id"])
    st = stats["combo"] = {"sent": 0, "usable": 0, "filled": 0, "unknown": 0, "sealed": 0, "no_string": 0}
    for r in rows(combo, needles=('"rfq_created"',)):
        if r.get("event") == "rfq_created" and since <= str(r.get("ts_utc", r.get("day", "")))[:10] <= until:
            st["sent"] += 1
            st["no_string"] += 1
    got = answers(logs / CANCEL_LOG, ids)
    groups: dict = {}
    for stream, order in orders:
        st, answer = stats[stream], got.get(order["order_id"])
        hit = filled_of(order, answer)
        key = string_of(order)
        g = groups.setdefault(key, {"by_game": {}, "secs": [], "unknown": 0, "streams": set()})
        g["streams"].add(stream)
        if hit is None:
            st["unknown"] += 1
            g["unknown"] += 1
            continue
        st["usable"] += 1
        st["filled"] += hit
        parts = str(order.get("ticker", "")).split("-")
        game = f"{key[0]}:{parts[1] if len(parts) > 1 else parts[0]}"
        cell = g["by_game"].setdefault(game, [0, 0])
        cell[0] += 1
        cell[1] += hit
        if answer[2] is not None:
            g["secs"].append(answer[2])
    out = []
    for key in sorted(groups):
        g = groups[key]
        line = dict(zip(("sport", "market", "band", "arm", "side", "way", "price"), key))
        line.update(kind="fills", orders=sum(v[0] for v in g["by_game"].values()), filled=sum(v[1] for v in g["by_game"].values()),
                    games=len(g["by_game"]), unknown=g["unknown"], by_game=dict(sorted(g["by_game"].items())), secs=sorted(g["secs"]),
                    streams=sorted(g["streams"]))
        out.append(line)
    for stream in STREAMS:
        st = stats[stream]
        if st["sealed"]:
            out.append({"kind": "sealed", "stream": stream, "orders": st["sealed"], "note": "0 usable, sealed"})
        if st["no_string"]:
            out.append({"kind": "no_string", "stream": stream, "bucket": "combo" if stream == "combo" else "shape", "orders": st["no_string"]})
    return out, stats


def why_none(st: dict) -> str:
    """The reason a stream gives the strings nothing."""
    if st["usable"]:
        return ""
    if not st["sent"]:
        return "0 usable, because no order in the log"
    if st["sealed"] == st["sent"]:
        return "0 usable, sealed"
    if st["no_string"] == st["sent"]:
        return "0 usable, because no arm of the frame sends it"
    return "0 usable, because the cancel log does not say what became of them"


def peak_mb() -> float:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--logs", type=Path, default=ROOT / "logs")
    ap.add_argument("--combo", type=Path, default=ROOT / COMBO_LOG)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--since", default="")
    ap.add_argument("--until", default="9999")
    ap.add_argument("--dry", action="store_true", help="count only, write nothing")
    args = ap.parse_args(argv)
    out, stats = build(args.logs, args.combo, args.since, args.until)
    for stream in STREAMS:
        st = stats[stream]
        print(f"{stream}: " + " ".join(f"{k}={v}" for k, v in st.items()) + (f"  [{why_none(st)}]" if why_none(st) else ""))
    print(f"strings touched: {sum(r['kind'] == 'fills' for r in out)}  peak_mb: {peak_mb()}")
    if not args.dry:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in out))
        print(f"wrote {len(out)} lines to {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
