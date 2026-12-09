#!/usr/bin/env python3
"""W133.2: why demo arm orders do not fill, per book - placement vs lifetime vs market. READ-ONLY, writes nothing, no verdict.
See placement/fill_cause.py for the cause rules and what is not logged. Output bounded for the box-task bridge (60 KB)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402

ORDERS = REPO / "logs" / "arm_orders" / "orders.jsonl"
POLICY = REPO / "logs" / "demo_fill_policy.jsonl"


def compute(sample: int = 40, client=None, orders=ORDERS, policy=POLICY) -> dict:
    if client is None:
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            return {"error": why}
    return fc.run(orders, policy, client._get, sample)


def render(res: dict, top: int = 10) -> str:
    if res.get("error"):
        return "fill_cause_read: " + res["error"]
    h = res["horizon"]
    L = [f"TRADE TAPE: {res.get('tape_venue', 'production (read before 2026-12-09: GG-2073)')} venue",
         f"fill cause {res['read_utc']}  epoch {res['epoch']}  orders joined {h['orders_joined']}  cancels logged {res['cancels_logged']}  "
         f"fills complete={h['fills_complete']}  trade calls ok {res['trade_stats']['trade_calls']} failed {res['trade_stats']['trade_failed']}",
         "cause (sampled unfilled): placement | queue | through | lifetime | market ; offsets in ticks, 0 = at the own-side touch", ""]

    def cs(b):
        return " ".join(f"{c[:4]}{b[c]}" for c in fc.CAUSES)
    L.append("SPORTS")
    for s, b in res["sports"].items():
        L.append(f"{s:<4} placed {b['placed']:>5} filled {b['filled']:>4} rate {b['fill_rate']} no_book {b['no_book']} | "
                 f"cause n{b['cause_n']}: {cs(b)}")
    L += ["", f"TOP {top} BOOKS"]
    for b in res["books"][:top]:
        o, lt, c = b["offset_ticks"], b["fill_latency_s"], b["cause_sample"]
        L.append(f"{b['sport']}/{b['family']}/{b['arm']}/{b['side']}: placed {b['placed']} filled {b['filled']} rate {b['fill_rate']} "
                 f"no_book {b['no_book']} | offset med {o['median']} at {o['at_touch']} in {o['inside']} behind {o['behind']} (n{o['n']}) "
                 f"spread {b['spread_median']} queue {b['queue_ahead_median']} ordered {b['ordered_median']} | "
                 f"fill latency med {lt['median']}s n{lt['n']} hazard/3rds {lt['hazard_thirds']} unfilled rest {b['unfilled_rest_s_median']}s "
                 f"n{b['unfilled_rest_n']} | cause n{c['n']}/{c['unfilled']}: {cs(c)}")
        L.append("    flow if k ticks inside (prints/eligible): " + " ".join(f"k{k}:{v['with_print']}/{v['eligible']}" for k, v in b["flow_by_offset"].items())
                 + " | fill by placement: " + " ".join(f"{k} {v['filled']}/{v['resolved']}" for k, v in b["by_placement"].items()))
    L.append(f"books total {len(res['books'])}")
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--sample", type=int, default=40, help="unfilled orders per book (top 12 books) checked against public trades")
    a = ap.parse_args(argv)
    res = compute(a.sample)
    print(json.dumps(res, default=str)[:55000] if a.json else render(res, a.top))
    return 0 if not res.get("error") else 1


if __name__ == "__main__":
    sys.exit(main())
