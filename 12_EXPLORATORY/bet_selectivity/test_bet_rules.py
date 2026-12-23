"""Hand-built cases for bet_rules. Run: PYTHONPATH=src python3 -m pytest 12_EXPLORATORY/bet_selectivity -q"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import bet_rules as br  # noqa: E402

from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

GROUPS = [("NBA", "SPREAD"), ("NBA", "SPREAD")]


def arrays(mean, se, n=100, games=30):
    mean, se = np.asarray(mean, float), np.asarray(se, float)
    return mean, se, np.full(mean.shape, float(n)), np.full(mean.shape, float(games))


def test_clustered_stats_matches_variance_clustered_mean():
    x = np.array([0.1, 0.3, -0.2, np.nan, 0.5, 0.0])
    leaf = np.array([0, 0, 0, 0, 1, 1])
    game = np.array([0, 0, 1, 1, 0, 1])
    mean, se, n, g = br.clustered_stats(x, leaf, game, 2, 2)
    for i, (vals, cl) in enumerate([([0.1, 0.3, -0.2], [0, 0, 1]), ([0.5, 0.0], [0, 1])]):
        want = clustered_mean(vals, cl)
        assert np.isclose(mean[i], want["mean"]) and np.isclose(se[i], want["se"])
        assert n[i] == len(vals) and g[i] == 2


def test_today_takes_best_positive_mean_and_bound_rule_does_not():
    mean, se, n, g = arrays([[0.01, -0.03, np.nan, -0.02], [-0.01, -0.02, np.nan, -0.03]], np.full((2, 4), 0.05))
    assert br.apply_rule("TODAY", mean, se, n, g, GROUPS)[0].tolist() == [0, -1]
    assert br.apply_rule("C90", mean, se, n, g, GROUPS)[0].tolist() == [-1, -1]


def test_bound_rule_arms_a_mean_far_above_its_error():
    mean, se, n, g = arrays([[0.05, -0.08, np.nan, np.nan]], [[0.01] * 4])
    for rule in ("P80", "P95", "C90", "BH10"):
        assert br.apply_rule(rule, mean, se, n, g, GROUPS[:1])[0].tolist() == [0], rule


def test_minimum_games_and_rows():
    mean, se, n, g = arrays([[0.05, np.nan, np.nan, np.nan]], [[0.01] * 4], games=40)
    assert br.apply_rule("G50", mean, se, n, g, GROUPS[:1])[0].tolist() == [-1]
    assert br.apply_rule("TODAY", mean, se, np.full(n.shape, 59.0), g, GROUPS[:1])[0].tolist() == [-1]


def test_games_needed_scales_with_error_squared():
    assert np.isclose(br.games_needed(0.02, 25, 1.2816), 4 * br.games_needed(0.01, 25, 1.2816))
    assert np.isclose(br.games_needed(0.01, 100, 1.2816), 100 * ((1.2816 + 0.8416) / 2) ** 2, rtol=1e-3)


def test_cap_bets_keeps_highest_priority():
    bets = [{"game": 1, "family": "SPREAD", "priority": p} for p in (0.1, 0.3, 0.2)]
    bets.append({"game": 1, "family": "TOTAL", "priority": 0.05})
    assert [b["priority"] for b in br.cap_bets(bets, "game1")] == [0.3]
    assert [b["priority"] for b in br.cap_bets(bets, "game2")] == [0.3, 0.2]
    assert [b["priority"] for b in br.cap_bets(bets, "family1")] == [0.3, 0.05]
    assert len(br.cap_bets(bets, "all")) == 4


def test_rank_rules_breaks_a_tie_on_false_arms():
    def world(S_a, S_b):
        return {"A": {"S": S_a, "S_mcse": 1.0, "false_mean": 9.0}, "B": {"S": S_b, "S_mcse": 1.0, "false_mean": 2.0}}
    w = {"fair": world(-5, -5), "plus2": world(10.0, 9.5), "plus4": world(10.0, 9.5)}
    assert br.rank_rules(w) == ["B", "A"]
    w["plus2"], w["plus4"] = world(10.0, 3.0), world(10.0, 3.0)
    assert br.rank_rules(w) == ["A", "B"]
