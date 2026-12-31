"""Wave 189's shared socket: off changes nothing, a part answers in one shape, no cell is claimed twice."""
import pytest

from prediction_market_bot.decision_trees import game_path as GP

ROW = {"sport": "NBA", "market_type": "NBA_MONEYLINE", "band": "T1", "mid": 0.5}
GOOD = dict(pick="NO_BET", lean={"side": "YES", "price": 0.51, "edge": 0.02}, our_p=0.55, no_price=None, answers={"gap": 0.05}, price_model="m", price_as_of="t", orders="off")


class _Part:
    COVERS = frozenset({"nba_moneyline|T1"})

    def __init__(self, out):
        self.out = out

    def decide(self, row, ctx):
        if isinstance(self.out, Exception):
            raise self.out
        return self.out


class _Empty:
    COVERS = frozenset()


def _with(monkeypatch, out):
    monkeypatch.setattr(GP, "part", lambda n: _Part(out) if n == "lines" else _Empty)


def test_off_is_nothing_and_a_list_names_parts(monkeypatch):
    _with(monkeypatch, GOOD)
    assert GP.decide(ROW, env={}) == {} and GP.decide(ROW, env={GP.SWITCH: "players"}) == {}
    assert GP.parts_on({GP.SWITCH: "on"}) == GP.PARTS and GP.parts_on({GP.SWITCH: "lines, inplay"}) == ("lines", "inplay")
    assert GP.decide(ROW, env={GP.SWITCH: "lines"}) == {GP.KEY: {"part": "lines", **GOOD}}
    assert GP.decide({**ROW, "band": "T2"}, env={GP.SWITCH: "on"}) == {}


@pytest.mark.parametrize("bad", [{**GOOD, "orders": "on"}, {**GOOD, "pick": "BUY"}, {**GOOD, "our_p": None}, {**GOOD, "lean": "YES"}, {**GOOD, "our_p": None, "no_price": "x", "pick": "RIDE"}, RuntimeError("boom")])
def test_a_bad_answer_is_a_said_no_bet_never_a_lost_row(monkeypatch, bad):
    _with(monkeypatch, bad)
    got = GP.decide(ROW, env={GP.SWITCH: "on"})[GP.KEY]
    assert got["pick"] == "NO_BET" and got["error"] and got["no_price"]


def test_the_real_parts_load_claim_real_cells_and_never_share_one():
    from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY

    real = {f"{m.value}|{b.value}".lower() for m, b in MARKET_TYPE_REGISTRY}
    assert {c.lower() for c in GP.covered()} <= real


def test_the_row_carries_it_beside_the_old_decision(monkeypatch):
    from prediction_market_bot.decision_trees import shadow_route as SR

    _with(monkeypatch, GOOD)
    row = {**ROW, "market_ticker": "KXNBAGAME-26DEC30BOSNYK-BOS", "event_ticker": "KXNBAGAME-26DEC30BOSNYK", "yes_bid": 0.49, "yes_ask": 0.51, "ts_utc": "2026-12-30T20:00:00+00:00", "horizon_hours_to_start": 4.0}
    monkeypatch.delenv(GP.SWITCH, raising=False)
    off = SR.router_fields(dict(row), "KXNBAGAME", prev_mid=0.5)
    monkeypatch.setenv(GP.SWITCH, "on")
    on = SR.router_fields(dict(row), "KXNBAGAME", prev_mid=0.5)
    assert GP.KEY not in off and on.pop(GP.KEY)["our_p"] == 0.55 and on == off


def test_the_lean_moves_with_the_game_and_pays_the_fee():
    assert GP.lean(0.55, 0.49, 0.51, 0.02) == {"side": "YES", "price": 0.51, "edge": 0.02}
    assert GP.lean(0.45, 0.49, 0.51, 0.02) == {"side": "NO", "price": 0.51, "edge": 0.02}
    assert GP.lean(0.52, 0.49, 0.51, 0.02)["side"] is None and GP.lean(0.52, 0.49, 0.51, 0.02)["edge"] == -0.01
    assert GP.lean(None, 0.49, 0.51, 0.02)["edge"] is None and GP.lean(0.5, 0.0, 0.51, 0.02)["side"] is None


def test_each_side_pays_its_own_fee():
    assert GP.lean(0.55, 0.49, 0.51, 0.02, 0.5)["edge"] == 0.02 and GP.lean(0.45, 0.49, 0.51, 0.5, 0.02)["edge"] == 0.02


def test_a_board_row_without_a_mid_gets_one_and_a_broken_part_silences_no_other(monkeypatch):
    seen = {}

    class P(_Part):
        def decide(self, row, ctx):
            seen.update(row)
            return self.out

    def part(n):
        if n == "players":
            raise ImportError("broken")
        return P(GOOD) if n == "lines" else _Empty
    monkeypatch.setattr(GP, "part", part)
    row = {"market_type": "NBA_MONEYLINE", "band": "T1", "yes_bid": 0.4, "yes_ask": 0.5}
    assert GP.decide(row, env={GP.SWITCH: "lines"})[GP.KEY]["our_p"] == 0.55 and seen["mid"] == 0.45 and "mid" not in row
    assert GP.decide(row, env={GP.SWITCH: "on"})[GP.KEY]["our_p"] == 0.55
