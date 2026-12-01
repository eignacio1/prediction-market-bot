"""W136.3 (EXP-NFLD1-001): board_v3 known-answer tests. Flag OFF must leave board_v2 output byte-identical."""
import hashlib

import numpy as np
import pytest

from prediction_market_bot.nfl_engine import board_v3 as b3
from prediction_market_bot.nfl_engine.board_v2 import Library, price_board
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext

N = 6000


def _lib(n=4000, seed=1):
    rng = np.random.default_rng(seed)
    m = np.round(rng.normal(0, 13, n)).astype(int)
    t = np.round(rng.normal(45, 9, n)).astype(int).clip(10, 90)
    t = t + (t - m) % 2
    return Library(m, t, np.zeros(n), np.full(n, 45.0), np.zeros(n, int))


def _fc(**kw):
    return WeatherContext(source="forecast", lead_h=24.0, roof="outdoors", **kw)


def _digest(board):
    return hashlib.sha256(board.m.tobytes() + board.t.tobytes() + board.p.tobytes()).hexdigest()


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    assert not b3.nfl_engine_v3_on()


def test_flag_off_is_byte_identical_to_v2(monkeypatch):
    lib = _lib()
    ref = _digest(price_board(lib, 2.5, 47.5))
    cond = b3.GameConditions(_fc(wind_mph=25, temp_f=30, precip_mm=2.0))
    monkeypatch.delenv("PM_NFL_ENGINE_V3", raising=False)
    assert _digest(b3.price_game(lib, 2.5, 47.5, cond)) == ref
    monkeypatch.setenv("PM_NFL_ENGINE_V3", "off")
    assert _digest(b3.price_game(lib, 2.5, 47.5, cond)) == ref
    monkeypatch.setenv("PM_NFL_ENGINE_V3", "on")          # on but no conditions: still v2, untouched
    assert _digest(b3.price_game(lib, 2.5, 47.5, None)) == ref


def test_flag_on_returns_v3(monkeypatch):
    monkeypatch.setenv("PM_NFL_ENGINE_V3", "on")
    got = b3.price_game(_lib(), 2.5, 47.5, b3.GameConditions(_fc(wind_mph=25)))
    assert _digest(got) != _digest(price_board(_lib(), 2.5, 47.5))


def test_wind_lowers_total_and_calm_is_neutral():
    calm = b3.price_board_v3(b3.GameConditions(_fc(wind_mph=5, temp_f=60, precip_mm=0)), 3.0, 45.0, n=N)
    wind = b3.price_board_v3(b3.GameConditions(_fc(wind_mph=25, temp_f=60, precip_mm=0)), 3.0, 45.0, n=N)
    assert abs(calm.d_total) < 1e-9
    assert wind.d_total < -1.0
    assert wind.board.p_total_ge(46) < calm.board.p_total_ge(46)


def test_neutral_board_is_anchored_to_the_market():
    r = b3.price_board_v3(b3.GameConditions(_fc(wind_mph=25)), 3.0, 45.0, n=N)
    from prediction_market_bot.nfl_engine.board_v2 import _median_gap
    assert abs(_median_gap(r.neutral_board.m, r.neutral_board.p, 3.0)) < 2e-3
    assert abs(_median_gap(r.neutral_board.t, r.neutral_board.p, 45.0)) < 2e-3


def test_matchup_direction():
    strong = b3.SideCross(xp=0.15, xr=0.05, xk=-0.05)
    base = b3.price_board_v3(b3.GameConditions(_fc(wind_mph=5, temp_f=60)), 0.0, 45.0, n=N)
    adv = b3.price_board_v3(b3.GameConditions(_fc(wind_mph=5, temp_f=60), home=strong), 0.0, 45.0, n=N)
    assert adv.d_margin > base.d_margin + 0.5


def test_same_seed_same_draws():
    cond = b3.GameConditions(_fc(wind_mph=18, temp_f=35))
    h1, a1 = b3.simulate(cond, 3000, 7)
    h2, a2 = b3.simulate(cond, 3000, 7)
    assert (h1 == h2).all() and (a1 == a2).all()


def test_realised_weather_is_refused():
    with pytest.raises(Exception):
        b3.simulate(b3.GameConditions(WeatherContext(source="realised", wind_mph=20)), 100, 1)


def test_late_forecast_is_refused():
    with pytest.raises(Exception):
        b3.simulate(b3.GameConditions(WeatherContext(source="forecast", lead_h=2.0, wind_mph=20, roof="outdoors")), 100, 1)


def test_dome_zeroes_weather():
    r = b3.price_board_v3(b3.GameConditions(WeatherContext(source="forecast", lead_h=24.0, roof="dome", wind_mph=30, temp_f=10, precip_mm=3)), 3.0, 45.0, n=3000)
    assert abs(r.d_total) < 1e-9
