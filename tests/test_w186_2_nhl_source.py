"""W186.2: with PM_NHL_SOURCE_STAMP on a row says which goalie file and where absences came from; off, the draws and stamp are unchanged."""
from __future__ import annotations

import numpy as np

from prediction_market_bot.nhl_engine import board_draws_v1 as BD
from tests.test_w160_4_nhl_board_draws import AS_OF, FEAT_AS_OF, FIT, _row


def _emit():
    return BD.emit_game_draws(FIT, _row(), game_id="g", as_of=AS_OF, features_as_of=FEAT_AS_OF, n=2000, seed=5, rates=(3.2, 2.8))


def test_off_is_unchanged_and_on_only_adds_to_the_stamp(monkeypatch):
    monkeypatch.delenv(BD.SOURCE_FLAG, raising=False)
    off = _emit()
    monkeypatch.setenv(BD.SOURCE_FLAG, "1")                     # only "on" turns it on
    near = _emit()
    monkeypatch.setenv(BD.SOURCE_FLAG, "on")
    on = _emit()
    assert off.inputs_stamp == near.inputs_stamp and "absences" not in off.inputs_stamp
    assert np.array_equal(off.home, on.home) and np.array_equal(off.away, on.away) and on.model_id == off.model_id
    assert set(on.inputs_stamp) - set(off.inputs_stamp) == {"absences"}
    assert on.inputs_stamp["absences"]["status"] == "unknown" and "GG-2205" in on.inputs_stamp["absences"]["say"]
    assert on.inputs_stamp["goalie"]["file"] is None and on.inputs_stamp["goalie"]["say"]


def test_a_named_file_and_its_age():
    snap = {"present": True, "snapshot_at_utc": "2026-12-10T14:00:00Z"}
    out = BD.source_stamp(snap, "BOS-MTL-2026-12-10", "2026-12-10T16:00:00Z", None, None)
    assert out["goalie"]["file"] == "goalies-2026-12-10.jsonl" and out["goalie"]["age_hours"] == 2.0
