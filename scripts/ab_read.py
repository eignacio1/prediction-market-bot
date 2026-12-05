#!/usr/bin/env python3
"""W145.2 (B-142): the A/B reader for the placement branch (PREREG_W144_3_AB s2). READ-ONLY box task: demo GETs only, writes nothing.
Runs the complete fill join (fill_join.run, unedited), re-reads logs/arm_orders/orders.jsonl by order_id for ab_arm / T_switch / ab_game,
and prints the branch-vs-control comparison. No switch recorded -> says so and exits 0. T_switch conflicts -> refuses, non-zero."""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402

LOG = REPO / "logs" / "arm_orders" / "orders.jsonl"


def main() -> int:
    try:
        ab = ar.load_ab_fields(LOG)
        given = ar.read_switch_request()
        ar.resolve_t_switch(ab, given)  # refuse before any venue call
        if not any(v.get("ab_arm") or v.get("T_switch") for v in ab.values()):
            print(ar.render(ar.read_ab([], ab, given)))
            return 0
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            print("ab_read: demo client refused: " + str(why))
            return 1
        orders, _ = fj.load_placed(LOG)
        res = fj.run(orders, client._get)
        print(ar.render(ar.read_ab(res["records"], ab, given)))
        return 0
    except ar.CutRefused as e:
        print("ab_read REFUSED: " + str(e))
        return 2


if __name__ == "__main__":
    sys.exit(main())
