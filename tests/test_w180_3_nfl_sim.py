"""W180.3: the winning-margin correction, the team catch volume and the research-only played-out ending."""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pytest

from prediction_market_bot.nfl_engine import board_v3 as B3
from prediction_market_bot.nfl_engine import draws_adapter as DA
from prediction_market_bot.nfl_engine import shape_v4 as S4
from prediction_market_bot.nfl_engine import v3_players as VP
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext

COND = B3.GameConditions(WeatherContext(source="none"))
AS_OF = datetime(2026, 1, 10, tzinfo=timezone.utc)


def _game(line=3.0, total=44.5):
    return DA.nfl_game_draws(COND, line, total, "KC", "BUF", None, "g", AS_OF, n=20000, contract_cls=dict)


def _share(g, k):
    return float(np.mean(np.abs(g["home"].astype(int) - g["away"].astype(int)) == k))


def test_switch_is_off_by_default(monkeypatch):
    monkeypatch.delenv("PM_NFL_SIM_V4", raising=False)
    g = _game()
    assert g["model_id"] == DA.MODEL_ID and "margin_correction" not in g["inputs_stamp"]


def test_switch_on_moves_margins_toward_the_real_keys_and_keeps_the_centre(monkeypatch):
    monkeypatch.setenv("PM_NFL_SIM_V4", "off")
    off = _game()
    monkeypatch.setenv("PM_NFL_SIM_V4", "on")
    on = _game()
    assert on["model_id"] == DA.MODEL_ID + DA.CORRECTED_SUFFIX and "margin_correction" in on["inputs_stamp"]
    assert _share(on, 3) > _share(off, 3) + 0.03 and _share(on, 6) > _share(off, 6) + 0.01 and _share(on, 10) < _share(off, 10) - 0.005
    for g in (off, on):
        m, t = g["home"].astype(int) - g["away"].astype(int), g["home"].astype(int) + g["away"].astype(int)
        assert abs(np.median(m) - 3.0) <= 1 and abs(np.median(t) - 44.5) <= 1.5


def test_switch_on_does_not_run_the_play_rules(monkeypatch):
    monkeypatch.setenv("PM_NFL_SIM_V4", "off")
    off = B3.simulate(None, 2000, 5, neutral=True)
    monkeypatch.setenv("PM_NFL_SIM_V4", "on")
    on = B3.simulate(None, 2000, 5, neutral=True)
    assert np.array_equal(off[0], on[0]) and np.array_equal(off[1], on[1])


def test_research_ending_runs_and_a_playoff_game_has_a_winner():
    h, a = B3.simulate(None, 3000, 5, neutral=True, v4=B3.V4(B3.v4_tables(), playoff=True))
    assert len(h) == 3000 and (h != a).all()


def test_margin_factor_pools_the_tail_and_correct_margins_sums_to_one():
    assert S4.margin_factor(np.array([0, -1, 1, 9]), [2.0, 3.0]).tolist() == [2.0, 3.0, 3.0, 3.0]
    m, t = np.array([-7.0, -3.0, 3.0, 7.0]), np.array([40.0, 44.0, 44.0, 48.0])
    w = S4.correct_margins(np.full(4, 0.25), m, t, 0.0, 44.0, [1.0] * 8)
    assert w.sum() == pytest.approx(1.0)


def test_team_catch_volume_only_with_the_switch(monkeypatch):
    vol = dict(coefs=[10.0, -0.1, 0.1, 0.5], pre=40.0, catch_all=0.65)
    monkeypatch.setenv("PM_NFL_SIM_V4", "off")
    assert VP.volume_factor(vol, 3.0, 44.0) == 1.0
    monkeypatch.setenv("PM_NFL_SIM_V4", "on")
    k = VP.volume_factor(vol, 3.0, 44.0)
    assert 0.8 <= k <= 1.2 and k != 1.0 and VP.volume_factor(None, 3.0, 44.0) == 1.0
