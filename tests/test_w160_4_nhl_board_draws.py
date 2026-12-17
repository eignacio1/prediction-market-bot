"""W160.4: nhl_engine.board_draws_v1 emits the frozen W160 GameDraws. Known answers, point-in-time, settlement, EXP-036 same-rates shown."""
import dataclasses
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nhl_engine import board_draws_v1 as B
from prediction_market_bot.nhl_engine import goals
from prediction_market_bot.nhl_engine.model import Fitted

UTC = timezone.utc
AS_OF = datetime(2026, 12, 10, 23, 0, tzinfo=UTC)
FEAT_AS_OF = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)


def _row(gs_h=0.0, gs_a=0.0, rest_h=2.0, rest_a=2.0):
    r = dict(game_id=1, sec5_h=3000.0, f5_h=2.4, f5_a=2.2, a5_h=2.2, a5_a=2.4, lg_f5_h=2.3, ppt_h=300.0, ppt_a=300.0, sht_h=300.0, sht_a=300.0,
             pp_h=7.0, pp_a=6.5, pk_h=6.5, pk_a=7.0, lg_pp_h=6.8, rest_h=rest_h, rest_a=rest_a, gs_h=gs_h, gs_a=gs_a)
    return pd.DataFrame([r])


# coef = [intercept, lx, home, b2b_own, b2b_opp, gs_own, gs_opp]; gs_opp negative: a better opposing goalie lowers own goals
FIT = Fitted(coef=np.array([0.0, 1.0, 0.05, -0.05, 0.03, 0.0, -2.0]), k=40.0, p_home_ot=0.53, tie_odds=1.1)
SNAP = [{"game_id": "TOR-COL-2026-12-10", "home_goalie": "Joseph Woll", "away_goalie": "Scott Wedgewood", "home_confirmed": True,
         "away_confirmed": False, "snapshot_at_utc": "2026-12-10T15:57:00Z"}]


def _emit(**kw):
    base = dict(game_id="TOR-COL-2026-12-10", as_of=AS_OF, features_as_of=FEAT_AS_OF, n=40000, seed=7)
    base.update(kw)
    return B.emit_game_draws(FIT, _row(), **base)


def test_contract_fields():
    names = {f.name for f in dataclasses.fields(B.GameDraws)}
    assert {"home", "away", "periods", "players", "n", "seed", "model_id", "sport", "game_id", "as_of", "inputs_stamp"} <= names


def test_shapes_and_identity():
    d = _emit()
    assert d.n == 40000 and len(d.home) == len(d.away) == 40000 and d.sport == "nhl" and d.model_id == B.MODEL_ID
    assert d.as_of == AS_OF and len(d.players) == 0
    assert set(d.periods) == set(B.PERIOD_KEYS)


def test_same_seed_same_draws_and_matches_goals_simulate():
    a, b = _emit(), _emit()
    assert np.array_equal(a.home, b.home) and np.array_equal(a.away, b.away)
    lh, la = FIT.rates(_row())
    s = goals.simulate(float(lh[0]), float(la[0]), FIT.k, FIT.p_home_ot, 40000, 7, FIT.tie_odds)
    assert np.array_equal(a.home, s.home) and np.array_equal(a.away, s.away)     # the periods / goalie layer never moves the game draws


def test_periods_sum_to_final_exactly():
    d = _emit()
    assert np.array_equal(sum(d.periods[p][0] for p in B.PERIOD_KEYS), d.home)
    assert np.array_equal(sum(d.periods[p][1] for p in B.PERIOD_KEYS), d.away)


def test_tiebreak_is_one_credited_goal_to_one_side_on_ties_only():
    d = _emit()
    oh, oa = d.periods["OT"]
    reg_h, reg_a = d.home - oh, d.away - oa
    tie = reg_h == reg_a
    assert np.array_equal(oh + oa, tie.astype(int))                                 # one credited goal iff a regulation tie
    assert not np.any(d.home == d.away)                                             # every game ends decided
    assert np.all((d.home + d.away)[tie] == 2 * reg_h[tie] + 1)                     # total is 2h+1 on a tie


def test_period_shares_known_answer():
    sh = (0.2, 0.3, 0.5)
    d = _emit(period_shares=sh, period_shares_source="test", n=200000)
    reg = np.array([np.mean(d.periods[p][0] + d.periods[p][1]) for p in (1, 2, 3)])
    assert reg / reg.sum() == pytest.approx(sh, abs=0.004)
    assert d.inputs_stamp["period_shares"]["source"] == "test"


def test_default_period_shares_are_flagged_unmeasured():
    assert _emit().inputs_stamp["period_shares"]["source"] == "uniform_unmeasured"


def test_fit_period_shares_and_bad_shares():
    assert B.fit_period_shares([[10, 20, 30], [10, 20, 30]]) == pytest.approx((1 / 6, 1 / 3, 1 / 2))
    with pytest.raises(ValueError):
        B.fit_period_shares([[0, 0, 0]])
    with pytest.raises(ValueError):
        B.split_periods(np.ones(3, int), np.ones(3, int), np.zeros(3, int), np.zeros(3, int), (0.5, 0.5, 0.5), 0)


def test_ladders_are_coherent():
    p = B.price_draws(_emit())
    ts = sorted(p["total_over"])
    assert all(p["total_over"][a] >= p["total_over"][b] for a, b in zip(ts, ts[1:]))
    assert p["home_wins_by_over"][1.5] >= p["home_wins_by_over"][2.5]
    assert p["moneyline_home"] >= p["home_wins_by_over"][1.5]


def test_poisson_known_answer_independent():
    """k=inf, no tie tilt, lam 1.0 / 1.0: symmetric, so moneyline home = 0.5; P(reg tie) = sum_k pois(k;1)^2 (exact, goals.poisson_tie_prob)."""
    fit = Fitted(coef=np.array([0.0, 0, 0, 0, 0, 0, 0]), k=np.inf, p_home_ot=0.5, tie_odds=1.0)
    d = B.emit_game_draws(fit, _row(), game_id="g", as_of=AS_OF, features_as_of=FEAT_AS_OF, n=400000, seed=3, rates=(1.0, 1.0))
    assert B.price_draws(d)["moneyline_home"] == pytest.approx(0.5, abs=0.004)
    oh, oa = d.periods["OT"]
    assert float(np.mean(oh + oa)) == pytest.approx(float(goals.poisson_tie_prob(np.array([1.0]), np.array([1.0]))[0]), abs=0.004)


def test_features_after_as_of_raise():
    with pytest.raises(ValueError, match="not point-in-time"):
        _emit(features_as_of=datetime(2026, 12, 11, tzinfo=UTC))


def test_playoff_raises():
    with pytest.raises(ValueError, match="playoff"):
        _emit(game_type="playoff")


def test_one_row_only():
    with pytest.raises(ValueError):
        B.emit_game_draws(FIT, pd.concat([_row(), _row()]), game_id="g", as_of=AS_OF, features_as_of=FEAT_AS_OF)


# ---------------------------------------------------------------- goalie from the snapshot
def test_snapshot_row_after_as_of_is_excluded_not_read():
    late = SNAP + [dict(SNAP[0], home_goalie="Someone Else", snapshot_at_utc="2026-12-10T23:30:00Z")]
    s = B.starter_from_snapshot(late, "TOR-COL-2026-12-10", AS_OF)
    assert s["home"]["name"] == "Joseph Woll" and s["excluded_after_as_of"] == 1 and s["snapshot_at_utc"] == "2026-12-10T15:57:00Z"
    only_late = [dict(SNAP[0], snapshot_at_utc="2026-12-10T23:30:00Z")]
    assert B.starter_from_snapshot(only_late, "TOR-COL-2026-12-10", AS_OF)["present"] is False


def test_absent_snapshot_is_flagged_and_keeps_proxy():
    g = _emit().inputs_stamp["goalie"]
    assert g["source"] == "none" and g["rate_source"]["h"].startswith("absent:")


def test_named_goalie_without_gsax_keeps_proxy_and_says_so():
    d = _emit(snapshot_rows=SNAP)
    g = d.inputs_stamp["goalie"]
    assert g["home"]["name"] == "Joseph Woll" and g["rate_source"]["h"] == "named_but_no_gsax:previous_starter_proxy_kept"
    assert np.array_equal(d.home, _emit().home)             # nothing moved


def test_named_goalie_with_gsax_moves_the_rate_the_right_way():
    base = _emit(n=100000)
    d = _emit(snapshot_rows=SNAP, gsax_by_goalie={"scott wedgewood": 0.05}, n=100000)
    assert d.inputs_stamp["goalie"]["rate_source"]["a"] == "snapshot_expected_unconfirmed"
    assert d.inputs_stamp["goalie"]["rate_source"]["h"].startswith("named_but_no_gsax")
    assert d.home.mean() < base.home.mean() - 0.05          # a better away goalie lowers home goals
    d2 = _emit(snapshot_rows=SNAP, gsax_by_goalie={"SCOTT  WEDGEWOOD": 0.05}, n=1000)   # case / spacing fold like nhl_depth.norm_name
    assert d2.inputs_stamp["goalie"]["rate_source"]["a"].startswith("snapshot_")


def test_rates_override_is_stamped():
    d = _emit(rates=(3.0, 2.0))
    assert d.inputs_stamp["rates"]["source"] == "override" and d.inputs_stamp["rates"]["lam_h"] == 3.0


# ---------------------------------------------------------------- EXP-036 shown beside it (no verdict)
def test_exp036_ladder_at_same_rates_is_close_in_shape():
    """Same (lam_h, lam_a) into the frozen EXP-036 bivariate-Poisson ladder and into the engine's shared-gamma draws; only a loose band is asserted.
    The table the PREREG cites is printed by 12_EXPLORATORY/nhl_board_draws/fixture_compare.py. Not a verdict on either."""
    from prediction_market_bot.c3_forecasting.nhl_pregame import Ladder, joint_pmf
    art = Path(__file__).resolve().parents[1] / "models" / "nhl_pregame_v1.json"
    c = json.loads(art.read_text())["bivariate_c"]
    lh, la = 3.1, 2.7
    lad = Ladder(joint_pmf(lh, la, c), 0.52)
    fit = Fitted(coef=np.zeros(7), k=40.0, p_home_ot=0.52, tie_odds=1.0)
    d = B.emit_game_draws(fit, _row(), game_id="g", as_of=AS_OF, features_as_of=FEAT_AS_OF, n=400000, seed=1, rates=(lh, la))
    p = B.price_draws(d)
    assert abs(p["moneyline_home"] - lad.p_home_win()) < 0.05
    assert abs(p["total_over"][5.5] - lad.p_total_over(5.5)) < 0.05
    assert abs(p["home_wins_by_over"][1.5] - lad.p_win_by_over("home", 1.5)) < 0.05
