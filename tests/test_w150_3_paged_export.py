"""W150.3 (B-196): the paged twin of exec_fills_export. Proves (1) the concatenated pages equal ONE uncapped export on a fixture, (2) every
page is under the cap and no fill_ts straddles two pages, (3) the count-only read prints no outcome column, (4) both box tasks are
allowlisted read-only, (5) the twin imports exec_fills_export unchanged and nothing in Look 2's closure imports the twin."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import arm_orders_read as aor  # noqa: E402
import box_tasks  # noqa: E402
import exec_fills_count_read as cr  # noqa: E402
import exec_fills_export as ee  # noqa: E402
import exec_fills_export_paged as pg  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402


def records(n=300, dup_every=7):
    """n forward fills; every ``dup_every``-th shares its fill_ts with the previous (ties must stay on one page); some pre-cut and unfilled."""
    out = []
    for i in range(n):
        ts = 1000 + (i - (i % dup_every == 0 and i > 0))        # a repeated fill_ts every few rows
        out.append({"filled": True, "arm": "RIDE" if i % 3 else "FADE", "hours": 1.5 + i % 9, "fill_price": 0.30 + (i % 40) / 100,
                    "fee_per_contract": 0.01, "won": [True, False, None][i % 3], "ticker": f"KXNBASPREAD-G{i}-AAA5",
                    "fill_ts": f"2026-12-0{1 + i % 5}T{(ts // 60) % 24:02d}:{ts % 60:02d}:00+00:00"})
    out.append({"filled": True, "fill_ts": "2026-11-01T00:00:00+00:00", "ticker": "KXNBASPREAD-OLD-A"})      # pre-cut: counted, not exported
    out.append({"filled": False, "fill_ts": None, "ticker": "KXNBASPREAD-NOFILL-A"})
    return out


RES = {"read_utc": "2026-12-08T10:00:00Z", "horizon": {"fixture": True}}


def all_pages(recs, cap):
    code, head, lines = pg.render({**RES, "records": recs}, 1, cap)
    pages = [(head, lines)]
    for k in range(2, head["pages"] + 1):
        c, h, ls = pg.render({**RES, "records": recs}, k, cap)
        assert c == 0
        pages.append((h, ls))
    return pages


@pytest.mark.parametrize("cap", [900, 2_500, 6_000, 45_000])
def test_concatenated_pages_equal_one_uncapped_export(cap):
    recs = records()
    head0, rows0 = ee.export_rows(recs)
    export_lines = [pg.line(r) for r in rows0]
    pages = all_pages(recs, cap)
    got = [x for _, ls in pages for x in ls]
    assert len(pages) == (1 if cap == 45_000 else len(pages)) and (len(pages) > 1 if cap < 6_000 else True)
    assert sorted(got) == sorted(export_lines) and len(got) == len(export_lines) == head0["forward_filled"]    # same rows, none lost, none doubled
    by_ts = lambda ls: sorted(ls, key=lambda x: (json.loads(x)[ee.COLS.index("fill_ts")], x))   # noqa: E731
    assert by_ts(got) == by_ts(export_lines)
    if len(pages) == 1:
        assert got == export_lines                                                         # one page IS the export, same order
    for h, ls in pages:
        assert h["row_bytes"] == sum(len(x) + 1 for x in ls) and h["row_bytes"] <= cap and h["rows"] == len(ls)
        assert h["total_rows"] == len(export_lines) and h["pages"] == len(pages) and h["plan_sha"] == pages[0][0]["plan_sha"]
        assert {k: h[k] for k in ("cut", "forward_filled", "forward_unsettled_or_void", "pre_cut_filled_not_exported")} == \
               {k: head0[k] for k in ("cut", "forward_filled", "forward_unsettled_or_void", "pre_cut_filled_not_exported")}
    assert sum(h["rows"] for h, _ in pages) == h["total_rows"]
    assert sum(h["row_bytes"] for h, _ in pages) == h["total_row_bytes"]


def test_within_a_page_the_export_order_is_kept_and_no_fill_ts_is_on_two_pages():
    recs = records()
    _, rows0 = ee.export_rows(recs)
    pages = all_pages(recs, 2_500)
    seen = []
    for h, ls in pages:
        rows = [json.loads(x) for x in ls]
        assert rows == [r for r in rows0 if r in rows]                                       # a subsequence of the export, order kept
        ts = {r[ee.COLS.index("fill_ts")] for r in rows}
        assert not (ts & set(seen))                                                          # no fill_ts shared with an earlier page
        seen += list(ts)
        assert min(ts) == h["plan"][h["page"] - 1]["from_fill_ts"] and max(ts) == h["plan"][h["page"] - 1]["to_fill_ts"]


def test_a_page_that_does_not_exist_is_an_error_not_an_empty_success():
    code, head, lines = pg.render({**RES, "records": records()}, 99, 2_500)
    assert code == 3 and "does not exist" in head["error"] and lines == []
    code, head, lines = pg.render({**RES, "records": []}, 1)                                  # nothing forward yet: clean, zero pages
    assert code == 0 and head["pages"] == 0 and lines == []


def test_a_single_fill_ts_over_the_cap_is_refused_not_cut():
    big = [{"filled": True, "arm": "RIDE", "hours": 3.0, "fill_price": 0.4, "fee_per_contract": 0.01, "won": True,
            "ticker": f"KXNBASPREAD-G{i}-AAA5", "fill_ts": "2026-12-02T00:00:00+00:00"} for i in range(40)]
    with pytest.raises(ValueError, match="share fill_ts"):
        pg.render({**RES, "records": big}, 1, 500)


class FakeClient:
    _get = staticmethod(lambda *a, **k: {})


def drive(monkeypatch, mod, recs, argv=None):
    monkeypatch.setattr(aor, "demo_client", lambda: (FakeClient(), None))
    monkeypatch.setattr(fj, "load_placed", lambda path: ([], {}))
    monkeypatch.setattr(fj, "run", lambda orders, get: {**RES, "records": recs})
    return mod.main() if argv is None else mod.main(argv)


def test_script_main_prints_header_then_rows(monkeypatch, capsys):
    assert drive(monkeypatch, pg, records(), []) == 0
    out = capsys.readouterr().out.splitlines()
    head = json.loads(out[0])
    assert head["page"] == 1 and head["rows"] == len(out) - 1 and head["fits_bridge_cap"] is True


def test_count_read_prints_counts_and_bytes_and_no_outcome_column(monkeypatch, capsys):
    recs = records()
    assert drive(monkeypatch, cr, recs) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1                                                                    # one line: a count, never rows
    d = json.loads(out[0])
    head, rows = ee.export_rows(recs)
    assert d["rows"] == len(rows) and d["row_bytes"] == sum(len(pg.line(r)) + 1 for r in rows)
    assert d["use"] == "exec_fills_export" and d["fits_bridge_cap"] is True and d["pages"] == 1
    blob = out[0]
    for k in ("won", "fill_price", "fee_per_contract", "markout", "KXNBASPREAD"):          # no outcome column, no ticker
        assert k not in blob.replace("fee_per_contract_UNUSED", ""), k
    assert d["headroom_bytes"] == 52_000 - d["row_bytes"]


def test_count_read_says_use_the_paged_twin_when_the_export_would_be_cut():
    many = records(900)                                                                     # > 52,000 bytes of rows
    d = cr.summary({**RES, "records": many})
    assert d["row_bytes"] >= 52_000 and d["fits_bridge_cap"] is False and d["use"] == "exec_fills_export_paged" and d["pages"] >= 2
    assert all(p["row_bytes"] <= pg.PAGE_CAP for p in d["plan"])


def test_both_tasks_are_allowlisted_read_only_and_exempt_from_the_wait_line():
    for t, script in (("exec_fills_count_read", "exec_fills_count_read.py"), ("exec_fills_export_paged", "exec_fills_export_paged.py")):
        assert box_tasks.TASKS[t].endswith("scripts/" + script) and t in box_tasks.MEM_WAIT_EXEMPT     # first output line is the JSON header
        assert not any(w in box_tasks.TASKS[t] for w in (">", "rm ", "systemctl", "git ", "tee"))
        src = (ROOT / "scripts" / script).read_text()
        assert not any(w in src for w in ("open(", "write_text", ".write(", "os.remove", "subprocess"))


def test_the_twin_imports_the_export_unchanged_and_look_2_does_not_import_the_twin():
    assert pg.ee is ee and pg.ee.export_rows is ee.export_rows
    for name in ("exec_fills_export.py", "look_3_cut.py", "ab_read.py"):
        assert "exec_fills_export_paged" not in (ROOT / "scripts" / name).read_text()
