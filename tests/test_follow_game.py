"""GG-2192: when the engine expects more from a team, its players' prices move. Before this only the game line did."""
from datetime import timedelta

import pandas as pd

from tests import test_w160_2a_nba_board_draws as T
from prediction_market_bot.nba_engine import board_draws_nba as B, follow_game as FG


def _means(pace=0.0, usual=(114.0, 114.0)):
    g = B.build_game_draws(T._inp(row=dict(T.ROW, mu_poss=T.ROW["mu_poss"] + pace), seed=7, usual_pts=usual), T._model(n=40000))
    return g, {s: g.players[("home", "JTATUM", s)].mean() for s in FG.B}


def test_a_faster_game_lifts_every_player_stat():
    (_, slow), (g, fast) = _means(0), _means(4)
    assert all(fast[s] > slow[s] * 1.004 for s in FG.B), (slow, fast)
    assert fast["points"] > slow["points"] * 1.01
    assert "follow_game_v1" in g.inputs_stamp["players_follow_game"]


def test_without_the_fix_the_star_does_not_move():
    (_, slow), (g, fast) = _means(0, None), _means(4, None)
    assert abs(fast["points"] / slow["points"] - 1) < 0.01 and "players_follow_game" not in g.inputs_stamp


def test_team_scores_are_untouched_and_a_bad_input_is_capped():
    (a, _), (b, _) = _means(4), _means(4, None)
    assert (a.home == b.home).all() and (a.away == b.away).all()
    assert FG.ratio(200, 100) == FG.CAP[1] and FG.ratio(100, None) == 1.0 and FG.ratio(100, float("nan")) == 1.0


def test_usual_points_reads_only_finished_games_of_this_season():
    cut = pd.Timestamp("2026-12-25T18:00Z")
    tip = [cut - timedelta(days=30 - i) for i in range(12)] + [cut - timedelta(minutes=30), cut - timedelta(days=300)]
    tg = pd.DataFrame(dict(team_id=1, season=[2027] * 13 + [2026], tip_latest=tip, pts=[110.0] * 12 + [200.0, 200.0]))
    assert FG.usual_points(tg, 1, 2027, cut) == 110.0
    assert FG.usual_points(tg.iloc[:9], 1, 2027, cut) is None
