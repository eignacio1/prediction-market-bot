"""PM_MAP_ORDERS_OFF: demo orders from the judged leaf map stop per sport; unset changes nothing; the row and router are untouched."""
import copy

from prediction_market_bot.decision_trees import arm_orders as ao


def test_unset_or_unknown_withholds_nothing():
    for v in ("", "off", "nfl", "mlb"):
        assert not any(ao.map_orders_off({"sport": s}, v) for s in ("NBA", "nhl", "nfl", "mlb"))


def test_only_the_named_sports_are_withheld():
    assert ao.map_orders_off({"sport": "NHL"}, "nhl") and not ao.map_orders_off({"sport": "NBA"}, "nhl")
    assert ao.map_orders_off({"sport": "NBA"}, " NHL , nba ") and not ao.map_orders_off({"sport": "NFL"}, "nhl,nba")


def test_act_skips_before_any_venue_call(monkeypatch, tmp_path):
    monkeypatch.setenv(ao.MAP_OFF_ENV, "nhl")
    monkeypatch.setattr(ao, "mode", lambda: "on")
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda **k: None)
    row = {"sport": "NHL", "market_ticker": "KXNHLTOTAL-X-5", "event_ticker": "KXNHLTOTAL-X", "run_id": "r", "market_type": "NHL_GAME_TOTAL", "mid": 0.6,
           "router": {"branch": "RIDE", "side": "yes", "arm": "RIDE", "leaf_id": "NHL|NHL_GAME_TOTAL|T1|2|na", "reason": "leaf_arm:RIDE"}}
    before = copy.deepcopy(row)
    r = ao.act(row, client=None, log=tmp_path / "o.jsonl")     # client None: any venue call would raise
    assert r["reason"] == ao.MAP_OFF_REASON and r["arm"] == "NO_BET" and r["arm_pre_map_off"] == "RIDE" and row == before
