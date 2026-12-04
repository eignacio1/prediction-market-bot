"""W135.3: the placement branch (rest / cross / skip) in the tree. Logged always; places only with PM_PLACEMENT_BRANCH=on AND the
H-EXEC-4 look recorded. Flag-off orders are identical to before, proven on a fixed fixture."""
import json
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import placement_branch as pb
from prediction_market_bot.decision_trees import placement_v2 as v2

S = "KXNBATOTAL-26NOV30AAABBB-210"


def test_cross_iff_edge_exceeds_fee_plus_half_spread():
    bid, ask = 0.50, 0.54
    half, fee = (ask - bid) / 2, v2.money.fee_rate(S, ask, "taker")
    mid = (bid + ask) / 2
    below = pb.branch("NBA", S, "MODEL_FADE", "yes", bid, ask, mid + half + fee - 0.002, 5, rules={"rules": {}})
    above = pb.branch("NBA", S, "MODEL_FADE", "yes", bid, ask, mid + half + fee + 0.002, 5, rules={"rules": {}})
    assert below["option"] == "rest" and below["price_yes"] == bid
    assert above["option"] == "cross" and above["price_yes"] == ask
    assert above["lifetime_s"] == 20
    assert above["cross_net"] == pytest.approx(above["edge_vs_mid"] - half - fee, abs=2e-4)


def test_no_side_mirrors():
    # NO side: own book is (1-ask, 1-bid); far touch in YES frame is yes_bid
    b = pb.branch("NBA", S, "MODEL_FADE", "no", 0.50, 0.54, 0.20, 5, rules={"rules": {}})
    assert b["option"] == "cross" and b["price_yes"] == 0.50


@pytest.mark.parametrize("arm", ["RIDE", "MOMENTUM", "POT_OF_GOLD"])
def test_tree_state_arms_never_cross(arm):
    b = pb.branch("NBA", S, arm, "yes", 0.50, 0.54, 0.99, 5, rules={"rules": {}})
    assert b["option"] == "rest"


def test_no_model_p_rests():
    assert pb.branch("NBA", S, "FADE", "yes", 0.50, 0.54, None, 5, rules={"rules": {}})["option"] == "rest"


def test_none_when_no_arm_or_side():
    assert pb.branch("NBA", S, None, None, 0.5, 0.54, 0.6) is None
    assert pb.branch("NBA", S, "NO_BET", "yes", 0.5, 0.54, 0.6) is None


@pytest.mark.parametrize("bid,ask", [(None, 0.5), (0.5, None), (0.5, 0.5), (0.6, 0.5), (0.0, 0.5), (0.5, 1.0)])
def test_bad_book_skips(bid, ask):
    assert pb.branch("NBA", S, "FADE", "yes", bid, ask, 0.6, 5, rules={"rules": {}})["option"] == "skip"


def test_measured_no_place_rule_skips_only_with_evidence():
    rule = {"rules": {"RIDE|total|1-6h|3-5c": {"option": "no_place", "n_games": 25, "reason": "measured"}}}
    thin = {"rules": {"RIDE|total|1-6h|3-5c": {"option": "no_place", "n_games": 5, "reason": "measured"}}}
    assert pb.branch("NBA", S, "RIDE", "yes", 0.50, 0.54, 0.6, 3, rules=rule)["option"] == "skip"
    assert pb.branch("NBA", S, "RIDE", "yes", 0.50, 0.54, 0.6, 3, rules=thin)["option"] == "rest"


def test_all_book_offsets_zero():
    assert all(r.offset_ticks == 0 for r in v2.BOOK_RULES.values()) and v2.DEFAULT_RULE.offset_ticks == 0


def test_switch_needs_word_on_and_look(tmp_path):
    look = tmp_path / "LOOK_1.md"
    assert not pb.is_on("on", look)
    look.write_text("x")
    assert pb.is_on("on", look) and not pb.is_on("1", look) and not pb.is_on(None, look) and not pb.is_on("", look)


def test_fields_never_raises():
    assert pb.fields({"yes_bid": "x", "yes_ask": "y"}, S, "FADE", "yes")["option"] == "error"


def test_router_row_logs_branch_with_switch_unset(monkeypatch):
    from prediction_market_bot.decision_trees import shadow_route as sr
    monkeypatch.delenv(pb.SWITCH_ENV, raising=False)
    row = {"sport": "NBA", "market_ticker": "T1", "event_ticker": "E1", "yes_bid": 0.50, "yes_ask": 0.54, "p_yes": 0.7,
           "horizon_hours_to_start": 3, "market_type": "total", "band": "T1", "mid": 0.52, "half_spread": 0.02}
    out = sr.route_row(row, "KXNBATOTAL", prev_mid=0.52)
    assert "placement_branch" in out
    assert out["placement_branch"] is None or out["placement_branch"]["option"] in ("rest", "cross", "skip")


# ---- flag-off proof on a fixed fixture -------------------------------------------------------------------------------------------
class FakeClient:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id="oid-1", error=None)


def _row(event="EV1"):
    return {**_row_base(), "event_ticker": event}


def _row_base():
    return {"run_id": "r1", "market_ticker": "T1", "event_ticker": "EV1", "sport": "NBA", "market_type": "x", "band": "T1",
            "mid": 0.52, "yes_bid": 0.50, "yes_ask": 0.54, "p_yes": 0.95, "horizon_hours_to_start": 3,
            "router": {"branch": "MODEL_FADE", "arm": "MODEL_FADE", "side": "yes", "leaf_id": "L1", "tier": "T2-6h",
                       "filters_fired": ["rest"], "reason": "leaf_arm:MODEL_FADE"}}


def _run(tmp_path, monkeypatch, sw, event="EV1"):
    tmp_path.mkdir(parents=True, exist_ok=True)
    cancels = []
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: sw.get(n))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: cancels.append((a, k)))
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(
        action="SUBMIT", mid_price=0.50, reason="ok", meta={"yes_bid": 0.50, "yes_ask": 0.54}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    monkeypatch.setattr(ao, "size_for", lambda arm, cell, ctx: 1.0)
    cl = FakeClient()
    res = ao.act(_row(event), cl, log=tmp_path / "o.jsonl")
    return res, cl.calls, cancels


def _strip(d):
    return {k: v for k, v in d.items() if k not in ("ts", "ts_utc", "timestamp", "logged_at")}


def test_flag_off_orders_identical_to_unset_and_to_on_without_look(tmp_path, monkeypatch):
    base = {"ARM_ORDERS": "on"}
    r0, c0, k0 = _run(tmp_path / "a", monkeypatch, dict(base))
    r1, c1, k1 = _run(tmp_path / "b", monkeypatch, {**base, pb.SWITCH_ENV: "off"})
    monkeypatch.setattr(pb.v2, "LOOK_RECORD", tmp_path / "no_look.md")
    monkeypatch.setattr(pb, "is_on", lambda v, p=tmp_path / "no_look.md": str(v).strip().lower() == "on" and p.exists())
    r2, c2, k2 = _run(tmp_path / "c", monkeypatch, {**base, pb.SWITCH_ENV: "on"})  # on, but no look recorded -> still OFF
    assert c0 == c1 == c2 and len(c0) == 1
    assert c0[0]["mid_price"] == 0.50 and c0[0]["side"] == "yes"
    assert "placement_branch" not in r0 and _strip(r0) == _strip(r1) == _strip(r2)
    assert r0["placement"] == "rest_touch"
    for k in (k0, k1, k2):
        assert len(k) == 1 and len(k[0][0]) == 5 and k[0][0][4] is None  # lifetime untouched: schedule_cancel gets None


def _branch_game_event():
    for i in range(50):
        e = f"KXNBATOTAL-26DEC10G{i:02d}"
        if pb.ab_arm(e) == pb.AB_BRANCH:
            return e


def test_flag_on_with_look_crosses_and_uses_20s(tmp_path, monkeypatch):
    look = tmp_path / "LOOK_1.md"
    look.write_text("x")
    monkeypatch.setattr(pb.v2, "LOOK_RECORD", look)
    monkeypatch.setattr(pb, "is_on", lambda v, p=look: str(v).strip().lower() == "on" and look.exists())
    ev = _branch_game_event()
    res, calls, cancels = _run(tmp_path / "d", monkeypatch, {"ARM_ORDERS": "on", pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: "2020-01-01T00:00:00Z"},
                               event=ev)
    assert calls[0]["mid_price"] == 0.54 and res["placement"] == "branch_cross"
    assert res["placement_branch"]["option"] == "cross" and cancels[0][0][4] == 20
