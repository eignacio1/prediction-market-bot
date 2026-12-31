"""Wave 190's shared frame: one game, every line, every arm at its own price (DOCTRINE 1d)."""
import sys
import types

from prediction_market_bot.decision_trees import game_board as B

T = "KXNBAGAME-26DEC28CLEBOS-BOS"
ROW = {"market_ticker": T, "market_type": "NBA_MONEYLINE", "band": "T1", "yes_bid": 0.77, "yes_ask": 0.78, "ts_utc": "2026-12-28T23:55:00Z"}
DEC = {"our_p": 0.70, "price_as_of": "2026-12-28T23:00:00Z"}


def _put(monkeypatch, name, **fns):
    monkeypatch.setitem(sys.modules, f"{B.__name__}.{name}", types.SimpleNamespace(**fns))


def _by_arm(got):
    return {s["arm"]: s for s in got["strings"]}


def test_off_is_nothing_and_arms_is_needed():
    assert B.build([(ROW, DEC)], env={}) == {} and B.stages_on({"PM_GAME_BOARD": "facts,clock"}) == ()


def test_every_arm_is_there_with_its_own_price_and_way_in():
    got = B.build([(ROW, DEC)], {"prev_mid": {T: 0.70}}, {"PM_GAME_BOARD": "arms"})
    a = _by_arm(got)
    assert set(a) == set(B.ARMS) and not got["notes"] and len({s["sid"] for s in got["strings"]}) == len(B.ARMS)
    assert (a["RIDE"]["side"], a["RIDE"]["entry"]) == ("YES", 0.78) and (a["FADE"]["side"], a["FADE"]["entry"]) == ("NO", 0.23)
    assert (a["REST"]["side"], a["REST"]["how"]) == ("NO", "rest@0.22") and a["MOMENTUM"]["side"] == "YES"
    assert not a["POT_OF_GOLD"]["can"] and a["POT_OF_GOLD"]["why_not"]


def test_no_game_price_still_leaves_the_market_arms():
    a = _by_arm(B.build([(ROW, None)], env={"PM_GAME_BOARD": "arms"}))
    assert a["RIDE"]["can"] and a["FADE"]["can"] and not a["MODEL_FADE"]["can"] and a["RIDE"]["edge"] is None


def test_a_fact_that_crosses_the_price_turns_the_trade_around(monkeypatch):
    """The star is hurt: our chance falls from .60 to .40 on a 50 / 52 book. The trade must flip, not only its number (audit, 12-30)."""
    row, dec = {**ROW, "yes_bid": 0.50, "yes_ask": 0.52}, {**DEC, "our_p": 0.60}
    before = _by_arm(B.build([(row, dec)], env={"PM_GAME_BOARD": "arms"}))
    _put(monkeypatch, "facts", update=lambda r, d, c, plan: {**d, "our_p": 0.40, "price_as_of": r["ts_utc"], "facts": {"out": "star"}})
    after = _by_arm(B.build([(row, dec)], env={"PM_GAME_BOARD": "facts,arms"}))
    for arm in ("MODEL_FADE", "REST"):
        assert before[arm]["side"] == "YES" and after[arm]["side"] == "NO" and after[arm]["edge"] > 0 and after[arm]["facts"] == {"out": "star"}
    assert after["RIDE"]["entry"] == before["RIDE"]["entry"]


def test_an_answer_too_old_for_its_horizon_is_no_answer(monkeypatch):
    _put(monkeypatch, "clock", plan=lambda r, c: {"budget_ms": 50, "depth": 1, "max_age_h": 0.5})
    a = _by_arm(B.build([(ROW, DEC)], env={"PM_GAME_BOARD": "clock,arms"}))
    assert not a["MODEL_FADE"]["can"] and "0.92 h old" in a["MODEL_FADE"]["why_not"] and a["RIDE"]["can"] and a["RIDE"]["clock"]["depth"] == 1


def test_a_parlay_enters_as_its_own_row():
    got = B.build([({"market_ticker": "COMBO", "market_type": "nba_same_game_combo", "band": "T3", "game": "26DEC28CLEBOS", "legs": [{}, {}]}, None)], env={"PM_GAME_BOARD": "arms"})
    assert not got["notes"] and {s["why_not"] for s in got["strings"]} == {"a parlay has no order book here"} and got["strings"][0]["game"] == "26DEC28CLEBOS"


def test_a_bad_stage_costs_only_itself(monkeypatch):
    _put(monkeypatch, "clock", plan=lambda r, c: 1 / 0)
    _put(monkeypatch, "facts", update=lambda r, d, c, p: 1 / 0)
    _put(monkeypatch, "record", apply=lambda s, c: [{**s[0], "entry": 0.5}] + s[1:])
    _put(monkeypatch, "routes", apply=lambda s, c: [{**x, "route": "none", "story": []} for x in s])
    got = B.build([(ROW, DEC)], env={"PM_GAME_BOARD": "on"})
    assert got["stages"] == ["arms", "routes"] and len(got["notes"]) == 3 and _by_arm(got)["RIDE"]["entry"] == 0.78 and _by_arm(got)["RIDE"]["route"] == "none"
    for bad in (lambda s, c: s[1:], lambda s, c: s + s[:1], lambda s, c: [{**x, "worth": {"net": 0.1}} for x in s]):
        _put(monkeypatch, "record", apply=bad)
        assert "record" not in B.build([(ROW, DEC)], env={"PM_GAME_BOARD": "arms,record"})["stages"]
