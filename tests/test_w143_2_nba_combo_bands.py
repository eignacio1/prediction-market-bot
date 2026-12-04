"""W143.2 (EXP-NBACOMBO-002): NBA combo rows carry their execution band; history is banded on read; the window and EXP-COMBO-001 population are unchanged."""
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import nba_combo_shadow as W  # noqa: E402
from prediction_market_bot.nba_engine.sgp_price import GameDraws  # noqa: E402
from prediction_market_bot.pregame_shadow.bands import row_band  # noqa: E402

SUF = "26NOV24BOSWAS"
NOW = datetime(2026, 11, 24, 22, 0, tzinfo=timezone.utc)
ML = f"KXNBAGAME-{SUF}-WAS"
TOT = f"KXNBATOTAL-{SUF}-215"


def _combo():
    legs = [(ML, "yes"), (TOT, "no")]
    return {"ticker": "C1", "mve_selected_legs": [{"event_ticker": t.split("-")[0] + "-" + SUF, "market_ticker": t, "side": s} for t, s in legs],
            "yes_ask_dollars": "0.2", "yes_ask_size_fp": "30"}


def _g():
    r = np.random.default_rng(0)
    return GameDraws(100 + r.integers(0, 20, 5000), 100 + r.integers(0, 20, 5000), {})


@pytest.mark.parametrize("mins,band", [(10, None), (15, "T3"), (30, "T3"), (59.9, "T3"), (60, None), (120, None), (179, None)])
def test_new_rows_are_tagged_with_the_band_of_their_minutes_to_tip(mins, band):
    rows = W.build_rows([_combo()], lambda s: _g(), lambda s: NOW + timedelta(minutes=mins), NOW, "r1")
    assert len(rows) == 1 and rows[0]["band"] == band and rows[0]["band_model_id"] == W.BAND_MODEL_ID
    assert rows[0]["model_id"] == W.MODEL_ID          # the EXP-COMBO-001 population key is untouched
    assert row_band(rows[0]) == band


def test_window_is_unchanged_so_t1_t2_are_not_logged():
    assert W.WINDOW_MIN == (0.0, 180.0)
    for mins in (181, 300, 600):    # T2 is 4-8 h, T1 12-48 h: outside the window, no row
        assert W.build_rows([_combo()], lambda s: _g(), lambda s: NOW + timedelta(minutes=mins), NOW, "r1") == []


def test_history_rows_are_banded_on_read_without_being_rewritten():
    old = {"model_id": "nba_combo_shadow_w128_2", "minutes_to_tip": 30.4}   # a W128.2 row: no band key
    assert "band" not in old and row_band(old) == "T3" and "band" not in old
    assert row_band({"minutes_to_tip": 120.0}) is None            # EXP-COMBO-001's T-120 row is in no band
    assert row_band({"minutes_to_tip": 20.0}) == "T3" and row_band({"minutes_to_tip": 40.0}) == "T3"   # its T-30 window (20-40 min) lies wholly in T3
    assert row_band({}) is None


def test_t3_cell_is_shadow_and_t1_t2_stay_not_implemented():
    from prediction_market_bot.c5_execution.market_type_registry import CellStatus, MarketType, get_cell
    from prediction_market_bot.execution_bands import ExecutionBand as B
    assert get_cell(MarketType.NBA_SAME_GAME_COMBO, B.T3_PRE_TIP).status is CellStatus.SHADOW
    for b in (B.T1_MULTI_DAY, B.T2_SAME_DAY):
        assert get_cell(MarketType.NBA_SAME_GAME_COMBO, b).status is CellStatus.NOT_IMPLEMENTED
