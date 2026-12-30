#!/usr/bin/env python3
"""W183.6: once a night, how often a DEMO order filled, by sport and market, from the order and fill logs. READ-ONLY on the venue.

W185.5: the five demo order streams write the same line. Four log ``arm_order`` rows and go through the same fill join; the scorer
bids keep their own log, whose cancel row says what had filled. Demo fill rates only: no choice reads them and they move no worth.
H-EXEC-4 seals demo fills from 2026-11-20 on ``arm_orders``, so that stream is counted on orders placed before that date only.

Writes lesson rows named ``demo_rest_fill`` to logs/fills_back/execution_demo.jsonl. No choice reads them (demo is not the real
market) and nothing here reads an outcome, a price paid or a profit. The real-market fill and cost lessons come from
scripts/fills_back_build.py and are not refreshed by this line.

Usage: run_fills_back_nightly.py            (writes)    |    --print (prints, writes nothing)
"""
from __future__ import annotations

import json
import resource
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot import io_jsonl  # noqa: E402

OUT = REPO / "logs" / "fills_back" / "execution_demo.jsonl"
FLOOR_MB = 280
MARKET = {"spread": "SPREAD", "total": "GAME_TOTAL", "team_total": "TEAM_TOTAL", "moneyline": "MONEYLINE"}
JOINED = ("arm_orders", "props_arm_orders", "engine_arm_orders", "props_shape_orders")
SEALED_FROM = {"arm_orders": "2026-11-20"}  # H-EXEC-4 (COMMON_RULES): demo fills from this day are not read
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


def stream_name(stream: str) -> str:
    return "demo_rest_fill" if stream == "arm_orders" else f"demo_rest_fill_{stream}"


def unsealed(path: Path, before: str, into: Path) -> Path:
    """A copy of an order log holding only the rows stamped before ``before``; the fill join takes a path."""
    with io_jsonl.open_jsonl(path) as src, open(into, "w", encoding="utf-8") as out:
        for line in src:
            try:
                ts = str(json.loads(line).get("ts") or "")
            except (ValueError, AttributeError):
                continue
            if ts and ts[:10] < before:
                out.write(line if line.endswith("\n") else line + "\n")
    return into


def scorer_rows(path: Path, through: str) -> list:
    """The scorer bids: an order counts once its cancel row says how much had filled; unknown is left out."""
    placed, filled = {}, {}
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("event") == "scorer_rest_order" and r.get("ok") and r.get("order_id"):
                placed[r["order_id"]] = str(r.get("sport") or "").upper()
            elif r.get("event") == "scorer_rest_cancel" and r.get("demo_filled_before_cancel") is not None:
                filled[r.get("order_id")] = float(r["demo_filled_before_cancel"]) > 0
    books = [{"sport": sport, "family": "scorer", "filled": int(filled[o]), "resolved": 1} for o, sport in placed.items() if sport and o in filled]
    return lesson_rows(books, through, "scorer_rest")


def lesson_rows(books: list, through: str, stream: str = "arm_orders") -> list:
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
    return [{"layer": "execution", "name": stream_name(stream), "sport": s, "market": m, "band": "*", "value": round(k / n, 5),
             "se": round((k / n * (1 - k / n) / n) ** 0.5, 5), "games": 0, "through": through,
             "source": f"DEMO exchange, {n} orders (games not counted, se ignores clustering): logs/{stream}/orders.jsonl"}
            for (s, m), (k, n) in sorted(total.items())]


def main(argv=None, client=None, orders=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    free = mem_available_mb()
    if free < FLOOR_MB:
        print(f"fills_back skipped: {free:.0f} MB available, floor {FLOOR_MB} MB")
        return 0
    import fill_cause_read as fcr
    arm = fcr.ORDERS if orders is None else Path(orders)
    logs = arm.parents[1]
    now = datetime.now(timezone.utc)
    through = now.strftime("%Y-%m-%d")
    rows, joined, complete, found = [], 0, True, 0
    with tempfile.TemporaryDirectory() as tmpdir:
        for stream in JOINED:
            path = arm if stream == "arm_orders" else logs / stream / "orders.jsonl"
            if not path.exists():
                print(f"fills_back {stream}: no order log")
                continue
            found += 1
            if stream in SEALED_FROM:
                path = unsealed(path, SEALED_FROM[stream], Path(tmpdir) / "unsealed.jsonl")
            res = fcr.compute(sample=0, client=client, orders=path)
            if res.get("error"):
                print(f"fills_back {stream}: {res['error']}")
                return 1
            rows += lesson_rows(res["books"], through, stream)
            joined += res["horizon"]["orders_joined"]
            complete = complete and res["horizon"]["fills_complete"]
    scorer = logs / "scorer_rest" / "orders.jsonl"
    if scorer.exists():
        found += 1
        rows += scorer_rows(scorer, through)
    else:
        print("fills_back scorer_rest: no order log")
    if not found:
        print(f"fills_back: no order log under {logs}")
        return 1
    for r in rows:
        print(f"  {r['name']:<36} {r['sport']:<4} {r['market']:<18} fill {r['value'] * 100:5.1f}% (DEMO)  {r['source'].split(',')[1].split('(')[0].strip()}")
    if "--print" not in argv and rows:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rows))
        tmp.replace(OUT)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)
    print(f"fills_back {now:%Y-%m-%dT%H:%MZ} rows {len(rows)} orders {joined} "
          f"fills_complete {complete} peak_rss {peak:.0f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
