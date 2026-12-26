"""W182.5 replay inputs: one past night per sport from the saved public trades, plus each leg's quote at the trade's minute.

Reads ticker, time, price, taker side, contracts and legs. Never reads a result. Quotes are public candlesticks, at most the runner's budget.
The saved trades are the 169.1 sample (windows before each hour), not every trade of the night, and hold no open asks.

    python3 12_EXPLORATORY/parlay_182/replay_inputs.py
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "scripts"))
sys.path.insert(0, str(HERE.parent))

import run_parlay_log as R  # noqa: E402
from _fence import safe_out  # noqa: E402

SRC = HERE.parent / "pot_of_gold" / "w169_1_public_combos.jsonl.gz"
NIGHTS = {"NFL": "2026-12-06", "NBA": "2026-12-16", "NHL": "2026-12-03"}


def main() -> None:
    rows = [json.loads(x) for x in gzip.open(SRC, "rt")]
    get = R.Calls()
    for sport, night in NIGHTS.items():
        tickets: dict = {}
        for r in sorted((r for r in rows if "legs" in r and r.get("sport") == sport and r.get("night") == night), key=lambda r: r["ts"]):
            t = tickets.get(r["ticker"])
            if t is None:
                tickets[r["ticker"]] = {"ticker": r["ticker"], "kind": "trade", "ts": R.stamp(r["ts"]), "paid": r["price"], "taker": r["taker"],
                                        "trades": 1, "contracts": r["contracts"], "legs": r["legs"], "ask": None}
            else:
                t["trades"] += 1
                t["contracts"] += r["contracts"]
        counts = Counter(traded_tickets=len(tickets))
        use = [t for t in tickets.values() if 2 <= len(t["legs"]) <= 4]
        counts["not_two_to_four_legs"] = len(tickets) - len(use)
        before = get.n
        R.quotes_for(get, use, counts)
        counts["quote_calls"] = get.n - before
        now = max(t["ts"] for t in use)
        blob = json.dumps({"tickets": use, "counts": dict(counts), "since": now - 86400, "now": now}, separators=(",", ":"))
        safe_out(HERE / f"replay_inputs_{sport.lower()}.json.gz").write_bytes(gzip.compress(blob.encode(), mtime=0))
        print(sport, night, dict(counts))


if __name__ == "__main__":
    main()
