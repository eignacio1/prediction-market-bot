"""W183.6: cost and fill beside every arm, on a made-up choices file and on the committed lessons."""
import json
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees.arm_costs.choice_cost import (
    NAMES, apply_costs, choose_with_costs, costs_for, price_range, reprice, rest_se)
from prediction_market_bot.decision_trees.one_machine import check_choices, check_lesson, load_lessons

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / "src/prediction_market_bot/decision_trees/lessons/execution.jsonl"


def row(name, value, market="NBA_SPREAD", band="*", sport="NBA"):
    return {"layer": "execution", "name": name, "sport": sport, "market": market, "band": band, "value": value,
            "se": 0.001, "games": 100, "through": "2026-10-31", "source": "made up"}


ROWS = [row("take_cost", 0.03), row("rest_cost", 0.01), row("rest_fill", 0.20),
        row("demo_rest_fill", 0.99), row("take_cost:p00-15", 0.01)]
COSTS = costs_for(ROWS, "NBA", "NBA_SPREAD", "T1")


def arms(**nets):
    return {a: ({"net": nets[a], "se": 0.01, "games": 50} if a in nets else None)
            for a in ("RIDE", "FADE", "MODEL_FADE", "MOMENTUM", "POT_OF_GOLD")}


def test_resting_adds_the_taking_cost_back_then_pays_to_wait_only_when_filled():
    v = apply_costs(-0.01, 0.03, 0.01, 0.20)
    assert v["take"] == -0.01
    assert v["rest_per_fill"] == pytest.approx(0.01)
    assert v["rest"] == pytest.approx(0.002)


def test_a_losing_take_can_be_a_resting_bet_and_a_hopeless_one_stays_no_bet():
    won = choose_with_costs(arms(RIDE=-0.01), COSTS)
    assert (won["pick"], won["how"]) == ("RIDE", "rest")
    assert choose_with_costs(arms(RIDE=-0.05), COSTS)["pick"] == "NO_BET"


def test_a_good_arm_is_taken_and_a_tie_goes_to_taking():
    assert choose_with_costs(arms(RIDE=0.05), COSTS)["how"] == "take"
    tie = {"take_cost": (0.0, 0.0), "rest_cost": (0.0, 0.0), "rest_fill": (1.0, 0.0)}
    assert choose_with_costs(arms(FADE=0.02), tie)["how"] == "take"


def test_a_kind_that_never_fills_loses_its_place():
    never = dict(COSTS, rest_fill=(0.0, 0.0))
    assert choose_with_costs(arms(RIDE=-0.01), never)["pick"] == "NO_BET"


def test_demo_fill_is_not_read_and_price_range_folds():
    assert COSTS["rest_fill"][0] == 0.20
    assert set(COSTS) == set(NAMES)
    assert price_range(0.90) == price_range(0.10) == "p00-15"
    assert price_range(0.50) == "p35-50"
    assert costs_for(ROWS, "NBA", "NBA_SPREAD", "T1", 0.9)["take_cost"][0] == 0.01
    assert costs_for(ROWS, "NBA", "NBA_SPREAD", "T1", 0.5)["take_cost"][0] == 0.03


def test_a_fill_outside_zero_to_one_is_refused():
    with pytest.raises(ValueError):
        apply_costs(0.0, 0.01, 0.01, 1.2)


def test_the_resting_error_shrinks_with_the_fill_chance():
    per = apply_costs(0.02, 0.03, 0.01, 0.2)["rest_per_fill"]
    assert 0 < rest_se(0.01, per, COSTS) < 0.01


def test_reprice_reads_a_choices_file_without_changing_it_and_keeps_picks_it_cannot_price():
    doc = {"schema": 1, "as_of": "2026-10-31", "cells": {
        "NBA_SPREAD|T1": {"leaves": [{"when": {}, "arms": arms(RIDE=-0.01), "pick": "NO_BET"}]},
        "NBA_MONEYLINE|T1": {"leaves": [{"when": {}, "arms": arms(RIDE=0.01), "pick": "RIDE"}]}}}
    assert not check_choices(doc)
    before = json.dumps(doc, sort_keys=True)
    got = {r["cell"]: r for r in reprice(doc, ROWS, "NBA")}
    assert got["NBA_SPREAD|T1"]["pick"] == "RIDE" and got["NBA_SPREAD|T1"]["how"] == "rest"
    assert got["NBA_MONEYLINE|T1"]["pick"] == "RIDE" and got["NBA_MONEYLINE|T1"]["value"] is None
    assert json.dumps(doc, sort_keys=True) == before


def test_committed_lessons_are_clean_and_price_every_market_the_old_map_bets():
    raw = [json.loads(x) for x in FILE.read_text().splitlines()]
    assert not [r for r in raw if check_lesson(r)]
    rows = load_lessons()
    leaves = json.loads((ROOT / "src/prediction_market_bot/decision_trees/leaf_map.json").read_text())["leaves"]
    for key in leaves:
        sport, market, band = key.split("|")[:3]
        got = costs_for(rows, sport, market, band)
        assert got and got["take_cost"][0] > 0 and got["take_cost"][1] > 0 and 0 <= got["rest_fill"][0] <= 1, key
