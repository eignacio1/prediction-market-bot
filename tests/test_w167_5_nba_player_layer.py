"""W167.5: the NBA player layer's level corrections (nba_engine.joint, version ``w167_5_nba_a``). Off by default and bit-identical; on, they restore the means."""
from dataclasses import replace

import numpy as np

from prediction_market_bot.nba_engine import joint as J


def _roster(p_play=None):
    mpg = [34, 32, 30, 28, 26, 24, 20, 18, 14, 12]
    mu = {"points": [24, 20, 16, 14, 12, 11, 8, 7, 5, 4], "rebounds": [6] * 10, "assists": [4] * 10, "threes": [3, 2.5, 2, 2, 1.5, 1.5, 1, 1, .5, .5]}
    return J.JointRoster([f"P{i}" for i in range(10)], mpg, mu, 112.0, p_play=p_play)


def _sim(params, roster, seed=7, n=20000):
    rng = np.random.default_rng(seed)
    pts = rng.poisson(112, n)
    margin = np.abs(rng.normal(0, 12, n)).astype(int)
    return J.simulate_team(pts, margin, roster, rng, params, opp_pts=pts, opp_mean_pts=112.0), rng.random(3)


def _points(d):
    return d.stat["points"].mean(axis=0)


def _threes(d):
    return d.stat["threes"].mean(axis=0)


def _rebounds(d):
    return d.stat["rebounds"].mean(axis=0)


def test_default_ignores_play_probability_and_consumes_no_extra_random_numbers():
    a, tail_a = _sim(J.params_for("base"), _roster())
    b, tail_b = _sim(J.params_for("base"), _roster([0.1] * 10))
    assert np.array_equal(tail_a, tail_b)
    assert np.array_equal(a.minutes, b.minutes)
    for stat in J.STATS:
        assert np.array_equal(a.stat[stat], b.stat[stat])


def test_play_probability_stops_absent_teammates_taking_points():
    pp = [1.0] * 6 + [0.15] * 4                      # the listed per-game means of this roster sum to more than the team scores
    over = replace(_roster(pp), mu={**_roster().mu, "points": [x * 1.15 for x in _roster().mu["points"]]})
    on = J.params_for("w167_5_nba_a")
    off = replace(on, avail=False)
    with_avail, _ = _sim(on, over)
    without, _ = _sim(off, over)
    assert _points(with_avail)[0] > _points(without)[0] * 1.03


def test_three_floor_keeps_the_three_rate_and_blow_center_keeps_minutes():
    base, _ = _sim(J.params_for("base"), _roster())
    corr, _ = _sim(J.params_for("w167_5_nba_a"), _roster([1.0] * 10))
    want = _roster().mu["threes"][0]
    assert abs(_threes(corr)[0] - want) < abs(_threes(base)[0] - want)
    assert _rebounds(corr)[0] > _rebounds(base)[0]


def test_play_probability_bins_clip():
    assert J.play_probability(0) == J.PLAY_RATE_BY_MISSED[0]
    assert J.play_probability(-1) == J.PLAY_RATE_BY_MISSED[0]
    assert J.play_probability(9) == J.PLAY_RATE_BY_MISSED[-1]
    assert list(J.PLAY_RATE_BY_MISSED) == sorted(J.PLAY_RATE_BY_MISSED, reverse=True)
