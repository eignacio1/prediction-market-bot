"""W133.1 / GG-2014: arm_orders._placed(day=, event=) keeps only what sizing reads, with identical sizing numbers."""
import json
from datetime import datetime, timezone

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import row_sizing as rs


def _log(tmp_path, rows):
    p = tmp_path / "orders.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    return p


def test_filter_drops_old_unrelated_orders_but_keeps_today_and_game(tmp_path):
    ev = "KXNBAGAME-26NOV29LALBOS"
    rows = [{"event": ao.ORDER_EVENT, "ok": True, "ts": "2026-10-01T00:00:00Z", "event_ticker": "KXNBAGAME-26OCT01AAABBB", "stake_usd": 5},
            {"event": ao.ORDER_EVENT, "ok": True, "ts": "2026-11-29T01:00:00Z", "event_ticker": "KXNBAGAME-26NOV29NYKMIA", "stake_usd": 5},
            {"event": ao.ORDER_EVENT, "ok": True, "ts": "2026-11-28T01:00:00Z", "event_ticker": ev, "stake_usd": 5},
            {"event": ao.ORDER_EVENT, "ok": False, "ts": "2026-11-29T01:00:00Z", "event_ticker": ev, "stake_usd": 5}]
    p = _log(tmp_path, rows)
    assert len(ao._placed(p)) == 3
    kept = ao._placed(p, day="2026-11-29", event=ev)
    assert len(kept) == 2 and all(e["ts"] != "2026-10-01T00:00:00Z" for e in kept)


def test_open_exposure_identical_filtered_vs_full(tmp_path):
    ev = "KXNBAGAME-26NOV29LALBOS"
    rows = [{"event": ao.ORDER_EVENT, "ok": True, "ts": f"2026-{m}T00:00:00Z", "event_ticker": e, "stake_usd": 3, "arm": "RIDE"}
            for m, e in [("10-01", "KXNBAGAME-26OCT01AAABBB"), ("11-29", "KXNBAGAME-26NOV29NYKMIA"), ("11-28", ev), ("11-29", ev)]]
    p = _log(tmp_path, rows)
    full = rs.open_exposure(ao._placed(p), ev, "2026-11-29", "RIDE")
    part = rs.open_exposure(ao._placed(p, day="2026-11-29", event=ev), ev, "2026-11-29", "RIDE")
    assert full == part
