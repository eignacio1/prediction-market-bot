#!/usr/bin/env python3
"""W145.2 (B-142): the Look 3 export. Same wire format as exec_fills_export.py (imported, not edited), but H-EXEC-4's population is
cut to orders placed BEFORE T_switch (PREREG_W144_3_AB s3). READ-ONLY box task. T_switch comes from the orders' own field and the
recorded switch request (12_EXPLORATORY/exec_placement/SWITCH_REQUEST.md); if any order carries ab_arm / T_switch and none is given,
or the sources disagree, it prints the reason and exits 2 with no rows. No switch anywhere: identical to exec_fills_export."""
from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
import exec_fills_export as ee  # noqa: E402


def main() -> int:
    try:
        ab = ar.load_ab_fields(ee.LOG)
        given = ar.read_switch_request()
        ar.resolve_t_switch(ab, given)  # refuse before any venue call
        import arm_orders_read as aor
        client, why = aor.demo_client()
        if client is None:
            print(json.dumps({"error": why}))
            return 1
        orders, _ = fj.load_placed(ee.LOG)
        res = fj.run(orders, client._get)
        kept, cut = ar.look_3_cut(res["records"], ab, given)
    except ar.CutRefused as e:
        print(json.dumps({"look_3_cut": "REFUSED", "reason": str(e)}))
        return 2
    head, rows = ee.export_rows(kept)
    lines = [json.dumps(r, separators=(",", ":"), default=str) for r in rows]
    head.update(read_utc=res["read_utc"], horizon=res["horizon"], cols=list(ee.COLS), rows=len(lines),
                row_bytes=sum(len(x) + 1 for x in lines), look_3_cut=cut)
    head["fits_bridge_cap"] = head["row_bytes"] < 52_000
    print(json.dumps(head, default=str))
    for x in lines:
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
