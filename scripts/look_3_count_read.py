#!/usr/bin/env python3
"""W151.2 (B-201): COUNT-ONLY read of H-EXEC-4 Look 3's export size, the twin of exec_fills_count_read.py. Runs look_3_cut's own pull and row
function (imported, not re-implemented) and prints ONE JSON line: rows, bytes, whether the plain look_3_cut fits the bridge cap, the page plan,
how many orders the D14 amendment excluded (placement = earned_leaf_taker), and which task the look must run. COUNTS AND BYTES ONLY: no row,
no outcome, fill-price, fee or P&L column, no ticker, no per-page hash. READ-ONLY box task: demo GETs only, nothing written.
A refusal (T_switch conflict) prints the refusal and exits 2, exactly as look_3_cut does."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
import look_3_cut as l3  # noqa: E402
import look_3_cut_paged as pg  # noqa: E402


def summary(res, ab, given) -> dict:
    head, rows, cut = l3.cut_rows(res, ab, given)
    lines = [l3.row_line(r) for r in rows]
    row_bytes = sum(len(x) + 1 for x in lines)
    plan = pg.plan_pages(lines)
    use = l3.which_export(row_bytes)
    tasks = ["look_3_cut"] if use == l3.USE_SINGLE else [f"look_3_cut_paged_p{p['page']}" for p in plan]
    return {"read_utc": res["read_utc"], "rows": len(rows), "row_bytes": row_bytes,
            "bytes_per_row": round(row_bytes / len(rows), 1) if rows else None, "bridge_cap": l3.CAP,
            "fits_bridge_cap": row_bytes < l3.CAP, "headroom_bytes": l3.CAP - row_bytes,
            "page_cap": pg.PAGE_CAP, "pages": len(plan), "page_tasks_available": pg.PAGE_TASKS, "enough_page_tasks": len(plan) <= pg.PAGE_TASKS,
            "plan": [{k: p[k] for k in ("page", "row_from", "row_to", "rows", "row_bytes")} for p in plan],
            "plan_sha": pg.plan_sha(plan, len(rows), cut),
            "pre_cut_filled_not_exported": head["pre_cut_filled_not_exported"],
            "t_switch": cut.get("t_switch"), "dropped_orders": cut.get("dropped_orders"), "dropped_filled": cut.get("dropped_filled"),
            "kept_orders": cut.get("kept_orders"),
            "dropped_earned_leaf_taker": cut.get("dropped_earned_leaf_taker", 0),
            "dropped_earned_leaf_taker_filled": cut.get("dropped_earned_leaf_taker_filled", 0),
            "use": use, "run": tasks}


def main() -> int:
    try:
        res, ab, given, why = l3.pull()
        if res is None:
            print(json.dumps({"error": why}))
            return 1
        out = summary(res, ab, given)
    except ar.CutRefused as e:
        print(json.dumps({"look_3_cut": "REFUSED", "reason": str(e)}))
        return 2
    except ValueError as e:
        print(json.dumps({"look_3_count_read": "REFUSED", "reason": str(e)}))
        return 2
    print(json.dumps(out, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
