"""W144.3 (B-142): the placement A/B by game parity, and the rest-order lifetime fix. Built OFF.
Proofs: (1) with the switch off / unarmed, a 32-row replay is byte-identical to the golden recorded under the pre-change code;
(2) with it on, the slate splits by game parity, rest orders keep today's lifetime, only crossed orders take the branch's."""
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
import w144_3_replay as fx  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import placement_branch as pb  # noqa: E402

GOLDEN = json.loads((Path(__file__).parent / "fixtures" / "w144_3_off_golden.json").read_text())
T_SWITCH = "2026-12-09T00:00:00Z"  # before fx.NOW (2026-12-09T01:00Z)
BASE = {"ARM_ORDERS": "on"}


@pytest.fixture
def look(tmp_path, monkeypatch):
    f = tmp_path / "LOOK_1.md"
    f.write_text("x")
    monkeypatch.setattr(pb.v2, "LOOK_RECORD", f)
    monkeypatch.setattr(pb, "is_on", lambda v, p=f: str(v).strip().lower() == "on" and p.exists())
    return f


# ---- (1) OFF is byte-identical to the pre-change code ----------------------------------------------------------------------------
def test_off_unset_equals_golden(tmp_path, monkeypatch):
    assert fx.replay(ao, monkeypatch, dict(BASE), tmp_path / "a") == GOLDEN


def test_off_explicit_equals_golden(tmp_path, monkeypatch):
    assert fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "off", pb.T_SWITCH_ENV: T_SWITCH}, tmp_path / "a") == GOLDEN


def test_on_without_look_equals_golden(tmp_path, monkeypatch):
    nope = tmp_path / "nope.md"
    monkeypatch.setattr(pb, "is_on", lambda v, p=nope: str(v).strip().lower() == "on" and p.exists())
    assert fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: T_SWITCH}, tmp_path / "a") == GOLDEN


def test_on_with_look_but_no_t_switch_places_as_today(tmp_path, monkeypatch, look):
    out = fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "on"}, tmp_path / "a")
    assert out["calls"] == GOLDEN["calls"] and out["cancels"] == GOLDEN["cancels"]
    assert all(r["ab_blocked"] == "t_switch_missing_or_invalid" for r in out["results"] if r.get("event") == "arm_order")
    assert all("ab_arm" not in r for r in out["results"])


def test_on_with_garbage_t_switch_places_as_today(tmp_path, monkeypatch, look):
    out = fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: "next tuesday"}, tmp_path / "a")
    assert out["calls"] == GOLDEN["calls"] and out["cancels"] == GOLDEN["cancels"]


def test_order_before_t_switch_is_not_in_the_ab(tmp_path, monkeypatch, look):
    out = fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: "2026-12-09T02:00:00Z"}, tmp_path / "a")
    assert out["calls"] == GOLDEN["calls"] and out["cancels"] == GOLDEN["cancels"]
    assert {r["ab_arm"] for r in _orders(out)} == {pb.AB_PRE_SWITCH}


# ---- (2) ON: the split on the fixture slate ---------------------------------------------------------------------------------------
@pytest.fixture
def on(tmp_path, monkeypatch, look):
    return fx.replay(ao, monkeypatch, {**BASE, pb.SWITCH_ENV: "on", pb.T_SWITCH_ENV: T_SWITCH}, tmp_path / "on")


def _orders(out):
    return [r for r in out["results"] if r.get("event") == "arm_order"]


def test_split_is_by_game_not_by_order(on):
    by_game = {}
    for r in _orders(on):
        by_game.setdefault(r["ab_game"], set()).add(r["ab_arm"])
    assert all(len(v) == 1 for v in by_game.values())  # one game, one arm (all four series of a game share it)
    arms = Counter(next(iter(v)) for v in by_game.values())
    assert set(arms) == {pb.AB_BRANCH, pb.AB_CONTROL}  # both halves exist on the slate


def test_every_order_carries_placement_ab_arm_and_t_switch(on):
    for r in _orders(on):
        assert r["placement"] and r["ab_arm"] in (pb.AB_BRANCH, pb.AB_CONTROL) and r["T_switch"] == T_SWITCH


def test_control_games_are_placed_exactly_as_today(on):
    gold = {r["row_id"]: r for r in GOLDEN["results"] if r.get("event") == "arm_order"}
    ctl = [r for r in _orders(on) if r["ab_arm"] == pb.AB_CONTROL]
    assert ctl
    for r in ctl:
        g = gold[r["row_id"]]
        assert (r["placement"], r["price_yes"], r["side"], r["stake_usd"]) == (g["placement"], g["price_yes"], g["side"], g["stake_usd"])
        assert "placement_branch" not in r and "placement_branch_counterfactual" in r  # logged for scoring, never used


def test_rest_orders_in_branch_games_keep_todays_lifetime_crossed_get_20s(on):
    cancels = {c[0]: c for c in on["cancels"]}  # [order_id, rid, ticker, cancel_after, "{}"]
    seen = Counter()
    for r in _orders(on):
        if r["ab_arm"] != pb.AB_BRANCH:
            continue
        life = cancels[r["order_id"]][3]
        if r["placement"] == "branch_cross":
            assert life == "20" and r["placement_branch"]["lifetime_s"] == 20
        else:
            assert r["placement"] == "branch_rest" and life == "None" and r["placement_branch"]["lifetime_s"] is None
        seen[r["placement"]] += 1
    assert seen["branch_cross"] and seen["branch_rest"]  # the slate exercises both; crossed orders are the only ones with 20 s


def test_only_crossed_orders_have_a_20s_cancel_anywhere(on):
    twenty = [c for c in on["cancels"] if c[3] == "20"]
    crossed = [r for r in _orders(on) if r["placement"] == "branch_cross"]
    assert len(twenty) == len(crossed) and crossed


def test_branch_rest_price_is_the_touch_as_today(on):
    gold = {r["row_id"]: r for r in GOLDEN["results"] if r.get("event") == "arm_order"}
    for r in _orders(on):
        if r["placement"] == "branch_rest":
            assert r["price_yes"] == gold[r["row_id"]]["price_yes"]


# ---- units ------------------------------------------------------------------------------------------------------------------------
def test_game_of_shares_across_series():
    assert pb.game_of("KXNBASPREAD-26DEC04PHIATL") == pb.game_of("KXNBATOTAL-26DEC04PHIATL") == "26DEC04PHIATL"
    assert pb.ab_arm("KXNBASPREAD-26DEC04PHIATL") == pb.ab_arm("KXNBAGAME-26DEC04PHIATL")


def test_parity_is_deterministic_and_roughly_even():
    games = [f"KXNBAGAME-26DEC{d:02d}{a}{b}" for d in range(1, 29) for a in ("LAL", "BOS", "NYK", "MIA", "DEN", "PHX") for b in ("GSW", "SAS")]
    c = Counter(pb.ab_arm(g) for g in games)
    assert all(pb.ab_arm(g) == pb.ab_arm(g) for g in games[:20])
    assert 0.4 < c[pb.AB_BRANCH] / len(games) < 0.6


def test_assignment_t_switch_parsing():
    now = datetime(2026, 12, 9, 1, tzinfo=timezone.utc)
    assert pb.assignment("KXNBAGAME-26DEC10LALBOS", None, now) is None
    assert pb.assignment("KXNBAGAME-26DEC10LALBOS", "garbage", now) is None
    a = pb.assignment("KXNBAGAME-26DEC10LALBOS", "2026-12-09T00:00:00+00:00", now)
    assert a["T_switch"] == "2026-12-09T00:00:00Z" and a["ab_arm"] in (pb.AB_BRANCH, pb.AB_CONTROL)
    assert pb.assignment("KXNBAGAME-26DEC10LALBOS", "2026-12-09T00:00:00Z", datetime(2026, 12, 8, 23, tzinfo=timezone.utc))["ab_arm"] == pb.AB_PRE_SWITCH


def test_rest_branch_has_no_lifetime_and_cross_has_20():
    r = pb.branch("NBA", "KXNBATOTAL-26DEC10AAABBB-210", "RIDE", "yes", 0.50, 0.54, 0.9, 5, rules={"rules": {}})
    c = pb.branch("NBA", "KXNBATOTAL-26DEC10AAABBB-210", "MODEL_FADE", "yes", 0.50, 0.54, 0.95, 5, rules={"rules": {}})
    assert r["option"] == "rest" and r["lifetime_s"] is None
    assert c["option"] == "cross" and c["lifetime_s"] == 20


def test_h_exec_4_population_cut():
    assert pb.placed_before_switch("2026-12-09T00:59:59+00:00", "2026-12-09T01:00:00Z")
    assert not pb.placed_before_switch("2026-12-09T01:00:00+00:00", "2026-12-09T01:00:00Z")  # from T_switch on: excluded
    assert pb.placed_before_switch("2026-12-12T00:00:00Z", None) and pb.placed_before_switch(None, "2026-12-09T01:00:00Z")
