"""W137.5: the per-fill export carries exactly the frozen fields, forward fills only, no order ids, and is allowlisted read-only."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import box_tasks  # noqa: E402
import exec_fills_export as ee  # noqa: E402


def rec(ts, filled=True, won=True, **kw):
    base = {"order_id": "SECRET-1", "arm": "FADE", "series": "KXNBASPREAD", "hours": 3.0, "fill_price": 0.4, "fee_per_contract": 0.02,
            "won": won, "fill_ts": ts, "ticker": "KXNBASPREAD-26DEC01LALPHX-LAL5", "filled": filled, "markout": {}}
    base.update(kw)
    return base


def test_forward_only_no_ids_exact_fields():
    head, rows = ee.export_rows([rec("2026-11-21T00:00:00+00:00"), rec("2026-11-19T00:00:00+00:00"), rec(None), rec("2026-11-22T00:00:00+00:00", filled=False)])
    assert head["forward_filled"] == 1 and head["pre_cut_filled_not_exported"] == 1
    assert set(rows[0]) == set(ee.FIELDS) | {"filled", "markout"}
    assert "order_id" not in rows[0] and rows[0]["markout"] == {"close": None}


def test_cut_boundary_is_not_judged():
    head, rows = ee.export_rows([rec("2026-11-20T20:00:00+00:00")])
    assert rows == [] and head["pre_cut_filled_not_exported"] == 1


def test_unsettled_counted():
    head, _ = ee.export_rows([rec("2026-11-21T00:00:00+00:00", won=None)])
    assert head["forward_unsettled_or_void"] == 1


def test_allowlisted_read_only():
    assert box_tasks.TASKS["exec_fills_export"].endswith("scripts/exec_fills_export.py")
