import math
import random

from prediction_market_bot.decision_trees.evidence_gate import Leaf, gate, passing

STRONG = Leaf("a", 400, 0.08, 0.5)     # t = 3.2
QUIET = [Leaf(f"q{i}", 400, -0.01, 0.5) for i in range(11)]


def ask(leaf, family, game="g1", open_games=(), **kw):
    return gate(leaf, family, game, open_games, **kw)


def test_a_clear_leaf_is_allowed():
    ok, why = ask("a", [STRONG, *QUIET])
    assert ok and why.startswith("allow")


def test_the_same_leaf_fails_inside_a_big_enough_search():
    many = [Leaf(f"q{i}", 400, -0.01, 0.5) for i in range(400)]
    ok, why = ask("a", [STRONG, *many])
    assert not ok and "false-discovery" in why


def test_arms_tried_counts_against_the_leaf():
    thin = Leaf("a", 400, 0.04, 0.5)   # p = 0.055 alone
    assert ask("a", [thin])[0]
    assert not ask("a", [Leaf("a", 400, 0.04, 0.5, arms_tried=3)])[0]


def test_one_bet_a_game():
    assert not ask("a", [STRONG], open_games={"g1"})[0]
    assert ask("a", [STRONG], open_games={"g2"})[0]


def test_minimum_games_and_sign():
    assert "20 needed" in ask("a", [Leaf("a", 19, 0.4, 0.5)])[1]
    assert ask("a", [Leaf("a", 20, 0.4, 0.5)])[0]
    assert "not above zero" in ask("a", [Leaf("a", 400, 0.0, 0.5)])[1]


def test_all_winners_cannot_arm_on_zero_spread():
    """Every favourite at 93c won: the sample spread is about 0, so only the price floor keeps the leaf honest."""
    assert not ask("a", [Leaf("a", 51, 0.065, 0.0)])[0]
    floored = Leaf("a", 51, 0.04, 0.001, price=0.935)  # se = 0.247 / 7.1 = 0.035, t = 1.15
    assert not ask("a", [floored])[0]
    assert ask("a", [Leaf("a", 51, 0.04, 0.001)])[0]


def test_bad_input_is_no_bet():
    for bad in (Leaf("b", 400, math.nan, 0.5), Leaf("b", 400, 0.1, math.inf), Leaf("b", 400, 0.1, -1.0),
                Leaf("b", 400, 0.1, 0.5, arms_tried=0), Leaf("b", 400, 0.1, 0.5, price=1.0)):
        ok, why = ask("a", [STRONG, bad])
        assert not ok and "bad input" in why
    assert not ask("a", [STRONG, STRONG])[0]
    assert not ask("zz", [STRONG])[0]
    assert not ask("a", [STRONG], game="")[0]
    assert not ask("a", [STRONG], q=1.0)[0]


def test_fair_market_arms_almost_nothing():
    """176 leaves of fair coin-flip contracts, 200 maps. Without control about half would have a positive mean."""
    rng, armed = random.Random(7), 0
    for _ in range(200):
        family = [Leaf(str(i), 60, rng.gauss(0, 0.5 / math.sqrt(60)), 0.5) for i in range(176)]
        armed += len(passing(family))
    assert armed / 200 < 0.5
    assert sum(f.mean > 0 for f in family) > 60
