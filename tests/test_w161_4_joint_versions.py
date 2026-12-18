"""W161.4: versioned dependence corrections in the NBA / NHL / NFL player layers. Default output bit-identical; a version moves only the player layer."""
import numpy as np
import pytest

from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J
from prediction_market_bot.nhl_engine import player_layer_v1 as PL
from prediction_market_bot.nfl_engine import player_layer as NFL
from tests import test_w160_2a_nba_board_draws as T2
from tests import test_w160_4a_nhl_player_layer as T4


def _same(g0, g1):
    return all(np.array_equal(np.asarray(g0.players[k]), np.asarray(g1.players[k])) for k in g0.players) and set(g0.players) == set(g1.players) \
        and np.array_equal(g0.home, g1.home) and np.array_equal(g0.away, g1.away)


# ---------------------------------------------------------------- NBA
def test_nba_default_and_explicit_base_are_bit_identical_and_unstamped():
    inp, mod = T2._inp(), T2._model(n=3000)
    g0, g1 = B.build_game_draws(inp, mod), B.build_game_draws(inp, mod, "base")
    assert _same(g0, g1) and "joint_version" not in g0.inputs_stamp and g0.inputs_stamp == g1.inputs_stamp


def test_nba_version_moves_no_team_score_stamps_itself_and_changes_the_player_layer():
    inp, mod = T2._inp(), T2._model(n=3000)
    g0, g1 = B.build_game_draws(inp, mod), B.build_game_draws(inp, mod, "w161_4_nba_a")
    assert np.array_equal(g0.home, g1.home) and np.array_equal(g0.away, g1.away)
    assert g1.inputs_stamp["joint_version"] == "w161_4_nba_a"
    assert not _same(g0, g1)
    assert any(not np.array_equal(g0.players[k], g1.players[k]) for k in g0.players)


def test_nba_version_raises_on_unknown_id_and_cache_keeps_versions_apart():
    inp, mod = T2._inp(), T2._model(n=500)
    with pytest.raises(KeyError):
        B.build_game_draws(inp, mod, "nope")
    c0, c1 = B.BoardDrawsCache(mod), B.BoardDrawsCache(mod, "w161_4_nba_a")
    assert _same(c0.get(inp), B.build_game_draws(inp, mod)) and _same(c1.get(inp), B.build_game_draws(inp, mod, "w161_4_nba_a"))


def test_nba_version_raises_same_player_rebound_assist_dependence_toward_the_realised_direction():
    # atlas, held-out 2026-02-11..: reb x ast realised +0.197 vs base +0.046; the version must raise it
    inp, mod = T2._inp(), T2._model(n=30000)
    def corr(g):
        cs = []
        for (side, code, stat) in g.players:
            if stat == "rebounds" and side == "home":
                cs.append(np.corrcoef(g.players[(side, code, "rebounds")], g.players[(side, code, "assists")])[0, 1])
        return float(np.mean(cs))
    assert corr(B.build_game_draws(inp, mod, "w161_4_nba_a")) > corr(B.build_game_draws(inp, mod)) + 0.03


def test_nba_registry_default_is_base_and_equals_the_dataclass_default():
    assert J.DEFAULT_VERSION == "base" and J.params_for() == J.JointParams()


# ---------------------------------------------------------------- NHL
def test_nhl_base_is_bit_identical_and_s_share_zero_consumes_no_random_number():
    d = T4._draws(n=4000)
    e0, e1 = T4._lay(d), T4._lay(d, joint_version="base")
    assert all(np.array_equal(e0.players[k], e1.players[k]) for k in e0.players) and "joint_version" not in e0.inputs_stamp["player_layer"]


def test_nhl_version_keeps_team_goals_and_the_allocation_sum_and_lowers_skater_team_correlation(monkeypatch):
    monkeypatch.setitem(PL.LAYER_VERSIONS, "w161_4_probe", {"s_share": 0.8})      # no id is published (marginals worsened): the knob is tested through a probe id
    d = T4._draws(n=20000)
    e0, e1 = T4._lay(d), T4._lay(d, joint_version="w161_4_probe")
    assert np.array_equal(e1.home, d.home) and e1.inputs_stamp["player_layer"]["joint_version"] == "w161_4_probe"
    reg_h = np.asarray(d.home) - np.asarray(d.periods["OT"][0])
    assert np.array_equal(sum(np.asarray(e1.players[("home", f"h{i}", "goals")]) for i in range(4)), reg_h)    # still sums to the regulation goals
    c = lambda e: np.corrcoef(e.players[("home", "h0", "points")], reg_h)[0, 1]
    assert c(e1) < c(e0)
    with pytest.raises(KeyError):
        T4._lay(d, joint_version="nope")


# ---------------------------------------------------------------- NFL
def test_nfl_factor_nodes_are_mean_one_and_base_is_a_single_unit_node():
    z, w = NFL.factor_nodes("base")
    assert list(z) == [1.0] and list(w) == [1.0]
    z, w = NFL.factor_nodes("w161_4_nfl_a")
    assert abs(float(w.sum()) - 1) < 1e-12 and abs(float((w * z).sum()) - 1) < 1e-9
    s = NFL.PASS_FACTOR_VERSIONS["w161_4_nfl_a"]
    assert abs(float((w * z * z).sum()) - np.exp(s * s)) < 5e-3
    with pytest.raises(KeyError):
        NFL.factor_nodes("nope")


def test_nfl_player_leg_prob_default_unchanged_and_z_scales_only_the_pass_stats():
    from tests import test_nfl_player_layer as T
    layer = NFL.PlayerLayer(T.art())
    own, opp = np.array([20.0, 27.0]), np.array([17.0, 24.0])
    rec = {"rates": {s: 5.0 for s in layer.stats}}
    for stat in layer.stats:
        base = NFL.player_leg_prob(layer, rec, stat, 3, own, opp)
        assert np.array_equal(base, NFL.player_leg_prob(layer, rec, stat, 3, own, opp, z=None))
        up = NFL.player_leg_prob(layer, rec, stat, 3, own, opp, z=1.4)
        assert np.array_equal(up, base) if stat not in NFL.PASS_FACTOR_STATS else bool(np.all(up > base))


def test_nba_copula_keeps_every_marginal_exactly_and_never_touches_points_threes_or_team_scores():
    inp, mod = T2._inp(), T2._model(n=4000)
    g0, g1 = B.build_game_draws(inp, mod), B.build_game_draws(inp, mod, "w161_4_nba_a")
    assert not _same(g0, g1)
    for (side, code, stat), v in g0.players.items():
        w = g1.players[(side, code, stat)]
        if stat in ("points", "threes"):
            assert np.array_equal(v, w)                                   # untouched
        else:
            assert np.array_equal(np.sort(v), np.sort(w))                 # same multiset: the marginal is identical, every threshold price too
    # the reordered stats now follow the target dependence
    pr0 = np.mean([np.corrcoef(g0.players[(s, c, "points")], g0.players[(s, c, "rebounds")])[0, 1] for (s, c, st) in g0.players if st == "points"])
    pr1 = np.mean([np.corrcoef(g1.players[(s, c, "points")], g1.players[(s, c, "rebounds")])[0, 1] for (s, c, st) in g1.players if st == "points"])
    assert pr1 > pr0 + 0.05


def test_nba_copula_rejects_an_impossible_correlation_matrix():
    p = J.JointParams(cop=(0.9, 0.9, -0.9))
    r = J.JointRoster(("a", "b"), [30.0, 20.0], {"points": [20, 10], "rebounds": [5, 3], "assists": [4, 2], "threes": [2, 1]}, 110.0)
    rng = np.random.default_rng(0)
    T = rng.poisson(110, 500)
    with pytest.raises(ValueError):
        J.simulate_team(T, np.abs(rng.normal(0, 10, 500)), r, rng, p)
