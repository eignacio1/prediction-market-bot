"""W182.4: the three-piece end of game. Same expected goals and winner price; wider margins; OFF is untouched (see test_w181_3 for the draws path)."""
from __future__ import annotations

import numpy as np

from prediction_market_bot.board_draws import price as PR
from prediction_market_bot.nhl_engine import board_draws_v1 as BD, goals, late_game as L

GAMES = [(3.2, 2.8), (2.4, 3.6), (4.1, 2.1)]


def test_expected_regulation_goals_and_winner_are_held():
    i, j = np.indices((L.SIDE, L.SIDE))
    for lh, la in GAMES:
        win = L.base_win(lh, la, np.inf, 0.5, 1.2)
        t = L.endgame_tables(lh, la, win, 0.5, L.ENDGAME_PARAMS)[0]
        assert abs(t.sum() - 1) < 1e-9
        assert abs((t * (i + j)).sum() - (lh + la)) < 2e-3
        assert abs(t[i > j].sum() + 0.5 * t[i == j].sum() - win) < 2e-3


def test_two_goal_margins_are_more_likely_and_the_winner_is_not_moved():
    a = goals.simulate(3.2, 2.8, n=100000, seed=1, tie_odds=1.2)
    b = L.simulate_endgame(3.2, 2.8, np.inf, 0.5, 100000, 1, 1.2)
    assert goals.p_home_wins_by_over(b, 1.5) > goals.p_home_wins_by_over(a, 1.5) + 0.03
    assert goals.p_away_wins_by_over(b, 1.5) > goals.p_away_wins_by_over(a, 1.5) + 0.03
    assert abs(goals.p_moneyline_home(a) - goals.p_moneyline_home(b)) < 0.006
    tie = b.reg_home == b.reg_away
    assert np.array_equal((b.home - b.reg_home) + (b.away - b.reg_away), tie.astype(int))


def test_same_seed_same_draws():
    a, b = (L.simulate_endgame(3.0, 3.0, 40.0, 0.5, 5000, 7) for _ in range(2))
    assert np.array_equal(a.home, b.home) and np.array_equal(a.away, b.away)


def test_player_pairs_price_on_these_draws_only_for_the_measured_kinds():
    """W186.2 measured the links on the end-game draws (RESULT_W186_2.md): the three kinds hold; saves, periods and assists stay refused."""
    from tests.test_w181_3_nhl_shape import _skater

    assert PR.refused_together([_skater("home", "A"), _skater("home", "B")], BD.ENDGAME_MODEL_ID) is None
    for other in (_skater("away", "G", "saves"), _skater("home", "B", "assists"), _skater("home", "A", "goals")):
        assert PR.refused_together([_skater("home", "A"), other], BD.ENDGAME_MODEL_ID) == PR.NHL_PLAYER_COMBO
    assert PR.refused_together([_skater("home", "A"), _skater("home", "B")], BD.MODEL_ID) == PR.NHL_PLAYER_COMBO


def test_the_switch_changes_the_draws_and_off_is_the_old_path(monkeypatch):
    from tests.test_w160_4_nhl_board_draws import AS_OF, FEAT_AS_OF, FIT, _row

    def emit():
        return BD.emit_game_draws(FIT, _row(), game_id="g", as_of=AS_OF, features_as_of=FEAT_AS_OF, n=20000, seed=5, rates=(3.2, 2.8))

    monkeypatch.delenv(BD.ENDGAME_FLAG, raising=False)
    off = emit()
    ref = goals.simulate(3.2, 2.8, FIT.k, FIT.p_home_ot, 20000, 5, FIT.tie_odds)
    assert off.model_id == BD.MODEL_ID and np.array_equal(off.home, ref.home) and np.array_equal(off.away, ref.away)
    monkeypatch.setenv(BD.ENDGAME_FLAG, "on")
    on = emit()
    assert on.model_id == BD.ENDGAME_MODEL_ID and "endgame" in on.inputs_stamp
    reg_h = sum(on.periods[p][0] for p in (1, 2, 3))
    assert np.array_equal(reg_h + on.periods["OT"][0], on.home)
