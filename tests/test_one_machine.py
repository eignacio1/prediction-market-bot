"""DOCTRINE 1c: the shared formats Wave 183's blocks plug into."""
import json

import pytest

from prediction_market_bot.decision_trees import one_machine as om

ARM = {"net": 0.01, "se": 0.01, "games": 40}
ALL = {a: ARM for a in om.ARMS if a != "NO_BET"}
GOOD = {"schema": 1, "as_of": "2026-12-26T00:00:00Z", "cells": {"NBA_SPREAD|T2": {"asks": ["gap", "price"], "leaves": [
    {"when": {"gap": [0.03, 1.0], "price": [0.2, 0.8]}, "arms": ALL, "pick": "MODEL_FADE"}, {"when": {"price": [0.0, 1.0]}, "arms": {**ALL, "POT_OF_GOLD": None}, "pick": "NO_BET"}]}}}


def test_the_first_leaf_that_fits_decides_and_a_missing_answer_decides_nothing(tmp_path):
    assert om.check_choices(GOOD) == []
    assert om.choose(GOOD, "NBA_SPREAD", "T2", {"gap": 0.05, "price": 0.5})["pick"] == "MODEL_FADE"
    assert om.choose(GOOD, "NBA_SPREAD", "T2", {"gap": None, "price": 0.5})["pick"] == "NO_BET"
    assert om.choose(GOOD, "NBA_SPREAD", "T2", {}) is None and om.choose(None, "NBA_SPREAD", "T2", {}) is None
    (tmp_path / "nba_lines.json").write_text(json.dumps(GOOD))
    assert om.load_choices("NBA", tmp_path)["cells"] == GOOD["cells"] and om.load_choices("NHL", tmp_path) is None


def test_a_file_that_forgets_an_arm_is_refused(tmp_path):
    bad = json.loads(json.dumps(GOOD)); del bad["cells"]["NBA_SPREAD|T2"]["leaves"][0]["arms"]["POT_OF_GOLD"]
    assert om.check_choices(bad)
    (tmp_path / "nba_lines.json").write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        om.load_choices("NBA", tmp_path)
    for part in ("lines", "players"):
        (tmp_path / f"nba_{part}.json").write_text(json.dumps(GOOD))
    with pytest.raises(ValueError):                       # two blocks may not own one cell
        om.load_choices("NBA", tmp_path)


def test_a_cell_with_nothing_of_its_own_starts_from_its_neighbours():
    r = lambda **k: {"layer": "execution", "name": "cost", "sport": "*", "market": "*", "band": "*", "value": 2.5, "se": .2, "games": 900, "through": "2026-12-20", "source": "x", **k}
    rows = [r(), r(sport="NBA", value=2.0), r(sport="NBA", market="NBA_SPREAD", band="T2", value=1.5), r(sport="NBA", value=1.9, through="2026-12-25")]
    assert not any(om.check_lesson(x) for x in rows)
    assert [om.lesson(rows, "execution", "cost", *a)["value"] for a in (("NBA", "NBA_SPREAD", "T2"), ("NBA", "NBA_GAME_TOTAL", "T1"), ("NFL",))] == [1.5, 1.9, 2.5]
    assert om.lesson(rows, "game", "cost", "NBA") is None


def test_rest_is_an_arm_a_leaf_may_carry():
    five = {a: None for a in om.ARMS if a != "NO_BET"}
    rest = {"net": .02, "se": .007, "games": 977, "side": "NO", "offer": "inside1", "start": 240, "cancel": 30, "fill": .74}
    doc = lambda arms, pick: {"schema": 1, "as_of": "2026-12-28", "cells": {"NBA_PLAYER_POINTS|T3": {"asks": ["price"], "leaves": [{"when": {"price": [0, 1]}, "arms": arms, "pick": pick}]}}}
    assert om.check_choices(doc({**five, "REST": rest}, "REST")) == [] and om.check_choices(doc(five, "NO_BET")) == []
    assert om.check_choices(doc(five, "REST")) and om.check_choices(doc({**five, "REST": {"net": .02, "se": .007, "games": 9}}, "NO_BET"))
    assert om.choose(doc({**five, "REST": rest}, "REST"), "NBA_PLAYER_POINTS", "T3", {"price": .48})["pick"] == "REST"
