#!/usr/bin/env python3
"""W150.3 (B-196 / risk 2): a PAGED twin of exec_fills_export.py for H-EXEC-4 Look 2 (and Look 3 via the same plan).
exec_fills_export.py is imported, NOT edited: its ``export_rows`` builds the rows, this file only splits them. The bridge cuts the middle of
any task output over 60,000 bytes and exec_fills_export marks a header with row_bytes >= 52,000 as cut ("a cut export must not be scored").
Pages split the forward fills by fill_ts - whole fill_ts groups only, so one fill_ts is never on two pages - each page under PAGE_CAP bytes.
READ-ONLY box task: demo GETs only, writes nothing. ``--page N`` (default 1); the header carries ``pages`` and the plan, so the scorer
knows how many runs it needs and can check the pages add up (total_rows, plan_sha identical across pages; run them back to back).
No outcome is printed by the plan or by scripts/exec_fills_count_read.py; the rows themselves are the export's rows, unchanged."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
import exec_fills_export as ee  # noqa: E402

PAGE_CAP = 45_000          # bytes of rows per page; exec_fills_export's own "fits" line is 52,000 and the bridge cuts at 60,000 (header ~0.6 KB)
FILL_TS = ee.COLS.index("fill_ts")


def line(row) -> str:
    return json.dumps(row, separators=(",", ":"), default=str)


def plan_pages(rows, cap: int = PAGE_CAP) -> list:
    """Greedy pages over whole fill_ts groups, in fill_ts order. Each page: {page, from_fill_ts, to_fill_ts, rows, row_bytes}.
    A single fill_ts group over ``cap`` cannot be split without splitting a timestamp: that is refused, not cut."""
    groups: dict = {}
    for r in rows:
        groups.setdefault(r[FILL_TS], []).append(len(line(r)) + 1)
    pages, cur = [], None
    for ts in sorted(groups):
        n, b = len(groups[ts]), sum(groups[ts])
        if b > cap:
            raise ValueError(f"{n} fills share fill_ts {ts} and are {b} bytes, over the {cap}-byte page cap")
        if cur is None or cur["row_bytes"] + b > cap:
            cur = {"page": len(pages) + 1, "from_fill_ts": ts, "to_fill_ts": ts, "rows": 0, "row_bytes": 0}
            pages.append(cur)
        cur["to_fill_ts"] = ts
        cur["rows"] += n
        cur["row_bytes"] += b
    return pages


def page_rows(rows, plan, page: int) -> list:
    """The page's rows, in the export's own order (the order export_rows returned them), restricted to the page's fill_ts range."""
    p = plan[page - 1]
    return [r for r in rows if p["from_fill_ts"] <= r[FILL_TS] <= p["to_fill_ts"]]


def plan_sha(plan) -> str:
    return hashlib.sha256(json.dumps([[p["from_fill_ts"], p["to_fill_ts"], p["rows"]] for p in plan]).encode()).hexdigest()[:16]


def render(res: dict, page: int, cap: int = PAGE_CAP):
    """(exit code, header dict, row lines) for one page of the read ``res`` (fill_join.run's result)."""
    head, rows = ee.export_rows(res["records"])
    plan = plan_pages(rows, cap)
    head.update(read_utc=res["read_utc"], horizon=res["horizon"], cols=list(ee.COLS), total_rows=len(rows),
                total_row_bytes=sum(len(line(r)) + 1 for r in rows), pages=len(plan), plan=plan, plan_sha=plan_sha(plan), page_cap=cap)
    if not plan or not 1 <= page <= len(plan):
        head.update(page=page, error=f"page {page} does not exist: {len(plan)} page(s)", rows=0, row_bytes=0, fits_bridge_cap=True)
        return (0 if not plan and page == 1 else 3), head, []
    mine = page_rows(rows, plan, page)
    lines = [line(r) for r in mine]
    head.update(page=page, rows=len(lines), row_bytes=sum(len(x) + 1 for x in lines))
    head["fits_bridge_cap"] = head["row_bytes"] < 52_000
    return 0, head, lines


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    page = int(argv[argv.index("--page") + 1]) if "--page" in argv else 1
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        print(json.dumps({"error": why}))
        return 1
    orders, _ = fj.load_placed(ee.LOG)
    res = fj.run(orders, client._get)
    code, head, lines = render(res, page)
    print(json.dumps(head, default=str))
    for x in lines:
        print(x)
    return code


if __name__ == "__main__":
    sys.exit(main())
