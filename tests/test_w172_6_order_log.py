"""W172.6 / GG-675: no lost write, failed cancel or partial read passes silently."""
import json

import pytest

from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.c5_execution import kalshi_client as kc


@pytest.fixture
def log(tmp_path, monkeypatch):
    p = tmp_path / "demo_fill.jsonl"
    monkeypatch.setenv(pol.LOG_ENV, str(p))
    return p


def rows(p):
    return [json.loads(x) for x in p.read_text().splitlines()]


def test_failed_write_is_printed_and_counted(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv(pol.LOG_ENV, str(tmp_path))  # a directory: open() raises OSError
    before = pol.LOG_WRITE_FAILURES
    pol.append_log({"event": "cancel_ok", "order_id": "o1"})  # must not raise
    assert pol.LOG_WRITE_FAILURES == before + 1
    err = capsys.readouterr().err
    assert "DEMO_FILL_LOG_WRITE_FAILED" in err and '"o1"' in err


class Refuses:
    calls = 0

    def cancel_order(self, order_id, market_ticker=None):
        self.calls += 1
        return False, {"error": "HTTP 400"}


def test_failed_cancel_is_retried_a_bounded_number_of_times(log, capsys):
    c = Refuses()
    pol.append_log({"event": "cancel_scheduled", "order_id": "o1", "position_id": "p1", "ticker": "T", "due_ts": 0})
    assert pol.cancel_now(c, "o1", "p1", "T", "unfilled_after_N") is False
    for _ in range(10):
        pol.sweep_overdue(c, now_ts=1.0)
    assert c.calls == pol.CANCEL_MAX_ATTEMPTS
    events = [r["event"] for r in rows(log)]
    assert events.count("cancel_failed_retry") == pol.CANCEL_MAX_ATTEMPTS - 1
    assert events.count("cancel_failed") == 1  # one final row per order, as readers expect
    assert pol.pending_cancels() == {}
    assert "DEMO_FILL_CANCEL_FAILED" in capsys.readouterr().err


def test_historical_cancel_failed_rows_stay_final(log):
    pol.append_log({"event": "cancel_scheduled", "order_id": "old", "due_ts": 0})
    pol.append_log({"event": "cancel_failed", "order_id": "old", "response": {"error": "HTTP 400"}})
    assert pol.pending_cancels() == {}


@pytest.mark.parametrize("method,args", [("fetch_player_points_markets", {}),
                                         ("fetch_game_markets", {"series_ticker": "KXNFLGAME"})])
def test_partial_page_read_is_not_ok(monkeypatch, method, args):
    client = kc.KalshiMarketClient("k" * 36)
    pages = iter([(True, {"markets": [{"ticker": "A"}, {"ticker": "B"}], "cursor": "n"}),
                  (False, {"error": "HTTP 500"})])
    monkeypatch.setattr(client, "_get", lambda *a, **k: next(pages))
    before = kc.PARTIAL_READS
    ok, snap = getattr(client, method)(page_size=2, **args)
    assert ok is False and snap.markets == []
    assert kc.PARTIAL_READS == before + 1
