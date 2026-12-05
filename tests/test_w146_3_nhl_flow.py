"""W146.3 / EXP-NHLINPLAY-003: NHL T4NHL-FLOW (the mid's move beyond ARITH's own price change, shrunk, capped), behind PM_NHL_INPLAY_FLOW.

Proves (fixtures, no network): the FLOW arithmetic and its frozen constants; no lookback sample = no row (never an identity copy); flag OFF
changes nothing (no FLOW file, no history file); flag ON leaves the ARITH and T5 files byte-identical to flag OFF; the history state is
bounded and pruned; nothing order-shaped; the cron line does not set the flag; the FLOW cells are not flipped by this change.
"""
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from prediction_market_bot.c1_signal_ingestion.nhl_ingest import Throttle
from prediction_market_bot.c3_forecasting import nhl_inplay_flow as nf
from prediction_market_bot.c5_execution.market_type_registry import CellStatus, ExecutionBand, MarketType, get_cell

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("nhl_inplay_shadow_flow", ROOT / "scripts" / "nhl_inplay_shadow.py")
sh = importlib.util.module_from_spec(spec)
sys.modules["nhl_inplay_shadow_flow"] = sh
spec.loader.exec_module(sh)

FIX = ROOT / "tests" / "fixtures" / "nhl_pbp_live_2026020386.json"
T0 = datetime(2026, 11, 25, 23, 0, tzinfo=timezone.utc)
TICK = "KXNHLGAME-26NOV25WPGBOS-BOS"


class _Model:
    def raw_ladder(self, _row):
        return None, 3.0, 3.0


class _Fcst:
    model = _Model()

    def _game(self, info):
        return {"game_id": 2026020386, "start_time_utc": "2026-11-25T23:00:00Z"}

    def feature_row(self, game, start):
        return {}


def _payload(period, time_remaining):
    d = json.loads(FIX.read_text())
    d["periodDescriptor"]["number"] = period
    d["clock"]["timeRemaining"] = time_remaining
    m, sec = time_remaining.split(":")
    d["clock"]["secondsRemaining"] = int(m) * 60 + int(sec)
    return d


def _run(root, now, payload, bid, ask, flow):
    def nhl(url):
        if "/score/now" in url:
            return 200, json.dumps({"games": [{"id": 2026020386, "gameState": "LIVE"}]}).encode()
        return 200, json.dumps(payload).encode()

    def kal(url):
        m = {"ticker": TICK, "event_ticker": "KXNHLGAME-26NOV25WPGBOS", "yes_bid_dollars": bid, "yes_ask_dollars": ask}
        return 200, json.dumps({"markets": [m] if "KXNHLGAME" in url else [], "cursor": ""}).encode()

    t = lambda: Throttle(interval_s=0.0, base_s=0.0)
    return sh.run_pass(root, now, _Fcst(), t(), t(), nhl, kal, run_id="T", flow=flow)


def _two_passes(root, flow, gap_min=10):
    a = _run(root, T0, _payload(3, "16:00"), "0.30", "0.34", flow)
    b = _run(root, T0 + timedelta(minutes=gap_min), _payload(3, "04:00"), "0.40", "0.44", flow)
    return a, b


def _norm(p):
    return [json.loads(x) | {"code_sha": "X", "feed_latency_ms": 0} for x in Path(p).read_text().splitlines()]


# ---- arithmetic --------------------------------------------------------------------------------------------------------
def test_frozen_constants():
    assert (nf.K_MIN, nf.K_TOL_MIN, nf.SHRINK, nf.CAP) == (10.0, 3.0, 0.25, 0.03)       # the PREREG numbers; a change is a new experiment id
    assert nf.EXPERIMENT == "EXP-NHLINPLAY-003" and nf.BAND == "T4NHL-FLOW" and nf.ENV_FLAG == "PM_NHL_INPLAY_FLOW"


def test_flow_price_arithmetic():
    now = 10_000.0
    hist = [[now - 600, 0.32, 0.50]]
    fp = nf.flow_price(0.55, 0.42, hist, now)           # mid +0.10, arith +0.05 -> resid +0.05 -> 0.25*0.05 = 0.0125 (under the cap)
    assert fp["flow_resid"] == pytest.approx(0.05)
    assert fp["p_yes"] == pytest.approx(0.55 + 0.0125) and fp["flow_capped"] is False and fp["flow_k_min_actual"] == 10.0


def test_flow_cap_and_sign():
    now = 10_000.0
    up = nf.flow_price(0.50, 0.90, [[now - 600, 0.30, 0.50]], now)       # resid +0.60 -> 0.15 -> capped to +0.03
    dn = nf.flow_price(0.50, 0.10, [[now - 600, 0.70, 0.50]], now)
    assert up["p_yes"] == pytest.approx(0.53) and up["flow_capped"] and up["flow_adj_uncapped"] == pytest.approx(0.15)
    assert dn["p_yes"] == pytest.approx(0.47)


def test_arith_move_explained_by_state_gives_zero_adjustment():
    now = 10_000.0                                       # a goal: mid and ARITH both jump 0.20 -> nothing unexplained
    fp = nf.flow_price(0.70, 0.62, [[now - 600, 0.42, 0.50]], now)
    assert fp["flow_resid"] == pytest.approx(0.0) and fp["p_yes"] == pytest.approx(0.70)


def test_probability_clamped():
    now = 10_000.0
    assert nf.flow_price(0.999, 0.99, [[now - 600, 0.5, 0.9985]], now)["p_yes"] <= 1 - nf.EPS


def test_no_usable_sample_is_none_not_identity():
    now = 10_000.0
    assert nf.flow_price(0.5, 0.5, [], now) is None
    assert nf.flow_price(0.5, 0.5, [[now - 120, 0.5, 0.5]], now) is None            # 2 min old: too recent
    assert nf.flow_price(0.5, 0.5, [[now - 1200, 0.5, 0.5]], now) is None           # 20 min old: too old
    assert nf.flow_price(0.5, 0.5, [[now - 780, 0.5, 0.5]], now) is not None        # 13 min: the edge of the tolerance
    assert nf.flow_price(0.5, 0.5, [[now - 781, 0.5, 0.5]], now) is None
    best = nf.pick_then([[now - 420, 0, 0], [now - 590, 1, 1], [now - 780, 2, 2]], now)
    assert best[1] == 1                                                                # nearest 10 min


# ---- the runner --------------------------------------------------------------------------------------------------------
def test_flag_off_writes_no_flow_and_no_history(tmp_path):
    a, b = _two_passes(tmp_path, flow=False)
    assert "flow_rows" not in a and "flow_rows" not in b
    assert not list(tmp_path.glob("*FLOW*")) and not (tmp_path / nf.HISTORY_FILE).exists()


def test_first_pass_has_no_history_so_no_flow_row(tmp_path):
    a = _run(tmp_path, T0, _payload(3, "16:00"), "0.30", "0.34", True)
    assert a["rows"] == 1 and a["flow_rows"] == 0 and a["skips"] == {"flow_no_history": 1}
    assert not (tmp_path / "NHL_MONEYLINE_T4NHL-FLOW.jsonl").exists()
    assert (tmp_path / nf.HISTORY_FILE).exists()


def test_second_pass_writes_a_real_flow_row(tmp_path):
    _, b = _two_passes(tmp_path, flow=True)
    assert b["rows"] == 1 and b["flow_rows"] == 1
    arith = _norm(tmp_path / "NHL_MONEYLINE_T4NHL-ARITH.jsonl")
    fl = json.loads((tmp_path / "NHL_MONEYLINE_T4NHL-FLOW.jsonl").read_text())
    p1, p2 = arith[0]["p_yes"], arith[1]["p_yes"]
    resid = (0.42 - 0.32) - (p2 - p1)                                            # independent arithmetic from the two ARITH rows
    adj = max(-0.03, min(0.03, 0.25 * resid))
    assert fl["band"] == "T4NHL-FLOW" and fl["mode"] == "flow" and fl["experiment"] == "EXP-NHLINPLAY-003"
    assert fl["p_arith"] == pytest.approx(p2) and fl["p_yes"] == pytest.approx(p2 + adj) and fl["flow_resid"] == pytest.approx(resid)
    assert fl["flow_k_min_actual"] == 10.0 and fl["mid"] == pytest.approx(0.42) and fl["flow_mid_then"] == pytest.approx(0.32)
    assert not any(k in fl for k in ("stake", "kelly", "order_id", "contracts"))


def test_flag_on_leaves_arith_and_t5_files_unchanged(tmp_path):
    off, on = tmp_path / "off", tmp_path / "on"
    _two_passes(off, flow=False)
    _two_passes(on, flow=True)
    for name in ("NHL_MONEYLINE_T4NHL-ARITH.jsonl", "NHL_MONEYLINE_T5.jsonl"):
        assert _norm(off / name) == _norm(on / name), name
    assert {x.name for x in on.iterdir()} == {x.name for x in off.iterdir()} | {"NHL_MONEYLINE_T4NHL-FLOW.jsonl", nf.HISTORY_FILE}


def test_history_bounded_and_pruned():
    h: dict = {}
    for i in range(500):                                                          # a runaway 1-second poll never grows a ticker past the cap
        nf.record(h, "A", 1000.0 + i, 0.5, 0.5)
    assert len(h["A"]) <= nf.MAX_SAMPLES_PER_TICKER
    nf.record(h, "B", 1000.0, 0.5, 0.5)
    h2 = nf.prune(h, 1000.0 + 500 + 31 * 60)                                      # 31 min of silence: both games are over
    assert h2 == {}
    h3 = nf.prune(h, 1000.0 + 16 * 60)
    assert "A" in h3 and "B" not in h3                                            # B's one sample is past the lookback horizon
    nf.record(h, "A", 5000.0, 0.5, 0.5)
    assert all((5000.0 - s[0]) / 60 <= nf.KEEP_MIN for s in h["A"])


def test_history_file_small_for_a_full_board(tmp_path):
    h: dict = {}
    for t in range(400):                                                           # 400 tickers x a full lookback of 2-min samples
        for k in range(10):
            nf.record(h, f"KXNHLSPREAD-26NOV25WPGBOS-BOS{t}", 1000.0 + 120 * k, 0.5, 0.5)
    n = nf.save_history(tmp_path, h)
    assert n < 500_000 and nf.load_history(tmp_path) == h                          # well under the 5 MB per-pass memory budget


def test_corrupt_history_is_treated_as_empty(tmp_path):
    (tmp_path / nf.HISTORY_FILE).write_text("{not json")
    assert nf.load_history(tmp_path) == {}


# ---- safety and wiring -------------------------------------------------------------------------------------------------
def test_flow_module_imports_no_order_code():
    src = (ROOT / "src/prediction_market_bot/c3_forecasting/nhl_inplay_flow.py").read_text()
    for bad in ("kelly", "submit_order", "open_position", "venue_adapter", "c5_execution"):
        assert bad not in src.replace("kelly_fraction", ""), bad


def test_flag_is_off_in_the_shipped_cron_and_registry_cells_not_flipped():
    cron = (ROOT / "deploy" / "cron.nhl_inplay").read_text()
    assert "PM_NHL_INPLAY_FLOW" not in cron and "PM_NHL_INPLAY=1" in cron
    assert nf.enabled({}) is False and nf.enabled({"PM_NHL_INPLAY_FLOW": "1"}) is True and nf.enabled({"PM_NHL_INPLAY_FLOW": "0"}) is False
    for mt in (MarketType.NHL_MONEYLINE, MarketType.NHL_PUCK_LINE, MarketType.NHL_GAME_TOTAL):
        assert get_cell(mt, ExecutionBand.T4NHL_FLOW).status is CellStatus.NOT_IMPLEMENTED, mt      # flips only when a *_T4NHL-FLOW.jsonl row exists on the box
