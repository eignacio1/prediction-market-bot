"""W172.5: path_trace prints all seven layers, names what is missing, never reads a sealed result, and writes nothing."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import path_trace as pt  # noqa: E402

ROW = {"run_id": "r1", "ts_utc": "2026-10-01T00:00:00Z", "band": "T1", "market_type": "NBA_GAME_TOTAL", "market_ticker": "K-1",
       "start_time_utc": "2026-10-02T00:00:00Z", "outcome": 1, "router": {"arm": "FADE", "branch": "FADE", "leaf_id": "L"}}


def test_empty_row_names_every_missing_layer():
    out = pt.layers({}, [], {})
    assert set(out) == {k for k, _ in pt.NAMES}
    for k in ("price", "market", "factors", "arm", "net", "size", "order", "fill"):
        assert out[k].startswith("MISSING -> "), k
    assert out["result"].startswith("SEALED")  # unknown start is sealed


def test_result_is_sealed_from_the_freeze_on():
    assert pt.result_line(ROW) == "outcome=1"  # before LEAF-MAP-FWD's freeze
    sealed = dict(ROW, start_time_utc="2026-12-02T00:00:00Z")
    line = pt.result_line(sealed)
    assert line.startswith("SEALED") and "outcome=1" not in line


def test_net_of_another_arm_is_flagged_and_order_is_read():
    leaves = {"L": {"arm": "RIDE", "thin": False, "test": {"test_mean": 0.01, "test_lo": -0.01, "test_hi": 0.03, "test_n_games": 40}}}
    events = [{"row_id": "r1|K-1", "event": "arm_order", "ok": True, "side": "no", "price_yes": 0.5, "order_id": "o1",
               "size_for": {"arm": "FADE", "stake_usd": 2.0}}]
    out = pt.layers(ROW, events, leaves, {"o1": 3.0})
    assert "MAP's arm RIDE" in out["net"]
    assert "$2.0" in out["size"] and "o1" in out["order"] and out["fill"] == "3.0 contracts filled"


def test_pick_rows_keeps_only_the_newest(tmp_path):
    d = tmp_path / "settled"
    d.mkdir()
    (d / "NBA_NBA_GAME_TOTAL_T1.jsonl").write_text("".join(json.dumps(dict(ROW, ts_utc=f"2026-10-0{i}")) + "\n" for i in (3, 1, 2)))
    assert [r["ts_utc"] for r in pt.pick_rows(tmp_path, "NBA", 2, None)] == ["2026-10-02", "2026-10-03"]


def _nba_row():
    return {"sport": "NBA", "event_ticker": "KXNBATOTAL-26DEC01BOSNYK", "market_ticker": "KXNBATOTAL-26DEC01BOSNYK-220",
            "market_type": "NBA_GAME_TOTAL", "band": "T3", "horizon_hours_to_start": 0.5, "p_yes": 0.5, "yes_bid": 0.49, "yes_ask": 0.51,
            "ts_utc": "2026-12-01T23:30:00Z"}


def test_split_net_wire_is_byte_identical_while_off_and_adds_one_key_on(monkeypatch, tmp_path):
    from prediction_market_bot.decision_trees import leaf_map as lm
    from prediction_market_bot.decision_trees import shadow_route as sr
    from prediction_market_bot.decision_trees import split_net as sn

    # a real kept split, on a row where it overrides the map's arm
    kept = [s for s in lm.default_splits().index.values() if s["sport"] == "NBA" and s["series"] == "KXNBATOTAL" and s["kept"]]
    log = str(tmp_path / "ledger.jsonl")
    got = None
    for s in kept:
        flt = {s["filter"]: s["leaf"]}
        for move in (0.30, 0.45, 0.50, 0.55, 0.70):
            monkeypatch.delenv(sn.SWITCH, raising=False)
            off = sr.route_row(_nba_row(), "KXNBATOTAL", prev_mid=move, filters=flt, ledger_path=log)
            if off["arm_pre_split"]:
                got = (flt, move, off)
                break
        if got:
            break
    assert got, "no kept NBA total split overrides any leaf"
    flt, move, off = got
    assert "split_net" not in off
    monkeypatch.setenv(sn.SWITCH, "on")
    on = sr.route_row(_nba_row(), "KXNBATOTAL", prev_mid=move, filters=flt, ledger_path=log)
    assert on["split_net"][0]["arm"] == on["arm"]
    assert json.dumps({k: v for k, v in on.items() if k != "split_net"}, sort_keys=True) == json.dumps(off, sort_keys=True)
    line = pt.layers({"router": on}, [], {})["net"]
    assert line.startswith("split ") and "no interval" in line
    assert pt.layers({"router": off}, [], {})["net"].startswith("MISSING -> src/prediction_market_bot/decision_trees/split_net.py")
