"""W176.2: play the rest of an NBA game from any score and clock; periods on the board draws behind PM_NBA_PERIODS."""
import numpy as np
import pytest

from prediction_market_bot.board_draws import legs as L, price as PR
from prediction_market_bot.nba_engine import board_draws_nba as B, engine_v2 as V, rest_of_game as R
from tests.test_w160_2a_nba_board_draws import PARAMS, _inp, _model

T = R.load_table()


@pytest.mark.parametrize("m,t", [(0.0, 228.0), (6.5, 221.0), (-9.0, 236.0)])
def test_from_tip_the_forward_draws_reproduce_the_engine_pre_game_prices(m, t):
    g = R.draw_rest(T, m, t, 0, 0, 2880, n=60000, seed=3, sd_margin=13.0, sd_total=19.0)
    margin, total = g.home - g.away, g.home + g.away
    assert abs(np.mean(margin > 0) - V.raw_prob(PARAMS, "ml", m, t, 1)) < 0.012
    for k in (4, 10):
        # wider than Monte Carlo error on purpose: the margin's shape is not a normal's (gap up to 1.6 points). Overtime moves ties out
        # past short spreads, and the measured late segments leave less mass past 10 points
        assert abs(np.mean(margin >= k) - V.raw_prob(PARAMS, "spread", m, t, k)) < 0.018
    for line in (round(t) - 10, round(t), round(t) + 10):
        assert abs(np.mean(total >= line) - V.raw_prob(PARAMS, "total", m, t, line)) < 0.015
    assert abs(margin.mean() - m) < 0.3 and abs(total.mean() - t) < 0.6


def test_periods_present_follow_the_clock():
    have = lambda s: set(R.draw_rest(T, 2.0, 228.0, 50, 48, s, n=200).periods)
    assert have(2880) == {"1Q", "2Q", "3Q", "4Q", "1H", "2H"}
    assert have(2160) == {"2Q", "3Q", "4Q", "1H", "2H"}
    assert have(1800) == {"3Q", "4Q", "1H", "2H"}
    assert have(1440) == {"3Q", "4Q", "1H", "2H"}
    assert have(720) == {"4Q"}
    assert have(100) == set()


def test_halves_and_quarters_add_to_regulation_and_exclude_overtime():
    g = R.draw_rest(T, 1.0, 228.0, 0, 0, 2880, n=20000, seed=5)
    h1, h2 = g.periods["1H"], g.periods["2H"]
    reg_h, reg_a = h1[0] + h2[0], h1[1] + h2[1]
    assert np.array_equal(sum(g.periods[f"{q}Q"][0] for q in (1, 2, 3, 4)), reg_h)
    went_ot = reg_h == reg_a
    assert (g.home != g.away).all() and np.array_equal(g.home[~went_ot], reg_h[~went_ot]) and (g.home[went_ot] > reg_h[went_ot]).all()


def test_the_bridge_split_is_exact_and_matches_the_forward_periods():
    rng = np.random.default_rng(1)
    z = rng.multivariate_normal((3.0, 228.0), ((176.0, 0.0), (0.0, 360.0)), 40000)
    h, a = np.rint((z[:, 1] + z[:, 0]) / 2), np.rint((z[:, 1] - z[:, 0]) / 2)
    p = R.periods_from_final(T, h, a, 3.0, 228.0, seed=2)
    for side, final in ((0, h), (1, a)):
        assert np.array_equal(sum(p[f"{q}Q"][side] for q in (1, 2, 3, 4)), final)
        assert np.array_equal(p["1H"][side] + p["2H"][side], final)
        assert all((p[k][side] >= 0).all() for k in p)
    fwd = R.draw_rest(T, 3.0, 228.0, 0, 0, 2880, n=40000, seed=2, sd_margin=13.3, sd_total=19.0).periods
    for k in ("1H", "1Q"):
        b_m, f_m = p[k][0] - p[k][1], fwd[k][0] - fwd[k][1]
        b_t, f_t = p[k][0] + p[k][1], fwd[k][0] + fwd[k][1]
        assert abs(b_m.mean() - f_m.mean()) < 0.4 and abs(b_t.mean() - f_t.mean()) < 0.8
        assert b_m.std() == pytest.approx(f_m.std(), rel=0.1) and b_t.std() == pytest.approx(f_t.std(), rel=0.1)


def test_a_bigger_lead_and_less_clock_raise_the_home_price():
    def p(h, a, s):
        g = R.draw_rest(T, 0.0, 228.0, h, a, s, n=20000, seed=9)
        return float(np.mean(g.home > g.away))
    assert p(60, 50, 1440) > p(55, 50, 1440) > 0.5
    assert p(100, 92, 120) > p(100, 92, 720)


def test_clock_outside_regulation_is_refused():
    with pytest.raises(ValueError):
        R.draw_rest(T, 0.0, 228.0, 0, 0, 2881)


def test_switch_on_adds_periods_and_moves_no_full_game_or_player_draw(monkeypatch):
    monkeypatch.delenv("PM_NBA_PERIODS", raising=False)
    off = B.build_game_draws(_inp(), _model(n=4000))
    assert off.periods is None
    monkeypatch.setenv("PM_NBA_PERIODS", "1")
    on = B.build_game_draws(_inp(), _model(n=4000))
    assert np.array_equal(on.home, off.home) and np.array_equal(on.away, off.away)
    assert all(np.array_equal(on.players[k], off.players[k]) for k in off.players)
    cov = B.coverage(on)
    assert all(cov[f] == "priced" for f in ("1H_spread", "1H_total", "1Q_total")), cov
    half = PR.price_leg(on, L.parse_ticker("KXNBA1HTOTAL-26FEB19NYKBOS-113"))["p"]
    assert 0.3 < half < 0.7
    r = PR.price_joint(on, [L.parse_ticker("KXNBAGAME-26FEB19NYKBOS-BOS"), L.parse_ticker("KXNBA1HSPREAD-26FEB19NYKBOS-BOS2")])
    assert r["lift"] > 1.2                                                     # one draw: a first half and the game move together
