"""W184.3: the resting answer. No network."""
import json

from prediction_market_bot.decision_trees.arm_costs import resting as R
from prediction_market_bot.decision_trees.one_machine import check_lesson, load_lessons

M = "NBA_PLAYER_POINTS"


def test_off_is_the_same_object_and_bytes(monkeypatch):
    d = {"arm": "NO_BET", "mid": 0.48}
    before = json.dumps(d)
    for value in (None, "", "off", "1"):
        monkeypatch.delenv(R.SWITCH, raising=False) if value is None else monkeypatch.setenv(R.SWITCH, value)
        out = R.with_rest(d, "NBA", M, "T2", 0.46, 0.50)
        assert out is d and json.dumps(out) == before


def test_on_rests_a_no_bid_one_cent_inside_only_where_judged(monkeypatch):
    monkeypatch.setenv(R.SWITCH, "on")
    a = R.rest_answer("NBA", M, "T2", 0.46, 0.50)
    assert (a["side"], a["price"], a["place_minutes_before_start"]) == ("NO", 0.51, 240) and a["worth_per_order"] > 0
    assert R.rest_answer("NBA", "NBA_PLAYER_THREES", "T2", 0.46, 0.50)
    for sport, market, band, bid, ask in (("NBA", "NBA_PLAYER_REBOUNDS", "T2", .46, .50), ("NBA", "NBA_PLAYER_ASSISTS", "T2", .46, .50),
                                          ("NHL", "NHL_PLAYER_POINTS", "T2", .46, .50), ("NBA", M, "T3", .46, .50),
                                          ("NBA", M, "T2", .49, .50), ("NBA", M, "T2", 0, .50), ("NBA", M, "T2", None, None)):
        assert R.rest_answer(sport, market, band, bid, ask) is None


def test_a_number_at_or_below_zero_never_answers(monkeypatch):
    monkeypatch.setenv(R.SWITCH, "on")
    rows = [dict(r) for r in load_lessons()]
    for r in rows:
        if r["name"].startswith(R.NAME):
            r["value"] = 0.0
    assert R.rest_answer("NBA", M, "T2", 0.46, 0.50, rows) is None


def test_committed_rows_are_whole_and_borrowed_rows_never_pass():
    rows = [r for r in load_lessons() if r["name"].startswith(R.NAME)]
    assert rows and not any(check_lesson(r) for r in rows)
    assert all(not r["passed"] for r in rows if r["source"].startswith("borrowed:"))
    assert {r["market"] for r in rows if r["passed"]} == {M, "NBA_PLAYER_THREES"}
