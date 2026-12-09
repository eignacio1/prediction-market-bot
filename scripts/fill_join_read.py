#!/usr/bin/env python3
"""W131.3 / B-136: the complete fill join - E1 / E2 / E3 per book from EVERY post-epoch demo arm order. READ-ONLY.

Pages demo GET /portfolio/fills and /portfolio/settlements to the end once each, joins to every placed order by order_id
(placement/fill_join.py, which reuses placement/join.py and its exact Kalshi fee), prints a compact table. Writes nothing.
No verdict: no frozen test reads this; it is the measurement.
Output is bounded for the box-task bridge (60 KB): top books by orders are printed, the rest are summed in 'other'.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402

LOG = REPO / "logs" / "arm_orders" / "orders.jsonl"


def compute(log=LOG, client=None) -> dict:
    """The whole read, as a dict (records dropped). ``client`` None -> the demo client; a refusal comes back as {"error": why}."""
    if client is None:
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            return {"error": why}
    orders, meta = fj.load_placed(log)
    res = fj.run(orders, client._get)
    res.pop("records", None)
    res["orders"] = meta
    return res


def render(res: dict, top: int = 10) -> str:
    if res.get("error"):
        return "fill_join_read: " + res["error"]
    h, a = res["horizon"], res["all"]
    L = [f"fill join {res['read_utc']}  epoch {res['epoch']}  post-epoch all sides (pre-epoch YES-only is not joined here)",
         f"orders joined {h['orders_joined']} (placed pre-epoch, not joined: {res['orders']['placed_pre_epoch']})",
         f"venue fills pulled {h['fills_pulled']} in {h['fills_pages']} pages complete={h['fills_complete']}"
         f"{' ERR ' + str(h['fills_error']) if h['fills_error'] else ''}; settlements {h['settlements_pulled']} complete={h['settlements_complete']}",
         f"OLDEST FILL RETURNED {h['oldest_fill']}  newest {h['newest_fill']}  newer-than-epoch={h['oldest_fill_newer_than_epoch']}  "
         f"orders before that horizon (unresolvable) {h['orders_before_fill_horizon']}",
         f"market results: {res['market_lookups']}", ""]

    def line(name, b):
        f = lambda v: "-" if v is None else f"{v:+.3f}" if isinstance(v, float) else str(v)
        return (f"{name:<34} placed {b['placed']:>5} unres {b['unresolved']:>4} filled {b['filled']:>4} "
                f"(full {b['filled_full']}/part {b['filled_partial']}) rate {f(b['fill_rate'])} n{b['fill_rate_n']} | "
                f"settled {b['settled']} E2 {f(b['E2_before_fees'])}/{f(b['E2_after_fees'])} (n{b['E2_contracts']}) | "
                f"E3 win fills {f(b['E3_win_fills'])} n{b['E3_n_fills']} vs non-fills {f(b['E3_win_nonfills'])} n{b['E3_n_nonfills']}")
    L.append("ALL        " + line("all", a))
    for s, b in res["sports"].items():
        L.append(line(s, b))
    L += ["", f"TOP {top} BOOKS (sport/family/arm/side) by placed; E2 = before/after fees per filled contract"]
    for b in res["books"][:top]:
        L.append(line(f"{b['sport']}/{b['family']}/{b['arm']}/{b['side']}", b))
    L.append(f"books total {len(res['books'])}")
    if res.get("earned_leaf_taker"):  # W152.4 (GG-2064): only when such an order exists, so a log without one prints exactly as before
        L += ["", "EARNED-LEAF TAKER (own rows: crossed to the far touch, 20 s life; never inside ALL / sports / books above; D14)"]
        for b in res["earned_leaf_taker"]:
            L.append("TAKER " + line(b["label"], b))
    return "\n".join(L)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--top", type=int, default=10)
    a = ap.parse_args(argv)
    res = compute()
    if a.json:
        print(json.dumps(res, default=str)[:55000])
    else:
        print(render(res, a.top))
    return 0 if not res.get("error") else 1


if __name__ == "__main__":
    sys.exit(main())
