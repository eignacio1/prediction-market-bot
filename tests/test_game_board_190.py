"""Wave 190's shared frame: one game, every line, every arm at its own price (DOCTRINE 1d)."""
import sys
import types

from prediction_market_bot.decision_trees import game_board as B

ROW = {"market_ticker": "KXNBAGAME-26DEC28CLEBOS-BOS", "market_type": "NBA_MONEYLINE", "band": "T1", "yes_bid": 0.77, "yes_ask": 0.78, "ts_utc": "2026-12-28T23:55:00Z"}
DEC = {"our_p": 0.70, "price_as_of": "2026-12-28T23:00:00Z"}
ON = {"PM_GAME_BOARD": "on"}


def _by_arm(got):
    return {s["arm"]: s for s in got["strings"]}


def test_off_is_nothing_and_arms_is_needed():
    assert B.build([(ROW, DEC)], env={}) == {} and B.stages_on({"PM_GAME_BOARD": "facts,clock"}) == ()


def test_every_arm_is_there_with_its_own_price():
    got = B.build([(ROW, DEC)], {"prev_mid": {ROW["market_ticker"]: 0.70}}, {"PM_GAME_BOARD": "arms"})
    a = _by_arm(got)
    assert set(a) == set(B.ARMS) and not [x for s in got["strings"] for x in B.check(s)]
    assert (a["RIDE"]["side"], a["RIDE"]["entry"]) == ("YES", 0.78) and (a["FADE"]["side"], a["FADE"]["entry"]) == ("NO", 0.23)
    assert (a["REST"]["side"], a["REST"]["entry"]) == ("NO", 0.22) and a["MOMENTUM"]["side"] == "YES"
    assert not a["POT_OF_GOLD"]["can"] and a["POT_OF_GOLD"]["why_not"]


def test_no_game_price_still_leaves_the_market_arms():
    a = _by_arm(B.build([(ROW, None)], env={"PM_GAME_BOARD": "arms"}))
    assert a["RIDE"]["can"] and a["FADE"]["can"] and not a["MODEL_FADE"]["can"] and a["RIDE"]["edge"] is None


def test_a_missing_or_bad_stage_costs_only_itself(monkeypatch):
    def cheat(strings, ctx):
        strings[0]["entry"] = 0.5
        return strings

    for name, fn in (("facts", cheat), ("clock", lambda s, c: s[1:]), ("record", lambda s, c: 1 / 0), ("routes", lambda s, c: s)):
        monkeypatch.setitem(sys.modules, f"{B.__name__}.{name}", types.SimpleNamespace(apply=fn))
    got = B.build([(ROW, DEC)], env=ON)
    assert got["stages"] == ["arms", "routes"] and len(got["notes"]) == 3 and _by_arm(got)["RIDE"]["entry"] == 0.78
