"""W153.1 (GG-2060): live_v2 reads a persisted copy of its two-season window table; the frame, rows and status are unchanged.
Applies when: live_v2.run prices the board. Doesn't: change a price (rows digest compared in the replay harness, see handoff)."""
import os
import sys
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))


@pytest.fixture(scope="module")
def raw(tmp_path_factory):
    import w148_2_replay_harness as h
    out = tmp_path_factory.mktemp("nbav2w")
    h.nba_v2_prep(out)
    return out / "raw"


def test_window_equals_built_then_loads_without_building(raw, monkeypatch):
    from prediction_market_bot.nba_engine import live as L, live_v2 as L2
    built = L.load_history(str(raw), min_season=L.SEASON - 1)
    first = L2.window_history(str(raw))                       # writes
    pd.testing.assert_frame_equal(first, built)
    assert (raw / L2.WINDOW_FILE).exists()
    monkeypatch.setattr(L2.L, "load_history", lambda *a, **k: (_ for _ in ()).throw(AssertionError("must load, not build")))
    pd.testing.assert_frame_equal(L2.window_history(str(raw)), built)


def test_changed_store_or_corrupt_copy_rebuilds(raw, monkeypatch):
    from prediction_market_bot.nba_engine import live as L, live_v2 as L2
    L2.window_history(str(raw))
    calls, real = [], L2.L.load_history
    monkeypatch.setattr(L2.L, "load_history", lambda *a, **k: calls.append(1) or real(*a, **k))
    t = sorted((raw / "team_box").glob("*.parquet"))[0]
    os.utime(t, ns=(t.stat().st_atime_ns, t.stat().st_mtime_ns + 10 ** 9))
    L2.window_history(str(raw))
    assert len(calls) == 1
    L2.window_history(str(raw))
    assert len(calls) == 1
    (raw / L2.WINDOW_FILE).write_bytes(b"junk")
    pd.testing.assert_frame_equal(L2.window_history(str(raw)), real(str(raw), min_season=L.SEASON - 1))
    assert len(calls) == 2   # the corrupt copy was rebuilt (`real` bypasses the counter)
