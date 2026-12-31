"""W189.5: the push test itself. Plants (a dead cell and a live one in each sport, a part that answers nothing) and the committed result."""
import pytest

from prediction_market_bot.decision_trees import game_path as GP
from scripts import push_test as P

SPORTS = ("nba", "nfl", "nhl")


class _Stub:
    def __init__(self, todo, fn):
        self.COVERS, self.fn = frozenset(todo), fn

    def decide(self, row, ctx):
        return self.fn(row, ctx)


def _plant(monkeypatch, fn, sport):
    cell = next(c for c in P.cells() if c[0] == f"{sport}_moneyline")
    stub = _Stub({"|".join(cell)}, fn)
    monkeypatch.setattr(GP, "PARTS", ("plant",))
    monkeypatch.setattr(GP, "part", lambda name: stub)
    return P.push(todo=[cell])["|".join(cell)]


def _answer(p, row, why=None):
    return {"pick": "NO_BET", "lean": GP.lean(p, row["yes_bid"], row["yes_ask"], 0.02), "our_p": p, "no_price": why, "answers": {},
            "price_model": "plant", "price_as_of": None, "orders": "off"}


@pytest.mark.parametrize("sport", SPORTS)
def test_a_dead_cell_is_caught(monkeypatch, sport):
    assert _plant(monkeypatch, lambda row, ctx: _answer(0.6, row), sport)["status"] == "still"      # answers, and never looks at the game


@pytest.mark.parametrize("sport", SPORTS)
def test_a_live_cell_passes(monkeypatch, sport):
    from prediction_market_bot.decision_trees import line_answers as LA

    def live(row, ctx):
        p, _model, _asof, why = LA.our_price(row["market_ticker"], ctx["draws_root"])
        return _answer(p, row, why)

    got = _plant(monkeypatch, live, sport)
    assert got["status"] == "moved", got["why"]


def test_a_part_that_answers_nothing_does_not_pass(monkeypatch):
    assert _plant(monkeypatch, lambda row, ctx: None, "nba")["status"] == "no answer"
    assert _plant(monkeypatch, lambda row, ctx: _answer(None, row, "no saved game"), "nba") == {"status": "no answer", "why": "no saved game", "part": "plant"}


def test_every_committed_move_still_happens():
    """The map reads the committed result, so it may not claim a move the code no longer makes. A cell a part newly covers is pushed here without
    an edit; until ``push_test.py --write`` the map counts too few, never too many."""
    now, old = P.push(), P.committed()
    assert set(now) == {"|".join(c) for c in P.cells()}
    lost = [k for k, v in old.items() if v["status"] == "moved" and now.get(k, {}).get("status") != "moved"]
    assert not lost, f"committed as moving, no longer does: {lost}. python3 scripts/push_test.py"
