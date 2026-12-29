"""W185.2: the rest choices file, its answers, and OFF leaving a decision untouched."""
from __future__ import annotations

import pytest

from prediction_market_bot.decision_trees import rest_answers as ra
from prediction_market_bot.decision_trees.arm_costs import resting as simple
from prediction_market_bot.decision_trees.one_machine import check_choices

STATS = ("POINTS", "REBOUNDS", "ASSISTS", "THREES")


def test_file_is_clean_and_asks_only_the_spread():
    d = ra.load()
    assert check_choices(d) == []
    assert sorted(d["cells"]) == sorted(f"NBA_PLAYER_{s}|T2" for s in STATS)
    assert all(c["asks"] == ["spread"] for c in d["cells"].values())


def test_off_returns_the_same_object(monkeypatch):
    monkeypatch.delenv(ra.SWITCH, raising=False)
    decision = {"pick": "NO_BET"}
    assert ra.with_rest_tree(decision, "NBA_PLAYER_POINTS", "T2", .40, .45) is decision
    assert ra.rest_tree_answer("NBA_PLAYER_POINTS", "T2", .40, .45) is None


@pytest.mark.parametrize("stat", STATS)
def test_agrees_with_the_simple_rule(monkeypatch, stat):
    """Same orders and same price as 184.3's rule across books; the simple rule's own key is left alone."""
    monkeypatch.setenv(ra.SWITCH, "on")
    monkeypatch.setenv(simple.SWITCH, "on")
    market = f"NBA_PLAYER_{stat}"
    for bid, ask in ((.05, .09), (.20, .21), (.20, .22), (.42, .50), (.70, .74)):
        old = simple.rest_answer("NBA", market, "T2", bid, ask)
        new = ra.rest_tree_answer(market, "T2", bid, ask)
        assert (new["pick"] == "REST") == (old is not None)
        if old:
            assert new["price"] == old["price"]
        both = ra.with_rest_tree({"resting": old}, market, "T2", bid, ask)
        assert both["resting"] == old


def test_unanswerable(monkeypatch):
    monkeypatch.setenv(ra.SWITCH, "on")
    assert ra.rest_tree_answer("NBA_PLAYER_POINTS", "T3", .40, .45) is None
    assert ra.rest_tree_answer("NBA_PLAYER_POINTS", "T2", None, .45) is None
    assert ra.rest_tree_answer("NBA_PLAYER_POINTS", "T2", .45, .45) is None
    assert ra.rest_tree_answer("NBA_PLAYER_POINTS", "T2", .44, .45)["pick"] == "NO_BET"
