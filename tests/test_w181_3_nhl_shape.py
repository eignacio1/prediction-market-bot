"""W181.3: the NHL shape switch. OFF is byte-identical; ON moves the links without moving any team-goal or period-goal price; joints lift only on shape draws."""
from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pytest

from prediction_market_bot.board_draws import legs as L, price as PR
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.nhl_engine import board_draws_v1 as BD, goals

SHARES = (0.295, 0.348, 0.357)


def _sample(link=0.0):
    return goals.simulate(3.2, 2.8, n=20000, seed=3, tie_odds=1.2, link=link)


def test_link_zero_is_the_unmodified_draws():
    a, b = goals.simulate(3.2, 2.8, n=5000, seed=3), goals.simulate(3.2, 2.8, n=5000, seed=3, link=0.0)
    for f in ("home", "away", "reg_home", "reg_away"):
        assert np.array_equal(getattr(a, f), getattr(b, f))


def test_negative_link_moves_the_correlation_and_holds_every_team_price():
    a, b = _sample(), _sample(-0.03)
    assert goals.score_corr(b) < goals.score_corr(a) - 0.04
    assert np.array_equal(a.reg_home, b.reg_home)
    assert np.array_equal(np.sort(a.reg_away), np.sort(b.reg_away))
    assert np.array_equal(a.reg_home == a.reg_away, b.reg_home == b.reg_away)
    assert np.array_equal(a.home, b.home) and np.array_equal(np.sort(a.away), np.sort(b.away))
    assert abs(goals.p_moneyline_home(a) - goals.p_moneyline_home(b)) < 0.0005


def test_linked_periods_keep_each_total_and_each_period_price():
    reg = _sample().reg_home
    v = goals.split_periods_linked(reg, SHARES, (-0.03, 0.01, 0.03), seed=5)
    assert np.array_equal(v.sum(axis=1), reg) and v.min() >= 0
    flat = goals.split_periods_linked(reg, SHARES, (0.0, 0.0, 0.0), seed=5)
    for i in range(3):
        for k in range(4):
            assert abs(np.mean(v[:, i] == k) - np.mean(flat[:, i] == k)) < 0.006
    assert np.corrcoef(v[:, 0], v[:, 1])[0, 1] < np.corrcoef(flat[:, 0], flat[:, 1])[0, 1] - 0.015


def test_the_fitted_constants_are_set():
    assert BD.SHAPE_LINK < 0 and any(BD.SHAPE_PERIOD_TILT)


def _leg(ticker, kind, **kw):
    return L.Leg(ticker=ticker, sport="nhl", game_key="nhl:26OCT20EDMTOR", kind=kind, **kw)


def _skater(side, who, stat="points"):
    return _leg(f"P-{who}-{stat}", "player", side=side, stat=stat, player=who, line=1.0)


def test_shape_id_is_the_one_price_knows():
    assert BD.SHAPE_MODEL_ID in PR.NHL_SHAPE_MODEL_IDS and BD.MODEL_ID not in PR.NHL_SHAPE_MODEL_IDS


@pytest.mark.parametrize("kind,other", [("teammates", _skater("home", "B")), ("opponents", _skater("away", "B")),
                                        ("skater_team", _leg("ML", "ml", side="home"))])
def test_a_pair_prices_only_on_shape_draws_and_only_if_its_kind_passed(monkeypatch, kind, other):
    legs = [_skater("home", "A"), other]
    monkeypatch.setattr(PR, "NHL_PASSED_PAIRS", frozenset({kind}))
    assert PR.refused_together(legs, BD.SHAPE_MODEL_ID) is None
    assert PR.refused_together(legs, BD.MODEL_ID) == PR.NHL_PLAYER_COMBO
    assert PR.refused_together(legs) == PR.NHL_PLAYER_COMBO
    monkeypatch.setattr(PR, "NHL_PASSED_PAIRS", frozenset())
    assert PR.refused_together(legs, BD.SHAPE_MODEL_ID) == PR.NHL_PLAYER_COMBO


@pytest.mark.parametrize("other", [_skater("away", "G", "saves"), _skater("home", "A", "goals"), _leg("PT", "total", line=2.0, period=1)])
def test_saves_same_player_and_period_legs_stay_refused(monkeypatch, other):
    monkeypatch.setattr(PR, "NHL_PASSED_PAIRS", frozenset({"teammates", "opponents", "skater_team"}))
    assert PR.refused_together([_skater("home", "A"), other], BD.SHAPE_MODEL_ID) == PR.NHL_PLAYER_COMBO


@pytest.mark.parametrize("a,b", [(_skater("home", "A", "assists"), _skater("home", "B")),
                                 (_skater("home", "A", "goals"), _skater("away", "B", "goals")),
                                 (_skater("home", "A", "goals"), _leg("ML", "ml", side="home"))])
def test_pairs_nothing_measured_stay_refused(a, b):
    assert PR.refused_together([a, b], BD.SHAPE_MODEL_ID) == PR.NHL_PLAYER_COMBO


@pytest.mark.parametrize("source,lifted", [(PR.NHL_LINK_LAYER, True), ("nhl_engine_player_layer_v1", False), (None, False)])
def test_the_lift_needs_the_measured_player_layer(source, lifted):
    rng = np.random.default_rng(1)
    players = {("home", "A", "points"): rng.poisson(0.9, 500), ("home", "B", "points"): rng.poisson(0.9, 500)}
    g = GameDraws(game_id="nhl:26OCT20EDMTOR", sport="nhl", home=rng.poisson(3.0, 500), away=rng.poisson(2.8, 500), n=500, players=players,
                  periods={}, inputs_stamp={"player_layer": {"source": source}} if source else {}, model_id=BD.SHAPE_MODEL_ID)
    r = PR.price_joint(g, [_skater("home", "A"), _skater("home", "B")])
    assert (r["p_all"] is not None) is lifted


def test_link_layer_is_the_wired_one():
    from prediction_market_bot.nhl_engine import player_usage_nhl
    assert PR.NHL_LINK_LAYER == player_usage_nhl.MODEL_ID


def test_switch_off_is_byte_identical_and_on_stamps_the_new_model(monkeypatch):
    spec = importlib.util.spec_from_file_location("w160_4", Path(__file__).with_name("test_w160_4_nhl_board_draws.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _emit = mod._emit
    monkeypatch.delenv(BD.SHAPE_FLAG, raising=False)
    off = _emit()
    monkeypatch.setenv(BD.SHAPE_FLAG, "1")                       # only "on" turns it on
    near = _emit()
    monkeypatch.setenv(BD.SHAPE_FLAG, "on")
    on = _emit()
    assert off.model_id == near.model_id == BD.MODEL_ID and on.model_id == BD.SHAPE_MODEL_ID
    assert "shape" not in off.inputs_stamp and on.inputs_stamp["shape"]["link"] == BD.SHAPE_LINK
    for k in off.periods:
        assert np.array_equal(off.periods[k][0], near.periods[k][0]) and np.array_equal(off.periods[k][1], near.periods[k][1])
    assert np.array_equal(off.home, near.home) and np.array_equal(off.away, near.away)
    assert np.array_equal(off.home, on.home) and np.array_equal(np.sort(off.away), np.sort(on.away))
    assert np.array_equal(sum(on.periods[k][0] for k in on.periods), on.home)
    assert np.array_equal(sum(on.periods[k][1] for k in on.periods), on.away)
