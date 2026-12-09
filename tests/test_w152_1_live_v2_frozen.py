"""W152.1 (B-149, Hard Rule 4): live_v2's frozen fit is persisted beside the raw store and loaded, not refitted every run.
Applies when: live_v2.run prices the NBA board. Doesn't: change a price (rows / status digests are compared in tests/w148_2_replay_harness.py runs)."""
import json
import sys
from pathlib import Path

import pytest

pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))


@pytest.fixture(scope="module")
def raw(tmp_path_factory):
    import w148_2_replay_harness as h
    out = tmp_path_factory.mktemp("nbav2")
    h.nba_v2_prep(out)
    return out / "raw"


def test_persisted_fit_equals_a_fresh_fit_and_is_loaded_second_time(raw, monkeypatch):
    from prediction_market_bot.nba_engine import live as L, live_v2 as L2
    f = raw / L2.FROZEN_FILE
    f.unlink(missing_ok=True)
    fresh = L2.fit_frozen(L.load_history(str(raw), min_season=min(L2.TRAIN_SEASONS) - 1))
    first = L2.frozen_params(str(raw))                 # no file: fits and writes
    assert f.exists() and first == fresh and L2.params_hash(first) == L2.params_hash(fresh)
    monkeypatch.setattr(L2, "fit_frozen", lambda *a, **k: (_ for _ in ()).throw(AssertionError("must load, not fit")))
    second = L2.frozen_params(str(raw))                # file matches: loaded
    assert second == fresh and L2.params_hash(second) == L2.params_hash(fresh)


def test_a_changed_store_file_or_a_corrupt_file_refits(raw, monkeypatch):
    import os
    from prediction_market_bot.nba_engine import live_v2 as L2
    L2.frozen_params(str(raw))
    calls = []
    real = L2.fit_frozen
    monkeypatch.setattr(L2, "fit_frozen", lambda *a, **k: calls.append(1) or real(*a, **k))
    t = sorted((raw / "team_box").glob("*.parquet"))[0]
    os.utime(t, ns=(t.stat().st_atime_ns, t.stat().st_mtime_ns + 10 ** 9))
    L2.frozen_params(str(raw))
    assert len(calls) == 1                              # stamp changed: refit (and rewritten)
    L2.frozen_params(str(raw))
    assert len(calls) == 1
    (raw / L2.FROZEN_FILE).write_text("{oops")
    L2.frozen_params(str(raw))
    assert len(calls) == 2 and json.loads((raw / L2.FROZEN_FILE).read_text())["params"]["platt"]
