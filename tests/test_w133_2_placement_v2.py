"""W133.2: placement_v2 - default OFF, gated on the H-EXEC-4 look record, per-book rules, cross only on a paid edge."""
import importlib
import sys
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees import placement_v2 as v2


@pytest.fixture
def look(tmp_path):
    p = tmp_path / "LOOK_1.md"
    p.write_text("recorded")
    return p


def test_off_by_default_and_without_look(tmp_path, look):
    args = ("NBA", "total", "MODEL_FADE", "yes", "KXNBATOTAL-26NOV30AAABBB-210", 0.50, 0.54, 0.60)
    assert v2.decide(*args, switch=None, look_path=look) is None
    assert v2.decide(*args, switch="off", look_path=look) is None
    assert v2.decide(*args, switch="on", look_path=tmp_path / "absent.md") is None  # the 12-01 look is not recorded
    assert v2.decide(*args, switch="on", look_path=look) is not None


def test_nothing_imports_it():
    root = Path(__file__).resolve().parents[1] / "src"
    hits = [p for p in root.rglob("*.py") if "placement_v2" in p.read_text() and p.name not in ("placement_v2.py", "placement_branch.py")]
    assert hits == []  # W135.3: only placement_branch.py (default OFF, look-gated) imports it; nothing else may


def test_cross_only_when_model_edge_pays_the_taker_fee(look):
    s = "KXNBATOTAL-26NOV30AAABBB-210"
    ask = 0.54
    fee = v2.money.fee_rate(s, ask, "taker")
    thin = v2.decide("NBA", "total", "MODEL_FADE", "yes", s, 0.50, ask, ask + fee - 0.001, "on", look)
    assert thin.option == "rest_touch" and thin.price_yes == 0.50 and thin.lifetime_s == 20
    fat = v2.decide("NBA", "total", "MODEL_FADE", "yes", s, 0.50, ask, ask + fee + 0.02, "on", look)
    assert fat.option == "cross" and fat.price_yes == 0.54


def test_no_side_prices_in_its_own_frame(look):
    s = "KXNBASPREAD-26NOV30AAABBB-AAA9"
    d = v2.decide("NBA", "spread", "FADE", "no", s, 0.50, 0.54, 0.20, "on", look)  # own p(no) 0.80 vs own ask 1-0.50 = 0.50
    assert d.option == "cross" and d.price_yes == 0.50
    t = v2.decide("NBA", "spread", "FADE", "no", s, 0.50, 0.54, 0.49, "on", look)  # own p 0.51 < 0.50 + fee
    assert t.option == "rest_touch" and t.price_yes == 0.54


def test_tree_state_arms_never_cross(look):
    s = "KXNBASPREAD-26NOV30AAABBB-AAA9"
    d = v2.decide("NBA", "spread", "MOMENTUM", "yes", s, 0.50, 0.54, 0.99, "on", look)
    assert d.option == "rest_touch"
    forged = v2.Rule(0, 20, True, "x")
    v2.BOOK_RULES[("NBA", "spread", "MOMENTUM", "yes")] = forged
    try:
        assert v2.rule_for("NBA", "spread", "MOMENTUM", "yes").cross_on_edge is False
    finally:
        v2.BOOK_RULES[("NBA", "spread", "MOMENTUM", "yes")] = v2.Rule(0, 20, False, "restored")


def test_bad_books_are_not_decided(look):
    s = "KXNBATOTAL-26NOV30AAABBB-210"
    assert v2.decide("NBA", "total", "MODEL_FADE", "yes", s, None, 0.54, 0.6, "on", look) is None
    assert v2.decide("NBA", "total", "MODEL_FADE", "yes", s, 0.54, 0.50, 0.6, "on", look) is None


def test_best_offset_derivation():
    assert v2.best_offset({0: (40, 0), 1: (36, 0), 2: (29, 0), 3: (15, 0)}) == 0  # the measured case: no flow anywhere
    assert v2.best_offset({0: (40, 2), 1: (36, 12), 2: (29, 10), 3: (15, 5)}) == 1  # flow appears one tick in: 0.30 - 0.05 beats the 1c cost
    assert v2.best_offset({0: (40, 10), 1: (36, 10), 2: (29, 8)}) == 0  # same flow, the extra ticks only cost
    assert v2.best_offset({0: (4, 0), 1: (3, 3)}) == 0  # under 5 eligible orders is not a rate


def test_every_rule_has_a_derivation_and_lifetime_inside_incumbent():
    for k, r in v2.BOOK_RULES.items():
        assert r.why and 0 < r.lifetime_s < v2.INCUMBENT_LIFETIME_S and r.offset_ticks >= 0


def test_prereg_and_doctrine_row_exist():
    root = Path(__file__).resolve().parents[1]
    assert "FROZEN" in (root / "12_EXPLORATORY/exec_placement/PREREG.md").read_text()
    assert "| H-EXEC-5 |" in (root / "02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md").read_text()
