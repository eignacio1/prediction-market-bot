"""W161.1: settlement is exact in every sport's draws, and every ladder is monotone, because anchoring (161.2) matches the ML pair.

Settlement per sport (what the market pays, what the draws must carry):
  NBA  no ties: overtime until one side leads        -> home ML + away ML = 1 on every draw   (board_draws_nba._break_ties)
  NHL  no ties: regulation tie + one credited goal   -> home ML + away ML = 1                 (goals.simulate)
  NFL  ties are allowed (a tie pays neither side)    -> home ML + away ML + tie = 1           (price.py ``tie`` leg)
  MLB  no ties: extra innings, coin-flip run after 15 -> home ML + away ML = 1                (tests/test_w160_3_mlb_board_draws.py, #800)
The legacy ``from_nba`` path (engine_v2.simulate's own tie rule, used by scripts/nba_combo_shadow.py) is NOT changed: its leak is pinned
below as the known state, logged under GG-2083, and EXP-047's frozen draws read it."""
import numpy as np
import pytest

from prediction_market_bot.board_draws import price as PR
from prediction_market_bot.board_draws.legs import Leg
from prediction_market_bot.nba_engine import board_draws_nba as B
from prediction_market_bot.nba_engine import engine_v2 as V

ML_H = Leg("ML_H", kind="ml", side="home")
ML_A = Leg("ML_A", kind="ml", side="away")
TIE = Leg("TIE", kind="tie")


def _p(g, leg):
    return PR.price_leg(g, leg)["p"]


def _pair_sum(g):
    return _p(g, ML_H) + _p(g, ML_A)


# ------------------------------------------------------------------ NBA
def test_nba_board_draws_home_ml_plus_away_ml_is_one_to_1e12():
    from tests.test_w160_2a_nba_board_draws import _inp, _model
    g = B.build_game_draws(_inp(), _model(n=40000))
    assert abs(_pair_sum(g) - 1.0) < 1e-12
    assert not (np.asarray(g.home) == np.asarray(g.away)).any()
    assert _p(g, TIE) == 0.0


def test_nba_overtime_adds_points_to_both_teams_and_leaves_untied_draws_alone():
    rng = np.random.default_rng(3)
    h = 100.0 + rng.integers(0, 30, 20000)
    a = h + rng.integers(-2, 3, 20000)                       # many ties
    h2, a2 = B._break_ties(h, a, np.random.default_rng(9))
    tied = h == a
    assert tied.sum() > 3000 and not (h2 == a2).any()
    assert np.array_equal(h2[~tied], h[~tied]) and np.array_equal(a2[~tied], a[~tied])           # not tied: untouched
    assert ((h2 - h)[tied] >= 0).all() and ((a2 - a)[tied] >= 0).all()
    added = ((h2 - h) + (a2 - a))[tied]
    assert 20 < added.mean() < 28                           # two teams x ~12 points in one five-minute overtime, plus the rare second one
    assert (added > 0).all()                                # the old coin flip added exactly one point; overtime always plays


def test_nba_overtime_is_symmetric_home_wins_half_of_ties():
    n = 200000
    h = np.full(n, 110.0)
    h2, a2 = B._break_ties(h, h.copy(), np.random.default_rng(11))
    share = float((h2 > a2).mean())
    assert abs(share - 0.5) < 4 * np.sqrt(0.25 / n)


def test_nba_overtime_is_deterministic_and_never_loops_forever():
    h = np.full(500, 100.0)
    a1 = B._break_ties(h, h.copy(), np.random.default_rng(5))
    a2 = B._break_ties(h, h.copy(), np.random.default_rng(5))
    assert np.array_equal(a1[0], a2[0]) and np.array_equal(a1[1], a2[1])
    z = np.zeros(300)                                        # zero scoring rate: overtimes cannot separate them -> the coin fallback ends it
    zh, za = B._break_ties(z, z.copy(), np.random.default_rng(1))
    assert not (zh == za).any() and abs((zh - za).max()) == 1


def test_legacy_from_nba_path_still_leaks_ties_pinned_not_fixed_gg2083():
    """``engine_v2.simulate`` + ``from_nba`` is the path scripts/nba_combo_shadow.py and EXP-047 read; v2 is pinned (frozen test), so the
    leak stays and is pinned here so a change to it is a deliberate act of the window."""
    p = V.V2Params(hca=0.0, tbias=0.0, sd_margin=13.0, sd_total=19.0, shift_margin={}, shift_total={})
    h, a = V.simulate(p, 0.0, 228.0, 200000, seed=5)
    from prediction_market_bot.board_draws.contract import GameDraws
    g = GameDraws(h, a, {}, sport="nba")
    assert 0.980 < _pair_sum(g) < 0.990 and _p(g, TIE) > 0.01


# ------------------------------------------------------------------ NHL
def test_nhl_home_ml_plus_away_ml_is_one_to_1e12():
    from tests.test_w160_4_nhl_board_draws import _emit
    g = _emit()
    assert abs(_pair_sum(g) - 1.0) < 1e-12
    assert not (np.asarray(g.home) == np.asarray(g.away)).any() and _p(g, TIE) == 0.0


# ------------------------------------------------------------------ NFL
def test_nfl_ties_are_allowed_and_the_three_outcomes_sum_to_one():
    from tests.test_nfl_v3_players import ASOF, N, SEED, cond, roster
    from prediction_market_bot.nfl_engine import draws_adapter as DA
    g = DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, "MIN", "ATL", roster(), "26DEC20ATLMIN", ASOF, n=N, seed=SEED,
                          stamps={"weather": "forecast@2026-12-19T12:00Z"})
    assert abs(_pair_sum(g) + _p(g, TIE) - 1.0) < 1e-12
    assert 0.0 <= _p(g, TIE) < 0.03                          # NFL regular-season ties exist and are rare; the draws may carry them
    # a tie pays neither side, so ML_H alone is strictly the share of home wins
    assert _p(g, ML_H) == float(np.mean(np.asarray(g.home) > np.asarray(g.away)))


def test_a_synthetic_tied_draw_pays_neither_moneyline():
    from prediction_market_bot.board_draws.contract import GameDraws
    g = GameDraws(np.array([20, 24, 17, 17]), np.array([17, 24, 20, 17]), {}, sport="nfl")
    assert (_p(g, ML_H), _p(g, ML_A), _p(g, TIE)) == (0.25, 0.25, 0.5)


# ------------------------------------------------------------------ ladders (STRETCH): P(outcome >= k) is non-increasing in k
def ladders_monotone(g, *, totals, spreads, team_totals, players=()):
    """Assert every ladder the draws carry is non-increasing in its strike. Returns the number of ladders checked."""
    n = 0
    series = [[Leg(f"T{k}", kind="total", line=k) for k in totals]]
    for side in ("home", "away"):
        series.append([Leg(f"S{side}{k}", kind="spread", side=side, line=k) for k in spreads])
        series.append([Leg(f"TT{side}{k}", kind="team_total", side=side, line=k) for k in team_totals])
    for side, pid, stat, lines in players:
        series.append([Leg(f"P{k}", kind="player", side=side, player=pid, stat=stat, line=k) for k in lines])
    for ladder in series:
        ps = [_p(g, leg) for leg in ladder]
        assert all(p is not None for p in ps), ladder[0].ticker
        assert all(a >= b - 1e-15 for a, b in zip(ps, ps[1:])), (ladder[0].ticker, ps)
        n += 1
    return n


def test_nba_ladders_are_monotone_including_player_lines():
    from tests.test_w160_2a_nba_board_draws import _inp, _model
    g = B.build_game_draws(_inp(), _model(n=20000))
    name = next(k[1] for k in g.players if k[0] == "home" and k[2] == "points")
    assert ladders_monotone(g, totals=range(180, 260, 2), spreads=range(1, 25), team_totals=range(80, 150, 2),
                            players=[("home", name, "points", range(1, 45)), ("home", name, "rebounds", range(1, 15))]) == 7


def test_nhl_ladders_are_monotone():
    from tests.test_w160_4_nhl_board_draws import _emit
    assert ladders_monotone(_emit(), totals=range(1, 12), spreads=range(1, 6), team_totals=range(1, 8)) == 5


def test_nfl_ladders_are_monotone():
    from tests.test_nfl_v3_players import ASOF, N, SEED, cond, roster
    from prediction_market_bot.nfl_engine import draws_adapter as DA
    g = DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, "MIN", "ATL", roster(), "26DEC20ATLMIN", ASOF, n=N, seed=SEED)
    pl = next((k for k in g.players if k[2] == "PASSYDS"), None)
    players = [(pl[0], pl[1], "PASSYDS", range(100, 400, 10))] if pl else []
    assert ladders_monotone(g, totals=range(20, 80), spreads=range(1, 30), team_totals=range(3, 45), players=players) >= 5


def test_the_monotone_check_catches_a_broken_ladder():
    class Bad:
        n, home, away, players, periods, game_id = 4, np.array([1, 2, 3, 4]), np.array([0, 0, 0, 0]), {}, None, ""
    with pytest.raises(AssertionError):
        # a non-monotone ladder cannot come from one draw set, so feed the checker a pricer that returns one
        orig = _p
        vals = iter([0.4, 0.6])
        globals()["_p"] = lambda g, leg: next(vals)
        try:
            ladders_monotone(Bad(), totals=[1, 2], spreads=[], team_totals=[])
        finally:
            globals()["_p"] = orig
