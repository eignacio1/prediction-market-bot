"""W175.4: the resting cheap-scorer demo bid. Fake venue and fake public data; no network."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from prediction_market_bot.decision_trees import scorer_rest_orders as sr
import run_scorer_rest_orders as run
import scorer_rest_install as inst

NOW = datetime(2026, 12, 23, 18, 0, tzinfo=timezone.utc)
START = NOW.timestamp() + sr.POST_LEAD_S - 120
TICKER = "KXNHLGOAL-26DEC23AAABBB-AAAPLAYER1-1"


class FakeClient:
    def __init__(self, existing=0, demo_ask=0.0, resting=()):
        self.submitted, self.cancelled = [], []
        self.existing, self.demo_ask, self.resting = existing, demo_ask, list(resting)

    def _get(self, path, params=None, authenticated=False):
        if (params or {}).get("status") == "resting":
            return True, {"orders": self.resting}
        return True, {"orders": [{}] * self.existing}

    def get_demo_market_book(self, ticker):
        return True, {"yes_bid": 0.0, "yes_ask": self.demo_ask}

    def submit_order(self, **kw):
        self.submitted.append(kw)
        return SimpleNamespace(ok=True, order_id="oid-%d" % len(self.submitted), error=None, contracts=9)

    def get_order(self, oid):
        return True, {"order": {"fill_count_fp": "0"}}

    def cancel_order(self, oid, market_ticker=None):
        self.cancelled.append((oid, market_ticker))
        return True, {}


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(sr, "demo_host_ok", lambda: True)
    monkeypatch.setattr(sr.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(sr.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(sr.pol, "cash_skip_reason", lambda c, s: None)
    return SimpleNamespace(log=tmp_path / "scorer_rest" / "orders.jsonl", client=FakeClient())


def market(bid=0.10, ask=0.13, ticker=TICKER, floor=0.5):
    return {"ticker": ticker, "event_ticker": "KXNHLGOAL-26DEC23AAABBB", "floor_strike": floor, "yes_sub_title": "A Player: 1+",
            "yes_bid_dollars": f"{bid:.4f}", "yes_ask_dollars": f"{ask:.4f}"}


def go(env, m=None, start=START, rows=None, mode=sr.ON, now=NOW):
    rows = sr.read_log(env.log) if rows is None else rows
    return sr.act(m or market(), start, env.client, now, env.log, rows, mode)


def test_price_is_bid_plus_one_or_join_at_one_cent_spread():
    assert sr.price_rule(0.10, 0.13) == (0.11, False)
    assert sr.price_rule(0.10, 0.11) == (0.10, True)
    assert sr.price_rule(0.21, 0.25) is None and sr.price_rule(0.01, 0.02) is None and sr.price_rule(0.0, 0.10) is None


def test_replay_places_in_line():
    prints = [[10, 0.11, "no", 5.0], [20, 0.10, "no", 3.0], [30, 0.09, "yes", 3.0]]
    f = sr.replay(prints, 0.11, 0, 100)
    assert f["best"] == {"filled": True, "t": 10, "volume": 8.0} and f["worst"] == {"filled": True, "t": 20, "volume": 3.0}
    assert not sr.replay(prints, 0.10, 0, 15)["best"]["filled"]


def test_one_order_then_never_again(env):
    res = go(env)
    assert res["event"] == sr.ORDER_EVENT and res["twin"] and env.client.submitted[0]["mid_price"] == 0.11
    assert env.client.submitted[0]["size_usd"] == 1.0
    assert go(env) is None and len(env.client.submitted) == 1


@pytest.mark.parametrize("setup,reason", [
    (dict(m=market(0.30, 0.34)), "mid_outside_3c_20c"), (dict(m=market(floor=1.5)), "not_a_scorer_1plus"),
    (dict(start=None), "no_start_time"), (dict(start=START + 3600), "too_early"), (dict(start=START - 3600), "missed_post_window")])
def test_skips_are_logged_with_a_reason(env, setup, reason):
    assert go(env, **setup)["reason"] == reason and not env.client.submitted


def test_retry_reason_logs_once_and_does_not_close_the_contract(env):
    assert go(env, start=START + 3600)["reason"] == "too_early"
    assert go(env, start=START + 3600) is None
    assert go(env)["event"] == sr.ORDER_EVENT


def test_production_host_and_kill_switch_and_other_stream_refuse(env, monkeypatch):
    env.client = FakeClient(existing=1)
    assert go(env)["reason"] == "other_order_on_contract"
    monkeypatch.setattr(sr.ksw, "halt_reason", lambda band_name=None: "halted")
    assert go(env, market(ticker=TICKER + "B"))["reason"] == "kill_switch_halted"
    monkeypatch.setattr(sr, "demo_host_ok", lambda: False)
    assert go(env, market(ticker=TICKER + "C"))["reason"] == "production_host_refused"
    assert not env.client.submitted


def test_cancel_before_start_and_orphan_after_restart(env):
    go(env)
    assert sr.cancel_pass(env.client, env.log, sr.read_log(env.log), NOW) == []
    late = datetime.fromtimestamp(START - sr.CANCEL_FROM_S + 1, timezone.utc)
    assert sr.cancel_pass(env.client, env.log, sr.read_log(env.log), late)[0]["ok"]
    assert env.client.cancelled == [("oid-1", TICKER)] and sr.open_orders(sr.read_log(env.log)) == []
    # died between submit and log: only the intent is on disk
    other = TICKER + "Z"
    cid = sr.client_order_id(other)
    sr.append({"event": sr.INTENT_EVENT, "ticker": other, "client_order_id": cid, "mode": sr.ON}, env.log, NOW)
    env.client = FakeClient(resting=[{"client_order_id": cid, "order_id": "orph"}, {"client_order_id": "theirs", "order_id": "x"}])
    sr.cancel_pass(env.client, env.log, sr.read_log(env.log), NOW)
    assert env.client.cancelled == [("orph", other)]


def test_caps(env, monkeypatch):
    monkeypatch.setattr(sr, "EVENT_CAP_USD", 1.0)
    go(env)
    assert go(env, market(ticker=TICKER + "B"))["reason"] == "demo_book_event_cap"


def test_twin_scores_the_real_prints_once(env):
    go(env)

    class Public:
        def get(self, path, params=None):
            if path.startswith("/markets/KX"):
                return {"market": {"settlement_value_dollars": "1.0000"}}
            if path == "/markets/trades":
                return {"trades": [{"created_time": sr.iso(NOW + timedelta(hours=1)), "yes_price_dollars": "0.1100",
                                    "taker_side": "no", "count_fp": "4.00"}]}
            return {}

    after = datetime.fromtimestamp(START + 4 * 3600, timezone.utc)
    assert sr.twin_pass(Public(), env.log, after)["written"] == 1
    t = sr.read_log(sr.twin_log_path(env.log))[0]
    assert t["best_filled"] and not t["worst_filled"] and t["net_if_filled"] == pytest.approx(0.89)
    assert sr.twin_pass(Public(), env.log, after)["written"] == 0


def test_dry_run_on_a_saved_list_accounts_for_every_contract(env, tmp_path, capsys):
    saved = tmp_path / "m.json"
    saved.write_text(json.dumps({"markets": [market(), market(0.5, 0.6, TICKER + "B")], "starts": {"KXNHL|26DEC23AAABBB": START}}))
    run.main(["--dry", "--markets", str(saved), "--log", str(env.log), "--now", NOW.isoformat()], client=env.client, public=object())
    out = json.loads(capsys.readouterr().out)
    assert out["every_contract_accounted"] and out["contracts"] == 2 and not env.client.submitted
    assert [r["event"] for r in sr.read_log(env.log)] == [sr.WOULD_EVENT, sr.SKIP_EVENT]


def test_switch_off_places_nothing_and_cancels(env, monkeypatch, capsys):
    go(env)
    monkeypatch.setattr(sr, "switch_on", lambda: False)
    public = SimpleNamespace(get=lambda *a, **k: {})
    run.main(["--log", str(env.log), "--now", NOW.isoformat()], client=env.client, public=public)
    assert json.loads(capsys.readouterr().out)["cancelled"] == 1 and len(env.client.submitted) == 1


def test_the_order_carries_a_venue_side_expiry_before_the_start(env):
    go(env)
    assert env.client.submitted[0]["expiration_time"] == int(START - sr.CANCEL_LEAD_S)


def test_a_kill_switch_halt_cancels_the_resting_bid_in_one_run(env, monkeypatch, capsys):
    go(env)
    monkeypatch.setattr(sr, "switch_on", lambda: True)
    monkeypatch.setattr(sr.ksw, "halt_reason", lambda band_name=None: "halted")
    public = SimpleNamespace(get=lambda *a, **k: {})
    run.main(["--log", str(env.log), "--now", NOW.isoformat()], client=env.client, public=public)
    assert env.client.cancelled == [("oid-1", TICKER)] and len(env.client.submitted) == 1
    cancels = [r for r in sr.read_log(env.log) if r["event"] == sr.CANCEL_EVENT]
    assert cancels[0]["reason"] == "kill_switch_halted"


def test_a_cancel_the_venue_refuses_for_an_expired_order_is_closed(env):
    go(env)
    env.client.get_order = lambda oid: (True, {"order": {"status": "canceled", "fill_count_fp": "0"}})
    env.client.cancel_order = lambda oid, market_ticker=None: (False, {"error": "HTTP 400"})
    late = datetime.fromtimestamp(START - 60, timezone.utc)
    assert sr.cancel_pass(env.client, env.log, sr.read_log(env.log), late)[0]["gone"]
    assert sr.open_orders(sr.read_log(env.log)) == []


def test_installer_line_matches_its_own_key():
    lines = inst.wanted_lines(inst.CRON_CONF.read_text(), inst.aci._rr().load())
    assert [k for k, _ in lines] == [inst.OWN_KEY]


def test_a_withheld_permit_places_nothing(env, monkeypatch):
    monkeypatch.setattr(sr.opm, "check", lambda stream, order, now: (False, "no_named_test") if stream == "scorer_rest" else (True, ""))
    res = go(env)
    assert res["reason"] == "permit_none" and res["permit_reason"] == "no_named_test" and not env.client.submitted
