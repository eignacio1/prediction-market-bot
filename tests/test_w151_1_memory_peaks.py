"""W151.1 (B-149): the NHL router's event-store read is streamed; the order feed and every ledger file are unchanged.
Applies when: run_nhl_shadow_staked rows reach on_row (the arm-orders feed, H-EXEC-4's population). Doesn't: measure RSS (tests/w151_1_replay_harness.py does)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

pd = pytest.importorskip("pandas")
pytest.importorskip("pyarrow")
ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "tests" / "fixtures" / "mem_w151_1"
sys.path.insert(0, str(FIX))


@pytest.fixture(scope="module")
def small(tmp_path_factory):
    import build_fixture
    out = tmp_path_factory.mktemp("fx_small")
    build_fixture.build(out, "small")
    return out


def test_order_replay_byte_identical_to_pre_change_golden(small):
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "w151_1_replay_harness.py"), str(small)], capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-2000:]
    got = json.loads(r.stdout.strip().splitlines()[-1])
    gold = json.loads((FIX / "order_replay_golden.json").read_text())
    assert got["on_row_n"] == gold["on_row_n"] > 0
    assert got["decision_sha"] == gold["decision_sha"]   # discrete router / filter / side decisions; whole-row sha is float-version dependent


def test_streamed_state_tables_equal_whole_file_read(small, monkeypatch):
    """The streamed loader returns the frames the old whole-file read built (same rows, same order; ``type`` as a category)."""
    from prediction_market_bot.decision_trees import filter_supply as fs
    from prediction_market_bot.nhl_engine import factors_w112 as fx
    store = str(small / "exp_output" / "NHL_EVENTS")
    seen = {}
    real = fx.shot_quality_rolling

    def spy_q(ev, g, *a, **k):
        seen["ev"] = ev.copy()
        return real(ev, g, *a, **k)
    monkeypatch.setattr(fx, "shot_quality_rolling", spy_q)
    real_d = fx.deployment_rolling
    monkeypatch.setattr(fx, "deployment_rolling", lambda sh, g, *a, **k: (seen.__setitem__("sh", sh.copy()), real_d(sh, g, *a, **k))[1])
    fs._NHL_STATE.clear()
    assert fs._nhl_state(store) is not None
    old_ev = pd.read_parquet(f"{store}/events_2025.parquet", columns=["game_id", "type", "x", "y", "owner_team_id"],
                             filters=[("type", "in", list(fx.UNBLOCKED))])
    old_sh = pd.read_parquet(f"{store}/shifts_2025.parquet", columns=["game_id", "team_id", "player_id", "duration_s"]) \
        .groupby(["game_id", "team_id", "player_id"], as_index=False)["duration_s"].sum()
    new_ev = seen["ev"].assign(type=seen["ev"]["type"].astype(object))
    pd.testing.assert_frame_equal(new_ev.reset_index(drop=True), old_ev.reset_index(drop=True))
    pd.testing.assert_frame_equal(seen["sh"].reset_index(drop=True), old_sh.reset_index(drop=True))
