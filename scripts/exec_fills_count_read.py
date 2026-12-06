#!/usr/bin/env python3
"""W150.3 (B-196 / risk 2): COUNT-ONLY read of H-EXEC-4's export size. Runs exec_fills_export's own join and ``export_rows`` (imported, not
edited) and prints ONE JSON line: rows, bytes, whether the plain export fits the bridge cap, and the page plan of
exec_fills_export_paged. It prints no row and no outcome column (no won, fill_price, fee, markout): counts, bytes and fill_ts boundaries only.
READ-ONLY box task: demo GETs only, writes nothing. Decides which task the Look runs: see B196_W150_3.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
import exec_fills_export as ee  # noqa: E402
import exec_fills_export_paged as pg  # noqa: E402

CAP = 52_000  # exec_fills_export's own "a cut export must not be scored" line


def summary(res: dict) -> dict:
    head, rows = ee.export_rows(res["records"])
    row_bytes = sum(len(pg.line(r)) + 1 for r in rows)
    plan = pg.plan_pages(rows)
    return {"read_utc": res["read_utc"], "cut": head["cut"], "forward_filled": head["forward_filled"],
            "pre_cut_filled_not_exported": head["pre_cut_filled_not_exported"], "rows": len(rows), "row_bytes": row_bytes,
            "bytes_per_row": round(row_bytes / len(rows), 1) if rows else None, "bridge_cap": CAP, "fits_bridge_cap": row_bytes < CAP,
            "headroom_bytes": CAP - row_bytes, "page_cap": pg.PAGE_CAP, "pages": len(plan), "plan": plan, "plan_sha": pg.plan_sha(plan),
            "use": "exec_fills_export" if row_bytes < CAP else "exec_fills_export_paged"}


def main() -> int:
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        print(json.dumps({"error": why}))
        return 1
    orders, _ = fj.load_placed(ee.LOG)
    print(json.dumps(summary(fj.run(orders, client._get)), default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
