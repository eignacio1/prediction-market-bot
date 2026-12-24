"""W177.4: the paper stake rule."""
import math

from prediction_market_bot.c4_risk_engine import paper_stake as ps

GOOD = ps.Record(mean=0.075, games=39, se=0.018, judged=True)
YES2 = [{"name": "a", "side": "yes"}, {"name": "b", "side": "yes"}]


def test_ladder_w177_4():
    assert ps.size(False, GOOD, 0.5).usd == 0.0
    assert ps.size(True, None, 0.5) == ps.Paper(1.0, ps.MEASURING, "measuring: floor stake (no positive result on unseen games)")
    assert ps.size(True, ps.Record(0.05, 9, 0.01), 0.5).step == ps.MEASURING
    assert ps.size(True, ps.Record(-0.05, 90, 0.01), 0.5).step == ps.MEASURING
    assert ps.size(True, GOOD, None).usd == 0.0
    unseen = ps.Record(0.04, 200, 0.01)
    judged = ps.Record(0.04, 200, 0.01, judged=True)
    assert 1.0 <= ps.size(True, unseen, 0.5).usd <= ps.size(True, judged, 0.5).usd


def test_shrinks_and_floors_the_spread_w177_4():
    m, s = ps.shrunk(ps.Record(0.10, 20, 0.0), 0.9)  # twenty wins in a row is not certainty
    assert 0 < m < 0.04 and s > 0.01
    noisy = ps.shrunk(ps.Record(0.05, 30, 0.20), 0.5)[0]
    assert noisy < ps.shrunk(ps.Record(0.05, 3000, 0.01), 0.5)[0] < 0.05


def test_ruin_fractions_w177_4():
    for step, p in ((ps.UNSEEN, 0.01), (ps.JUDGED, 0.10)):
        assert math.isclose(0.5 ** (2 / ps.FRACTION[step] - 1), p, rel_tol=1e-9)


def test_larger_ticket_needs_judged_and_two_agreeing_w177_4():
    big = ps.Record(0.08, 2000, 0.005, judged=True)
    assert ps.size(True, big, 0.5, "yes").usd == ps.CLIP_UNQUALIFIED_USD
    assert ps.size(True, big, 0.5, "yes", YES2).usd > 5.0
    assert ps.size(True, big, 0.5, "yes", YES2 + [{"side": "no"}]).usd == 4.0
    assert ps.size(True, ps.Record(0.08, 2000, 0.005), 0.5, "yes", YES2).usd == 4.0


def test_game_and_night_limits_w177_4():
    bets = [{"ticker": f"KXNBASPREAD-26DEC24AAABBB-AAA{i}", "side": "yes", "price_yes": 0.5, "stake_usd": 4.0} for i in range(5)]
    cut = ps.apply_limits(bets)
    assert all(b["limits"] == ["game"] for b in cut) and ps._game_worst(cut) <= ps.GAME_LIMIT_USD + 1e-6
    assert bets[0]["stake_usd"] == 4.0  # input untouched
    night = ps.apply_limits(bets, game_of=lambda b: b["ticker"], night_limit=2.0)
    assert all("night" in b["limits"] for b in night) and ps._night_worst(night) <= 2.0 + 1e-6


def _order_run(tmp_path, monkeypatch, switch):
    """One routed leaf row through the real arm-order path (venue faked), with PM_PAPER_STAKE set to ``switch``."""
    from types import SimpleNamespace

    from prediction_market_bot.decision_trees import arm_orders as ao

    calls = []
    client = SimpleNamespace(submit_order=lambda **kw: (calls.append(kw), SimpleNamespace(ok=True, order_id="o", error=None))[1])
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: "on" if n == "ARM_ORDERS" else None)
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    if switch is None:
        monkeypatch.delenv(ps.SWITCH_ENV, raising=False)
    else:
        monkeypatch.setenv(ps.SWITCH_ENV, switch)
    row = {"run_id": "r1", "market_ticker": "KXNBAGAME-26DEC01AAABBB-AAA", "event_ticker": "EV1", "sport": "nba",
           "market_type": "x", "band": "T1", "mid": 0.70, "yes_bid": 0.69, "yes_ask": 0.71,
           "router": {"branch": "RIDE", "arm": "RIDE", "side": "yes", "leaf_id": "L1"}}
    out = ao.act(row, client, log=tmp_path / f"{switch}.jsonl")
    return calls, out


def test_placed_stake_is_identical_with_the_switch_on_or_off(tmp_path, monkeypatch):
    off_calls, off = _order_run(tmp_path, monkeypatch, None)
    on_calls, on = _order_run(tmp_path, monkeypatch, "on")
    # the client order id and the clock differ by run; every priced and sized field must not
    strip = lambda calls: [{k: v for k, v in c.items() if "id" not in k and "ts" not in k} for c in calls]
    assert off_calls and strip(on_calls) == strip(off_calls)
    clock = ("ts", "submit_ts_utc")
    paper = {"paper_stake_usd", "paper_stake_why", "paper_evidence_step", "paper_side", "paper_price_yes"}
    assert not paper & set(off) and paper <= set(on)
    assert {k: v for k, v in on.items() if k not in paper and k not in clock} == \
        {k: v for k, v in off.items() if k not in clock}
    assert on["paper_evidence_step"] == ps.MEASURING and on["paper_stake_usd"] == 1.0


def test_leaf_record_reads_only_the_same_arm_that_was_looked_at(tmp_path):
    import json

    from prediction_market_bot.decision_trees import row_sizing as rs

    p = tmp_path / "looks.json"
    p.write_text(json.dumps({"looks": {"L|a": {"kind": "leaf", "scored": True, "arm": "RIDE", "mean": 0.05, "lo90": 0.0171,
                                               "hi90": 0.0829, "games_with_position": 20}}}))
    r = rs.leaf_record("a", "RIDE", p)
    assert r.games == 20 and abs(r.se - 0.02) < 1e-4 and not r.judged
    assert rs.leaf_record("a", "FADE", p) is None and rs.leaf_record("b", "RIDE", p) is None
    assert rs.leaf_record("a", "RIDE", tmp_path / "missing.json") is None
