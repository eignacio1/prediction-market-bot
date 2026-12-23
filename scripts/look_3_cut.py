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


CAP = 52_000  # the bridge cuts the middle of an output over 60,000 B; a header with row_bytes >= CAP is a cut export and must not be scored
USE_SINGLE, USE_PAGED = "look_3_cut", "look_3_cut_paged"


def pull():
    """(res, ab, given, why): the refusal checks, then the venue pull. Raises ar.CutRefused BEFORE any venue call. ``res`` is None with ``why``
    set when there is no demo client. Shared by this script, look_3_cut_paged.py and look_3_count_read.py: one cut, one pull."""
    ab = ar.load_ab_fields(ee.LOG)
    given = ar.read_switch_request()
    ar.resolve_t_switch(ab, given)  # refuse before any venue call
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        return None, ab, given, why
    orders, _ = fj.load_placed(ee.LOG)
    with fj.pj.fee_version("w92"):  # H-EXEC-4 is frozen: its fee table stays as registered (W172.6)
        return fj.run(orders, client._get), ab, given, None


def cut_rows(res, ab, given):
    """(head, rows, cut): THE row function. look_3_cut's cut (ab_read.look_3_cut, D14 included) then exec_fills_export's rows, unchanged.
    The paged twin and the count-only read call this; neither re-implements the cut."""
    kept, cut = ar.look_3_cut(res["records"], ab, given)
    head, rows = ee.export_rows(kept)
    return head, rows, cut


def row_line(row) -> str:
    return json.dumps(row, separators=(",", ":"), default=str)


def compose_header(head, res, cut, lines) -> dict:
    """The unpaged header, key for key and in the order this script has always printed it, plus ``use``."""
    head = dict(head)
    head.update(read_utc=res["read_utc"], horizon=res["horizon"], cols=list(ee.COLS), rows=len(lines),
                row_bytes=sum(len(x) + 1 for x in lines), look_3_cut=cut)
    head["fits_bridge_cap"] = head["row_bytes"] < CAP
    head["use"] = which_export(head["row_bytes"])
    return head


def which_export(row_bytes: int) -> str:
    """Which export the look must use: the single ``look_3_cut`` run below the cap, the paged run (look_3_cut_paged_p1..) at or above it."""
    return USE_SINGLE if row_bytes < CAP else USE_PAGED


def main() -> int:
    try:
        res, ab, given, why = pull()
        if res is None:
            print(json.dumps({"error": why}))
            return 1
        head, rows, cut = cut_rows(res, ab, given)
    except ar.CutRefused as e:
        print(json.dumps({"look_3_cut": "REFUSED", "reason": str(e)}))
        return 2
    lines = [row_line(r) for r in rows]
    print(json.dumps(compose_header(head, res, cut, lines), default=str))
    for x in lines:
        print(x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
