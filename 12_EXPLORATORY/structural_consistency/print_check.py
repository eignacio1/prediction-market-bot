"""W170.2 add-on: did the two legs of a violation ever TRADE at paying prices? Public prints only (EXPLORATORY).

A leg is bought by a taker on that side at that side's price, so a print is evidence the price was takeable. For every pair
of prints (one per leg) within ``span_s`` of the violating stamp, the pair pays when 1 - price_a - price_b - both fees > 0.
``closest`` returns the paying pair with the smallest time gap whose two prints are each at least ``min_count`` contracts.

Prints come from ``scripts/archive_dense_capture.py --mode history --want <json> --out <dir>``; this file reads that
directory and writes nothing.
"""
import argparse
import gzip
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def epoch(stamp: str) -> float:
    """'2026-11-22T21:10:41.90915Z' -> epoch seconds (any number of fraction digits)."""
    whole = datetime.strptime(stamp[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    return whole + float("0" + (stamp[19:].rstrip("Z") or ".0"))


def leg_prints(rows, ticker: str, side: str, at: float, span_s: float):
    """[(seconds from ``at``, price of ``side``, contracts)] for taker buys of ``side`` ('yes' / 'no')."""
    out = []
    for r in rows:
        if r["ticker"] != ticker or r["taker_side"] != side:
            continue
        dt = epoch(r["created_time"]) - at
        if abs(dt) <= span_s:
            out.append((dt, float(r[side + "_price_dollars"]), float(r["count_fp"])))
    return out


def closest(a, b, fee_a, fee_b, min_count: float = 1.0):
    """(gap_s, net, print_a, print_b) or None. Smallest gap first, then largest net."""
    best = None
    bs = [y for y in b if y[2] >= min_count]
    for x in a:
        if x[2] < min_count:
            continue
        fx = fee_a(x[1])
        for y in bs:
            net = 1.0 - x[1] - y[1] - fx - fee_b(y[1])
            if net <= 1e-9:
                continue
            key = (abs(x[0] - y[0]), -net)
            if best is None or key < best[0]:
                best = (key, (key[0], net, x, y))
    return None if best is None else best[1]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--prints", type=Path, required=True, help="the --out directory of the history pull")
    ap.add_argument("--at", type=float, required=True, help="violating snapshot, epoch seconds")
    ap.add_argument("--leg", action="append", required=True, help="TICKER:yes|no, given twice")
    ap.add_argument("--span", type=float, default=900.0)
    a = ap.parse_args(argv)
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from prediction_market_bot.quant import money

    rows = []
    for p in sorted(a.prints.glob("TRADE_PRINTS/history/*.jsonl.gz")):
        with gzip.open(p, "rt") as fh:
            rows += [json.loads(line) for line in fh]
    legs = [s.rsplit(":", 1) for s in a.leg]
    pr = [leg_prints(rows, t, s, a.at, a.span) for t, s in legs]
    fees = [lambda price, s=t.split("-")[0]: float(money.fee(s, price, 1, side="taker", phase="prelive")) for t, _ in legs]
    out = {"legs": a.leg, "taker_prints_in_span": [len(x) for x in pr]}
    for label, floor in (("any_size", 0.0), ("one_contract", 1.0)):
        hit = closest(pr[0], pr[1], fees[0], fees[1], floor)
        out[label] = None if hit is None else {"gap_s": round(hit[0], 1), "net": round(hit[1], 4),
                                               "a": [round(v, 2) for v in hit[2]], "b": [round(v, 2) for v in hit[3]]}
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
