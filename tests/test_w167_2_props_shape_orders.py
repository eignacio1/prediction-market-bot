"""W167.2 (H-PROPS-SHAPE-1): shape-priced prop demo orders. Fake venue; proof the sealed readers never see this stream."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from prediction_market_bot.c5_execution.placement import fill_join as fj
from prediction_market_bot.decision_trees import props_shape_orders as pso
import run_props_shape_orders as run

NOW = datetime(2026, 12, 21, 18, 0, tzinfo=timezone.utc)
FAMS = frozenset({("nfl", "REC")})


class FakeClient:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id="oid-%d" % len(self.calls), error=None)


def row(ticker="KXNFLREC-26DEC21AAABBB-P1-5", p=0.70, mid=0.50, band="T2", route="routed", status="ok", stat="REC", sport="nfl"):
    return {"ts": (NOW - timedelta(minutes=5)).isoformat(), "sport": sport, "ticker": ticker, "event": "EV1", "band": band,
            "market_type": "NFL_PLAYER_REC", "leg": {"kind": "player", "stat": stat, "line": 5}, "yes_bid": mid - 0.01,
            "yes_ask": mid + 0.01, "prop_shape": "engine_rung", "prop_shape_route": route, "prop_shape_p": p,
            "prop_shape_status": status, "prop_shape_evidence": "x"}


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(pso, "demo_host_ok", lambda: True)
    monkeypatch.setattr(pso.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(pso.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(pso.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(pso.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(pso.pol, "refusal_context", lambda c, p: {})
    monkeypatch.setattr(pso.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    return SimpleNamespace(root=tmp_path, log=tmp_path / "props_shape_orders" / "orders.jsonl", client=FakeClient())


def go(env, r, **kw):
    kw.setdefault("fams", FAMS)
    kw.setdefault("excluded", frozenset())
    return pso.act(r, env.client, now=NOW, log=env.log, **kw)


def test_order_is_tagged_and_the_sealed_readers_do_not_move(env):
    exec4, nbaprops = env.root / "arm_orders" / "orders.jsonl", env.root / "props_arm_orders" / "orders.jsonl"
    for p in (exec4, nbaprops):
        p.parent.mkdir()
        p.write_text(json.dumps({"event": "arm_order", "ok": True, "order_id": "theirs", "ts": "2026-12-21T17:00:00Z"}) + "\n")
    before = (fj.load_placed(exec4)[0], nbaprops.read_bytes())
    res = go(env, row())
    assert res["event"] == pso.ORDER_EVENT and res["side"] == "yes" and len(env.client.calls) == 1
    lines = [json.loads(x) for x in env.log.read_text().splitlines()]
    assert lines and all(x["source"] == "props_shape_v1" and x["book"] == pso.BOOK for x in lines)
    assert (fj.load_placed(exec4)[0], nbaprops.read_bytes()) == before and len(before[0]) == 1


def test_the_stream_log_is_not_a_log_a_frozen_test_reads():
    import exec_fills_export as ex
    import props_arm_orders_read as pr
    mine = pso.order_log_path()
    assert mine.parts[-2:] == ("props_shape_orders", "orders.jsonl")
    assert ex.LOG.parts[-2] == "arm_orders" and pr.LOG.parts[-2] == "props_arm_orders"


def test_nbaprops_cells_are_left_out(env):
    cells = pso.kept_cells()
    assert cells
    sport, stat, band = sorted(cells)[0]
    r = row(sport=sport, stat=stat.upper(), band=band)
    res = go(env, r, fams=frozenset({(sport, stat.upper())}), excluded=cells)
    assert res["event"] == pso.SKIP_EVENT and env.client.calls == []


@pytest.mark.parametrize("kw,reason", [(dict(route="provisional"), "route_not_routed"), (dict(stat="RSHYDS"), "family_not_enabled"),
                                       (dict(status="fallback:nb:player_not_in_draws"), "routed_shape_not_applied"),
                                       (dict(band=None), "outside_band"), (dict(p=None), "shape_unpriced")])
def test_skips(env, kw, reason):
    assert go(env, row(**kw))["reason"] == reason and env.client.calls == []


def test_price_plus_fee_must_be_cleared_and_one_order_per_ticker(env):
    assert go(env, row(p=0.505))["reason"] == "shape_below_price_plus_fee"
    assert go(env, row())["event"] == pso.ORDER_EVENT
    assert go(env, row())["reason"] == "already_ordered"


def test_empty_switch_is_off(env, monkeypatch, capsys):
    monkeypatch.setattr(pso.pol, "switch_value", lambda n: "")
    assert pso.families() == frozenset() and go(env, row(), fams=None) is None
    assert run.main(["--log", str(env.log)]) == 0
    assert json.loads(capsys.readouterr().out)["mode"] == "off"
    assert env.client.calls == []
