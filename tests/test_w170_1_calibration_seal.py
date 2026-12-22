"""W170.1: the calibration set holds no sealed row (H-POOLED-1) and no game before its window."""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

D = Path(__file__).resolve().parent.parent / "12_EXPLORATORY" / "market_calibration"
sys.path.insert(0, str(D))
from seal import FIRST_DAY, classify_series, sealed  # noqa: E402


def t(s):
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)


def test_spread_families_sealed_from_dec_14_only():
    for series in ("KXNFLSPREAD", "KXNBASPREAD", "KXNHLSPREAD", "KXNFL1HSPREAD"):
        assert sealed(series, t("2026-12-14T00:00:00"))
        assert not sealed(series, t("2026-12-13T23:59:00"))
    assert not sealed("KXNFLTOTAL", t("2026-12-20T00:00:00"))
    assert not sealed("KXMLBSPREAD", t("2026-12-20T00:00:00"))
    assert classify_series("KXNBAPTS") == ("NBA", "PROP")


def test_built_rows_hold_no_sealed_or_early_row():
    f = D / "rows.parquet"
    if not f.exists():
        f = D / "rows_sample.parquet"
    pq = pytest.importorskip("pyarrow.parquet")
    for r in pq.read_table(f, columns=["series", "sport", "start_ts"]).to_pylist():
        start = datetime.fromisoformat(r["start_ts"].replace("Z", "+00:00"))
        assert not sealed(r["series"], start), r
        assert start >= FIRST_DAY[r["sport"]], r
