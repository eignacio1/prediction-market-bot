"""W143.3 / EXP-NHLINPLAY-002: NHL T5 (final 5 min of regulation) tagged slice of the in-play pricer.

Proves (fixtures, no network): ARITH rows are byte-identical to the pre-W143.3 runner; a T5-window row is also written as a tagged
copy to *_T5.jsonl; rows outside the window are not; nothing order-shaped; the cells stay NOT_IMPLEMENTED until real rows exist.
"""
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from prediction_market_bot.c1_signal_ingestion.nhl_ingest import Throttle
from prediction_market_bot.c5_execution.market_type_registry import CellStatus, ExecutionBand, MarketType, get_cell

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("nhl_inplay_shadow_t5", ROOT / "scripts" / "nhl_inplay_shadow.py")
sh = importlib.util.module_from_spec(spec)
sys.modules["nhl_inplay_shadow_t5"] = sh
spec.loader.exec_module(sh)

FIX = ROOT / "tests" / "fixtures" / "nhl_pbp_live_2026020386.json"
GOLDEN = ROOT / "tests" / "fixtures" / "nhl_inplay_arith_golden_pre_w143_3.jsonl"
NOW = datetime(2026, 11, 25, 23, 30, tzinfo=timezone.utc)
TICK = "KXNHLGAME-26NOV25WPGBOS-BOS"
NHL = (MarketType.NHL_MONEYLINE, MarketType.NHL_PUCK_LINE, MarketType.NHL_GAME_TOTAL)


class _Model:
    def raw_ladder(self, _row):
        return None, 3.0, 3.0


class _Fcst:
    model = _Model()

    def _game(self, info):
        return {"game_id": 2026020386, "start_time_utc": "2026-11-25T23:00:00Z"}

    def feature_row(self, game, start):
        return {}


def _payload(period=None, time_remaining=None):
    d = json.loads(FIX.read_text())
    if period is not None:
        d["periodDescriptor"]["number"] = period
        d["clock"]["timeRemaining"] = time_remaining
        m, sec = time_remaining.split(":")
        d["clock"]["secondsRemaining"] = int(m) * 60 + int(sec)
    return d


def _run(root, payload):
    def nhl(url):
        if "/score/now" in url:
            return 200, json.dumps({"games": [{"id": 2026020386, "gameState": "LIVE"}]}).encode()
        return 200, json.dumps(payload).encode()

    def kal(url):
        m = {"ticker": TICK, "event_ticker": "KXNHLGAME-26NOV25WPGBOS", "yes_bid_dollars": "0.30", "yes_ask_dollars": "0.34"}
        return 200, json.dumps({"markets": [m] if "KXNHLGAME" in url else [], "cursor": ""}).encode()

    t = lambda: Throttle(interval_s=0.0, base_s=0.0)
    return sh.run_pass(root, NOW, _Fcst(), t(), t(), nhl, kal, run_id="T")


def _lines(p):
    return Path(p).read_text().splitlines()


def test_arith_rows_byte_identical_to_pre_w143_3_runner(tmp_path):
    _run(tmp_path, _payload())
    got = (tmp_path / "NHL_MONEYLINE_T4NHL-ARITH.jsonl").read_bytes()
    # code_sha (working tree sha) and feed_latency_ms (measured per request) are the only run-dependent fields; both normalised
    norm = lambda b: [json.loads(x) | {"code_sha": "X", "feed_latency_ms": 0} for x in b.decode().splitlines()]
    assert norm(got) == norm(GOLDEN.read_bytes())
    assert [json.dumps(r, sort_keys=True) for r in norm(got)] == [json.dumps(r, sort_keys=True) for r in norm(GOLDEN.read_bytes())]


def test_row_outside_window_writes_no_t5(tmp_path):
    s = _run(tmp_path, _payload())                    # period 1, 57 min left
    assert s["rows"] == 1 and s["t5_rows"] == 0
    assert not (tmp_path / "NHL_MONEYLINE_T5.jsonl").exists()


def test_window_row_is_tagged_copy_and_arith_still_written(tmp_path):
    s = _run(tmp_path, _payload(3, "03:00"))
    assert s["rows"] == 1 and s["t5_rows"] == 1
    a = json.loads(_lines(tmp_path / "NHL_MONEYLINE_T4NHL-ARITH.jsonl")[0])
    t = json.loads(_lines(tmp_path / "NHL_MONEYLINE_T5.jsonl")[0])
    assert a["band"] == "T4NHL-ARITH" and t["band"] == "T5" and t["t5_source_band"] == "T4NHL-ARITH"
    assert a["minutes_left_reg"] == t["minutes_left_reg"] == 3.0 and a["period"] == 3
    assert {k: v for k, v in t.items() if k not in ("band", "t5_window_max_min_left", "t5_source_band")} == \
           {k: v for k, v in a.items() if k != "band"}
    assert not any(k in t for k in ("stake", "kelly", "order_id", "contracts"))


def test_window_edges():
    f = sh.in_t5_window
    assert f({"period": 3, "minutes_left_reg": 5.0}) and f({"period": 3, "minutes_left_reg": 0.01})
    assert not f({"period": 3, "minutes_left_reg": 5.01}) and not f({"period": 3, "minutes_left_reg": 0.0})
    assert not f({"period": 2, "minutes_left_reg": 3.0}) and not f({"period": 4, "minutes_left_reg": 3.0})
    assert not f({"period": 3, "minutes_left_reg": None}) and not f({})


def test_source_row_not_mutated():
    r = {"band": "T4NHL-ARITH", "market_type": "NHL_MONEYLINE", "period": 3, "minutes_left_reg": 2.0}
    before = dict(r)
    sh.t5_row(r)
    assert r == before


def test_t5_cells_and_flow_not_shadow_until_rows_exist():
    # T5 flipped by the window 2026-12-05 once real *_T5.jsonl rows existed on the box; FLOW and coarse T4 are not built
    for mt in NHL:
        assert get_cell(mt, ExecutionBand.T5_LATE_GAME).status is CellStatus.SHADOW, mt
        for b in (ExecutionBand.T4NHL_FLOW, ExecutionBand.T4_IN_PLAY):
            assert get_cell(mt, b).status is CellStatus.NOT_IMPLEMENTED, (mt, b)
        assert get_cell(mt, ExecutionBand.T4NHL_ARITH).status is CellStatus.SHADOW


# ---- the probe for the new arm (a probe per new arm) -------------------------------------------------------------------
def test_t5_probe_silent_ok_and_grace():
    from datetime import timedelta
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    now = datetime(2026, 12, 5, 3, 30, tzinfo=timezone.utc)
    H = lambda h: now - timedelta(hours=h)
    arm = lambda starts, last: sa.ArmInput(sa.SPECS["nhl_inplay_t5_shadow"], starts, last, "", runs=[H(3.4)])
    assert sa.evaluate_arm(arm([H(3.5)], None), now)["status"] == "silent"          # past the late-P3 point, no T5 row
    assert sa.evaluate_arm(arm([H(3.5)], H(0.4)), now)["status"] == "ok"
    assert sa.evaluate_arm(arm([H(1.0)], None), now)["status"] == "idle"            # not yet at the last 5 min: nothing expected


def test_t5_probe_reads_only_t5_files_and_is_wired():
    from prediction_market_bot.pregame_shadow import silent_arms as sa
    assert sa.CRON_BINDING["nhl_inplay_t5_shadow"] == (("nhl_inplay_shadow.py",), ())
    assert "nhl_inplay_t5_shadow" in sa.WRITER_COVERAGE["nhl_inplay_shadow.py"][1]
    src = (ROOT / "src/prediction_market_bot/pregame_shadow/silent_arms.py").read_text()
    assert 'dir_files(inplay, "*_T5.jsonl")' in src      # never pass_log.jsonl (written every pass, even idle)


def test_gg2050_nhl_inplay_probe_excludes_pass_log():
    """W147.5 / GG-2050: nhl_inplay_shadow must not be satisfied by pass_log.jsonl (written every pass, idle included)."""
    from pathlib import Path
    src = Path("src/prediction_market_bot/pregame_shadow/silent_arms.py").read_text()
    line = [l for l in src.splitlines() if 'arm("nhl_inplay_shadow"' in l]
    assert line
    i = src.index('arm("nhl_inplay_shadow"')
    assert 'f.name != "pass_log.jsonl"' in src[i:i + 400]
