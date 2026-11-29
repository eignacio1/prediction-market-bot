import json
from prediction_market_bot.c4_risk_engine.exposure_gate import shadow_state


def test_shadow_state_streams_and_filters(tmp_path):
    p = tmp_path / "o.jsonl"
    rows = [
        {"event": "shadow_order", "ok": True, "order_id": "a", "ticker": "T1", "stake_usd": 2.5},
        {"event": "shadow_order", "ok": False, "order_id": "b", "ticker": "T2", "stake_usd": 1},
        {"event": "other", "ok": True, "order_id": "c", "ticker": "T3", "stake_usd": 1},
        {"event": "shadow_order", "ok": True, "order_id": "d", "ticker": "T4"},
    ]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    st = shadow_state(p, 100.0)
    assert [(x["kalshi_ticker"], x["size_usd"]) for x in st["open_positions"]] == [("T1", 2.5), ("T4", 0.0)]


def test_shadow_state_missing_file(tmp_path):
    assert shadow_state(tmp_path / "none.jsonl")["open_positions"] == []
