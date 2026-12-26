#!/usr/bin/env python3
"""W183.6: once a night, how often a DEMO order filled, by sport and market, from the order and fill logs. READ-ONLY on the venue.

Writes lesson rows named ``demo_rest_fill`` to logs/fills_back/execution_demo.jsonl. No choice reads them (demo is not the real
market) and nothing here reads an outcome, a price paid or a profit. The real-market fill and cost lessons come from
12_EXPLORATORY/fills_back_183/build.py and are not refreshed by this line.

Usage: run_fills_back_nightly.py            (writes)    |    --print (prints, writes nothing)
"""
from __future__ import annotations

import json
import resource
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

OUT = REPO / "logs" / "fills_back" / "execution_demo.jsonl"
FLOOR_MB = 280
MARKET = {"spread": "SPREAD", "total": "GAME_TOTAL", "team_total": "TEAM_TOTAL", "moneyline": "MONEYLINE"}
RENAME = {("NHL", "SPREAD"): "NHL_PUCK_LINE", ("MLB", "SPREAD"): "MLB_RUN_LINE"}


def mem_available_mb(path: str = "/proc/meminfo") -> float:
    try:
        with open(path) as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return float(line.split()[1]) / 1024
    except OSError:
        pass
    return float("inf")


def lesson_rows(books: list, through: str) -> list:
    """One row per sport and per (sport, market family); taker books and families with no market name are left out."""
    total: dict = {}
    for b in books:
        if b.get("placement") == "taker" or not b.get("resolved"):
            continue
        fam = MARKET.get(b["family"])
        market = RENAME.get((b["sport"], fam), f"{b['sport']}_{fam}") if fam else None
        for key in ((b["sport"], "*"), (b["sport"], market)):
            if key[1]:
                t = total.setdefault(key, [0, 0])
                t[0] += b["filled"]
                t[1] += b["resolved"]
    return [{"layer": "execution", "name": "demo_rest_fill", "sport": s, "market": m, "band": "*", "value": round(k / n, 5),
             "se": round((k / n * (1 - k / n) / n) ** 0.5, 5), "games": 0, "through": through,
             "source": f"DEMO exchange, {n} orders (games not counted, se ignores clustering): logs/arm_orders/orders.jsonl"}
            for (s, m), (k, n) in sorted(total.items())]


def main(argv=None, client=None, orders=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    free = mem_available_mb()
    if free < FLOOR_MB:
        print(f"fills_back skipped: {free:.0f} MB available, floor {FLOOR_MB} MB")
        return 0
    import fill_cause_read as fcr
    orders = fcr.ORDERS if orders is None else Path(orders)
    if not orders.exists():
        print(f"fills_back: no order log at {orders}")
        return 1
    res = fcr.compute(sample=0, client=client, orders=orders)
    if res.get("error"):
        print("fills_back: " + res["error"])
        return 1
    now = datetime.now(timezone.utc)
    rows = lesson_rows(res["books"], now.strftime("%Y-%m-%d"))
    for r in rows:
        print(f"  {r['sport']:<4} {r['market']:<18} fill {r['value'] * 100:5.1f}% (DEMO)  {r['source'].split(',')[1].split('(')[0].strip()}")
    if "--print" not in argv and rows:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        tmp.replace(OUT)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)
    print(f"fills_back {now:%Y-%m-%dT%H:%MZ} rows {len(rows)} orders {res['horizon']['orders_joined']} "
          f"fills_complete {res['horizon']['fills_complete']} peak_rss {peak:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
