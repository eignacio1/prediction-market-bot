#!/usr/bin/env python3
"""W151.2 (B-201): a PAGED twin of look_3_cut.py for H-EXEC-4 Look 3 (2026-12-15). look_3_cut.py's own row function (``cut_rows``: the
ab_read.look_3_cut cut with the D14 earned-leaf-taker exclusion, then exec_fills_export.export_rows) is IMPORTED, never re-implemented.
This file only splits its rows, in the export's own order, into contiguous pages each under PAGE_CAP bytes, so the pages concatenate to the
unpaged output byte for byte. The bridge cuts the middle of any output over 60,000 bytes, and a cut export must never be scored.

BOX MODE (read-only, demo GETs only, nothing written): ``--page N`` (default 1). The box bridge takes no arguments, so box_tasks.py has one
allowlisted line per page (look_3_cut_paged_p1 .. _p4). Every page prints the SAME unpaged header look_3_cut prints (totals), then a
``look_3_cut_paged`` object (page i / N, row range, sha256 of this page's rows, the whole plan, plan_sha, total_rows), then the page's rows.
Each run pulls fresh. plan_sha covers every row of every page and the cut counts, so a fill that lands between two runs changes it.

SCORER MODE (local, not a box task): ``--assemble p1.txt p2.txt ...`` takes the saved output of every page and prints the unpaged output
look_3_cut would have printed, or REFUSES (exit 2, no rows) when a page is missing, doubled, truncated, altered, from a different plan, or
a run was refused. There is no partial score: an assembled export is all N pages or nothing."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
import look_3_cut as l3  # noqa: E402

PAGE_CAP = 45_000   # bytes of rows per page: look_3_cut's own "fits" line is 52,000, the bridge cuts at 60,000 (header + page object ~1.5 KB)
PAGE_TASKS = 4      # box_tasks.py carries look_3_cut_paged_p1 .. _p{PAGE_TASKS}; a plan needing more pages must be refused, not run short
KEY = "look_3_cut_paged"


class PagesRefused(Exception):
    """The pages do not add up to one export. Raised by assemble; never caught into a partial score."""


def digest(lines) -> str:
    return hashlib.sha256("".join(x + "\n" for x in lines).encode()).hexdigest()


def plan_pages(lines, cap: int = PAGE_CAP) -> list:
    """Greedy contiguous pages over the export's own row order. Each: {page, row_from, row_to (1-based, inclusive), rows, row_bytes, sha}.
    No rows: one empty page (so a scorer still has a page to read). A single row over ``cap`` is refused, not cut."""
    pages, cur = [], None
    for i, x in enumerate(lines, 1):
        b = len(x) + 1
        if b > cap:
            raise ValueError(f"row {i} is {b} bytes, over the {cap}-byte page cap")
        if cur is None or cur["row_bytes"] + b > cap:
            cur = {"page": len(pages) + 1, "row_from": i, "row_to": i - 1, "rows": 0, "row_bytes": 0}
            pages.append(cur)
        cur["row_to"] = i
        cur["rows"] += 1
        cur["row_bytes"] += b
    if not pages:
        pages = [{"page": 1, "row_from": 1, "row_to": 0, "rows": 0, "row_bytes": 0}]
    for p in pages:
        p["sha"] = digest(lines[p["row_from"] - 1:p["row_to"]])
    return pages


def plan_sha(plan, total_rows: int, cut) -> str:
    """Covers every page's range and rows hash, the total, and the cut counts (so the D14 count and t_switch must agree across runs too)."""
    body = {"total_rows": total_rows, "pages": [[p["row_from"], p["row_to"], p["sha"]] for p in plan], "cut": cut}
    return hashlib.sha256(json.dumps(body, sort_keys=True, default=str).encode()).hexdigest()[:16]


def render(res, ab, given, page: int, cap: int = PAGE_CAP):
    """(exit code, header dict, row lines) for one page. The header is look_3_cut's unpaged header, plus the paging object."""
    head, rows, cut = l3.cut_rows(res, ab, given)
    lines = [l3.row_line(r) for r in rows]
    plan = plan_pages(lines, cap)
    out = l3.compose_header(head, res, cut, lines)
    psha = plan_sha(plan, len(lines), cut)
    meta = {"pages": len(plan), "plan": plan, "plan_sha": psha, "total_rows": len(lines), "total_row_bytes": out["row_bytes"],
            "page_cap": cap, "page_tasks": PAGE_TASKS, "enough_page_tasks": len(plan) <= PAGE_TASKS}
    if not 1 <= page <= len(plan):
        out[KEY] = {**meta, "page": page, "page_exists": False}
        return 0, out, []                      # p4 of a 2-page plan: a clean "no such page", the scorer ignores it
    p = plan[page - 1]
    out[KEY] = {**meta, "page": page, "page_exists": True, "page_rows": p["rows"], "page_row_bytes": p["row_bytes"], "page_sha": p["sha"],
                "row_from": p["row_from"], "row_to": p["row_to"]}
    return 0, out, lines[p["row_from"] - 1:p["row_to"]]


def assemble(outputs):
    """Refuses on any malformed page header too: a header missing a field is a refusal, never a KeyError that a caller might swallow."""
    try:
        return _assemble(outputs)
    except (KeyError, TypeError, IndexError, AttributeError) as e:
        raise PagesRefused(f"a page header is malformed ({type(e).__name__}: {e})")


def _assemble(outputs):
    """outputs: the saved text of each page run. Returns (header, row lines, meta) equal to the unpaged look_3_cut output, or raises
    PagesRefused. Every check below refuses; none degrades to a partial result."""
    pages = []
    for k, text in enumerate(outputs, 1):
        lines = [x for x in text.splitlines() if x.strip() != ""]
        if not lines:
            raise PagesRefused(f"input {k} is empty")
        try:
            head = json.loads(lines[0])
        except ValueError:
            raise PagesRefused(f"input {k}: first line is not the JSON header (a cut or garbled output)")
        if not isinstance(head, dict):
            raise PagesRefused(f"input {k}: first line is not a JSON object")
        if head.get("look_3_cut") == "REFUSED" or head.get(KEY) == "REFUSED" or ("error" in head and KEY not in head):
            raise PagesRefused(f"input {k}: that run was refused or errored: {head.get('reason') or head.get('error')}")
        m = head.get(KEY)
        if not isinstance(m, dict):
            raise PagesRefused(f"input {k}: not a {KEY} page (no {KEY} object)")
        pages.append((head, m, lines[1:]))
    if not pages:
        raise PagesRefused("no pages given")
    m0 = pages[0][1]
    for key in ("plan_sha", "total_rows", "pages", "total_row_bytes"):
        vals = {m[key] for _, m, _ in pages if key in m}
        if len(vals) != 1 or any(key not in m for _, m, _ in pages):
            raise PagesRefused(f"the pages disagree on {key}: {sorted(map(str, vals))} (a fill or order arrived between runs, rerun every page back to back)")
    n, total = m0["pages"], m0["total_rows"]
    real = [(h, m, ls) for h, m, ls in pages if m.get("page_exists")]
    nums = sorted(m["page"] for _, m, _ in real)
    if len(set(nums)) != len(nums):
        raise PagesRefused(f"a page was given twice: {nums}")
    if nums != list(range(1, n + 1)):
        raise PagesRefused(f"pages {nums} given, {n} needed: missing {sorted(set(range(1, n + 1)) - set(nums))}")
    real.sort(key=lambda t: t[1]["page"])
    plan0 = real[0][1]["plan"]
    if any(m["plan"] != plan0 for _, m, _ in real):
        raise PagesRefused("the pages carry different plans")
    out_rows, prev = [], 0
    for h, m, ls in real:
        p = plan0[m["page"] - 1]
        if len(ls) != m["page_rows"] or len(ls) != p["rows"]:
            raise PagesRefused(f"page {m['page']} has {len(ls)} rows, its header says {m['page_rows']}: truncated or altered")
        if sum(len(x) + 1 for x in ls) != m["page_row_bytes"] or digest(ls) != m["page_sha"] or m["page_sha"] != p["sha"]:
            raise PagesRefused(f"page {m['page']}: its rows do not match their sha256 / byte count")
        if m["row_from"] != prev + 1 or m["row_from"] != p["row_from"] or m["row_to"] != p["row_to"] or m["row_to"] - m["row_from"] + 1 != len(ls):
            raise PagesRefused(f"page {m['page']}: row range {m['row_from']}..{m['row_to']} does not follow row {prev}")
        prev = m["row_to"]
        out_rows += ls
    if prev != total or len(out_rows) != total:
        raise PagesRefused(f"assembled {len(out_rows)} rows to row {prev}, the plan says {total}")
    if sum(len(x) + 1 for x in out_rows) != m0["total_row_bytes"]:
        raise PagesRefused("assembled byte count differs from the plan's total_row_bytes")
    cut = real[0][0].get("look_3_cut")
    if plan_sha(plan0, total, cut) != m0["plan_sha"]:
        raise PagesRefused("plan_sha does not recompute from the plan, the rows hashes and the cut counts")
    head = {k: v for k, v in real[0][0].items() if k != KEY}
    meta = {"pages": n, "plan_sha": m0["plan_sha"], "read_utc_per_page": [h.get("read_utc") for h, _, _ in real]}
    return head, out_rows, meta


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--assemble" in argv:
        files = argv[argv.index("--assemble") + 1:]
        try:
            head, rows, _ = assemble([Path(f).read_text() for f in files])  # ledger-read-ok: local scorer mode; each file is one saved page output, under 60 KB (the bridge cap)
        except (PagesRefused, OSError) as e:
            print(json.dumps({KEY: "REFUSED", "reason": str(e)}))
            return 2
        print(json.dumps(head, default=str))
        for x in rows:
            print(x)
        return 0
    page = int(argv[argv.index("--page") + 1]) if "--page" in argv else 1
    try:
        res, ab, given, why = l3.pull()
        if res is None:
            print(json.dumps({"error": why}))
            return 1
        code, head, lines = render(res, ab, given, page)
    except ar.CutRefused as e:
        print(json.dumps({"look_3_cut": "REFUSED", "reason": str(e)}))
        return 2
    except ValueError as e:
        print(json.dumps({KEY: "REFUSED", "reason": str(e)}))
        return 2
    print(json.dumps(head, default=str))
    for x in lines:
        print(x)
    return code


if __name__ == "__main__":
    sys.exit(main())
