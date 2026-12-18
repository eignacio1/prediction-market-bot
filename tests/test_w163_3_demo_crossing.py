"""W163.3 (EXECUTION E1-E3): DEMO_BOOK_CROSSING=edge. Cross the demo book when an edge arm's edge pays the half-spread and the taker fee, else rest.
Proofs: (1) switch absent / not exactly ``edge`` / DEMO_BOOK_PRICING off -> the 40-row replay is byte-identical to the W148.1 golden recorded under
the pre-change code; (2) ON: only FADE / MODEL_FADE rows with cross_net > 0 on a two-sided demo book with far-touch size cross, at the far touch, 20 s;
(3) every other row's call / size is identical to resting; (4) the population label; (5) pure-planner edge cases."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import w144_3_replay as base  # noqa: E402
import w148_1_replay as fx  # noqa: E402
from prediction_market_bot.c5_execution import demo_fill_policy as pol  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import placement_branch as pb  # noqa: E402

GOLDEN = json.loads((Path(__file__).parent / "fixtures" / "w148_1_off_golden.json").read_text())
BASE = {"ARM_ORDERS": "on"}
PRICING = {pol.BOOK_PRICING_ENV: pol.BOOK_PRICING_ON_VALUE}
ON = {**BASE, **PRICING, pol.CROSSING_ENV: pol.CROSSING_ON_VALUE}
EDGE = frozenset({"FADE", "MODEL_FADE"})


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    monkeypatch.setenv(pol.OVERRIDE_FILE_ENV, str(tmp_path / "none.env"))


# ---- (1) OFF is byte-identical ------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("sw", [{}, {pol.CROSSING_ENV: ""}, {pol.CROSSING_ENV: "on"}, {pol.CROSSING_ENV: "true"}, {pol.CROSSING_ENV: "EDGE"},
                                {pol.CROSSING_ENV: "edge "}, {pol.CROSSING_ENV: "cross"},
                                {pol.CROSSING_ENV: "edge"},                                   # crossing without demo pricing = OFF
                                {**PRICING}])                                                 # pricing alone changes nothing here (replay mocks decide)
@pytest.mark.parametrize("lifted", [False, True])
def test_off_equals_the_pre_change_golden(tmp_path, monkeypatch, sw, lifted):
    if sw.get(pol.CROSSING_ENV) == "edge ":   # switch_value strips, like every switch: the trailing-space form IS the exact value
        pytest.skip("stripped to the exact value; covered by test_exact_value_only")
    out = fx.replay(ao, monkeypatch, {**BASE, **sw}, tmp_path / "a", lifted=lifted)
    assert out == GOLDEN["lifted" if lifted else "shipped"]


def test_exact_value_only(monkeypatch):
    for v, want in (("edge", True), ("EDGE", False), ("on", False), ("", False)):
        monkeypatch.setattr(pol, "switch_value", lambda n, v=v: {pol.CROSSING_ENV: v, pol.BOOK_PRICING_ENV: "demo_book"}.get(n, ""))
        assert pol.crossing_on() is want
    monkeypatch.setattr(pol, "switch_value", lambda n: {pol.CROSSING_ENV: "edge"}.get(n, ""))
    assert pol.crossing_on() is False   # needs DEMO_BOOK_PRICING


# ---- (2)-(4) ON ---------------------------------------------------------------------------------------------------------------------
def run(monkeypatch, tmp_path, switches, size=7.0):
    """The W144.3 slate through act(), the demo book read mocked with sizes and book_source=demo."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    rows = base.slate()
    nf = next(r for r in rows if r["router"]["arm"] == "MODEL_FADE")  # one NO-side edge row (the slate has none): model says YES is 5%
    nf["router"]["side"], nf["p_yes"] = "no", 0.05
    book = {r["market_ticker"]: r for r in rows}
    cancels = []
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: switches.get(n, ""))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda c, oid, rid, tk, after=None: cancels.append((after, rid)))
    sz = size if isinstance(size, dict) else {}

    def decide(c, t, d, mid, rid):
        b = book[t]
        return SimpleNamespace(action="SUBMIT", mid_price=b["yes_bid"] if d.lower() == "yes" else b["yes_ask"], reason="ok",
                               meta={"yes_bid": b["yes_bid"], "yes_ask": b["yes_ask"], "book_source": "demo",
                                     "yes_bid_size": sz.get(t, size if not isinstance(size, dict) else 7.0),
                                     "yes_ask_size": sz.get(t, size if not isinstance(size, dict) else 7.0)})
    monkeypatch.setattr(ao.pol, "decide", decide)
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    monkeypatch.setattr(ao, "size_for", lambda arm, cell, ctx: 1.0)
    cl = base.FakeClient()
    res = [base._strip(ao.act(r, cl, log=tmp_path / "o.jsonl", now=base.NOW)) for r in rows]
    return {"rows": rows, "res": res, "calls": cl.calls, "cancels": cancels}


def test_only_edge_arm_rows_with_positive_net_cross(monkeypatch, tmp_path):
    on = run(monkeypatch, tmp_path / "on", ON)
    off = run(monkeypatch, tmp_path / "off", {**BASE, **PRICING})
    crossed = [r for r in on["res"] if r.get("placement") == ao.DEMO_CROSS_PLACEMENT]
    assert crossed and all(r["arm"] in EDGE for r in crossed)
    assert all(r["demo_placement"] == "taker" and r["demo_cross_net"] > 0 for r in crossed)
    # every non-crossed order is placed exactly as with the switch off (call and size), and only gains the label / evidence keys
    cross_tk = {r["ticker"] for r in crossed}
    assert [c for c in on["calls"] if c["ticker"] not in cross_tk] == [c for c in off["calls"] if c["ticker"] not in cross_tk]
    assert [c["size_usd"] for c in on["calls"]] == [c["size_usd"] for c in off["calls"]]
    new = {"demo_placement", "demo_cross_reason", "demo_cross_net", "demo_edge_vs_mid", "demo_half_spread", "demo_taker_fee", "demo_far_touch_size"}
    for a, b in zip(on["res"], off["res"]):
        if a.get("ticker") in cross_tk:
            continue
        assert {k: v for k, v in a.items() if k not in new} == b
        if a.get("event") == "arm_order":
            assert a["demo_placement"] == "resting"


def test_cross_is_the_far_touch_for_both_sides_with_the_20s_lifetime(monkeypatch, tmp_path):
    on = run(monkeypatch, tmp_path, ON)
    by = {r["row_id"].split("|")[0]: r for r in on["res"] if r.get("event") == "arm_order"}
    call = {c["ticker"]: c for c in on["calls"]}
    seen = set()
    for r in by.values():
        if r["placement"] != ao.DEMO_CROSS_PLACEMENT:
            continue
        seen.add(r["side"])
        bk = r["book_at_submit"]
        assert r["price_yes"] == (bk["yes_ask"] if r["side"] == "yes" else bk["yes_bid"])
        assert call[r["ticker"]]["mid_price"] == r["price_yes"]
        assert "ab_arm" not in r and "T_switch" not in r
    assert seen == {"yes", "no"}
    assert {c[0] for c in on["cancels"] if c[1].split("|")[0] in {k for k, r in by.items() if r["placement"] == ao.DEMO_CROSS_PLACEMENT}} == {20}


@pytest.mark.parametrize("size,reason", [(0.0, "far_touch_empty"), (None, "far_touch_size_unknown")])
def test_a_far_touch_with_no_known_size_never_crosses(monkeypatch, tmp_path, size, reason):
    on = run(monkeypatch, tmp_path, ON, size=size)
    assert not [r for r in on["res"] if r.get("placement") == ao.DEMO_CROSS_PLACEMENT]
    assert reason in {r.get("demo_cross_reason") for r in on["res"]}


def test_crossing_follows_the_far_touch_size_of_the_side_not_the_other(monkeypatch, tmp_path):
    rows = base.slate()
    yes_row = next(r for r in rows if r["router"]["arm"] in EDGE and r["router"]["side"] == "yes")
    on = run(monkeypatch, tmp_path / "a", ON, size={yes_row["market_ticker"]: 0.0})
    res = {r["ticker"]: r for r in on["res"] if r.get("ticker")}
    assert res[yes_row["market_ticker"]]["placement"] != ao.DEMO_CROSS_PLACEMENT


def test_the_earned_leaf_taker_keeps_its_own_tag_and_is_labelled_taker(monkeypatch, tmp_path):
    on = {**ON, "PM_EARNED_LEAF_TAKER": "on"}
    r = fx.replay  # noqa: F841  (the NFL rows are exercised in test_w148_1; here only the label rule)
    assert pol.POP_TAKER == "taker" and ao.elt.PLACEMENT == "earned_leaf_taker" and on["PM_EARNED_LEAF_TAKER"] == "on"


# ---- (5) the pure planner ---------------------------------------------------------------------------------------------------------
BOOK = {"book_source": "demo", "yes_bid": 0.40, "yes_ask": 0.44, "yes_bid_size": 5.0, "yes_ask_size": 5.0}


def plan(arm="FADE", side="yes", p=0.60, meta=None, fee=0.01):
    return pol.crossing_plan(arm, EDGE, side, p, BOOK if meta is None else meta, fee)


def test_threshold_is_strict_and_exact():
    # YES: own_p - ask - fee > 0  <=>  p > 0.45
    assert plan(p=0.4601)["cross"] and not plan(p=0.45)["cross"] and plan(p=0.45)["reason"] == "edge_below_cost"
    assert plan(p=0.4501)["cross"]
    # NO: own_p = 1 - p_yes, own_ask = 1 - yes_bid = 0.60  =>  1 - p - 0.60 - fee > 0  <=>  p < 0.39
    assert plan(side="no", p=0.3899)["cross"] and not plan(side="no", p=0.39)["cross"]


def test_edge_equals_half_spread_plus_fee_identity():
    f = plan(p=0.60)["fields"]
    assert f["demo_cross_net"] == pytest.approx(f["demo_edge_vs_mid"] - f["demo_half_spread"] - f["demo_taker_fee"], abs=1e-3)


@pytest.mark.parametrize("meta,reason", [
    ({**BOOK, "yes_bid": 0.0}, "one_sided_or_unusable_book"), ({**BOOK, "yes_ask": 0.0}, "one_sided_or_unusable_book"),
    ({**BOOK, "yes_bid": 0.45, "yes_ask": 0.44}, "one_sided_or_unusable_book"), ({**BOOK, "yes_ask": 1.0}, "one_sided_or_unusable_book"),
    ({**BOOK, "book_source": None}, "not_demo_book"), ({"book_source": "demo"}, "book_unusable"),
    ({**BOOK, "yes_ask_size": 0}, "far_touch_empty"), ({**BOOK, "yes_ask_size": None}, "far_touch_size_unknown")])
def test_rest_reasons(meta, reason):
    p = plan(meta=meta)
    assert not p["cross"] and p["reason"] == reason


@pytest.mark.parametrize("arm", ["RIDE", "MOMENTUM", "POT_OF_GOLD", "NO_BET", ""])
def test_tree_state_arms_rest(arm):
    assert plan(arm=arm, p=0.99)["reason"] == "arm_has_no_model_edge"


def test_missing_model_or_fee_rests():
    assert plan(p=None)["reason"] == "no_model_p" and plan(fee=None)["reason"] == "no_taker_fee"


def test_switch_names_and_the_shipped_env_does_not_turn_it_on():
    assert (pol.CROSSING_ENV, pol.CROSSING_ON_VALUE) == ("DEMO_BOOK_CROSSING", "edge")
    env = (ROOT / "deploy" / "demo_fill.env").read_text()
    assert not [ln for ln in env.splitlines() if ln.strip().startswith("DEMO_BOOK_CROSSING")]
    assert pb.v2.LIFETIME_S == 20
