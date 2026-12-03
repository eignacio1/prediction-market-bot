#!/usr/bin/env python3
"""W137.5: read-only per-fill export for H-EXEC-4's first look (12_EXPLORATORY/edge_location/exec_fills/PREREG.md).

Runs the same complete fill join as fill_join_read.py, then prints ONE JSON line per filled arm order with exactly the fields the
frozen exec_fills.py reads (arm, series, hours, fill_price, fee_per_contract, won, markout.close, fill_ts, ticker) - no order ids.
Only fills whose first fill time is after the freeze (2026-11-20T20:00Z) are exported (the judged population); the pre-cut rows are
only counted, in the header line. Writes nothing. markout.close is carried as the join has it (null when the join ran without
candles, which is the case for fill_join.run); the primary outcome does not use it.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402

CUT = "2026-11-20T20:00:00+00:00"
LOG = REPO / "logs" / "arm_orders" / "orders.jsonl"
FIELDS = ("arm", "series", "hours", "fill_price", "fee_per_contract", "won", "fill_ts", "ticker")


def export_rows(recs, cut: str = CUT):
    """(header, rows): rows = forward filled records slimmed to FIELDS + markout_close + filled=True; header counts what was left out."""
    rows, pre, nots = [], 0, 0
    for r in recs:
        if not r.get("filled") or not r.get("fill_ts"):
            continue
        if r["fill_ts"] <= cut:
            pre += 1
            continue
        row = {k: r.get(k) for k in FIELDS}
        row["filled"] = True
        row["markout"] = {"close": (r.get("markout") or {}).get("close")}
        rows.append(row)
        nots += r.get("won") is None
    return {"cut": cut, "forward_filled": len(rows), "forward_unsettled_or_void": nots, "pre_cut_filled_not_exported": pre}, rows


def main() -> int:
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        print(json.dumps({"error": why}))
        return 1
    orders, _ = fj.load_placed(LOG)
    res = fj.run(orders, client._get)
    head, rows = export_rows(res["records"])
    head["read_utc"], head["horizon"] = res["read_utc"], res["horizon"]
    print(json.dumps(head, default=str))
    for r in rows:
        print(json.dumps(r, separators=(",", ":"), default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
