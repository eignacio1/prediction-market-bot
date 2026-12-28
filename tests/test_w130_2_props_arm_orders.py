"""W130.2 (EXP-NBAPROPS-002): kept-leaf demo orders for NBA props. Fake venue: fill, partial fill, reject, void (player sits)."""
import json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from prediction_market_bot.c5_execution.placement import join as pj
from prediction_market_bot.decision_trees import props_arm_orders as pao

NOW = datetime(2026, 12, 1, 23, 30, tzinfo=timezone.utc)
LEAF = "NBA|NBA_PLAYER_POINTS|T3|4|na"


class FakeClient:
    def __init__(self, ok=True):
        self.calls, self.ok = [], ok

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=self.ok, order_id="oid-%d" % len(self.calls) if self.ok else None,
                               error=None if self.ok else "insufficient_balance")


def row(ticker="KXNBAPTS-26DEC01AAABBB-P1-20", mid=0.70, leaf=LEAF, arm="RIDE", side="yes", kept=("zone_defence@player=soft->RIDE",),
        applied=True, conflict=False, start="2026-12-02T00:15:00+00:00"):
    rec = {"arm": arm, "branch": arm, "side": side, "leaf_id": leaf, "prop_split_kept": list(kept), "prop_split_earned": [],
           "prop_split_applied": applied, "prop_split_conflict": conflict, "reason": "x"}
    return {"run_id": "r1", "market_ticker": ticker, "event_ticker": "KXNBAPTS-26DEC01AAABBB", "sport": "NBA",
            "market_type": "NBA_PLAYER_POINTS", "band": "T3", "mid": mid, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01,
            "horizon_hours_to_start": 0.75, "start_time_utc": start, "router_candidates": {"nba_props": rec}}


@pytest.fixture
def env(tmp_path, monkeypatch):
    sw = {"PROPS_ARM_ORDERS": "on"}
    monkeypatch.setattr(pao.pol, "switch_value", lambda n: sw.get(n, ""))
    monkeypatch.setattr(pao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(pao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(pao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(pao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(pao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(pao.pol, "refusal_context", lambda c, p: {})
    monkeypatch.setattr(pao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    return SimpleNamespace(log=tmp_path / "o.jsonl", client=FakeClient(), sw=sw)


def go(env, r, now=NOW):
    return pao.act(r, env.client, now=now, log=env.log)


def lines(env):
    return [json.loads(x) for x in env.log.read_text().splitlines()]


def test_the_candidate_map_has_14_kept_entries():
    kept, sha = pao.kept_entries()
    assert len(kept) == 14 and sum(1 for a in kept.values() if a == "FADE") == 2 and len(sha) == 64


def test_fill_places_flat_one_dollar_demo_order_with_kelly_zero(env):
    r = go(env, row())
    assert r["event"] == pao.ORDER_EVENT and r["ok"] and r["stake_usd"] == 1.0 and r["kelly_fraction"] == 0
    c = env.client.calls[0]
    assert c["side"] == "yes" and c["size_usd"] == 1.0 and c["band"] == pao.KILL_BAND
    assert r["leaf_id"] == LEAF and r["order_key"].startswith(LEAF) and r["prereg"] == "EXP-NBAPROPS-002"


def test_fade_leaf_backs_the_other_side(env):
    lf = "NBA|NBA_PLAYER_THREES|T2|2|na"
    r = go(env, row(ticker="KXNBA3PT-26DEC01AAABBB-P1-3", leaf=lf, arm="FADE", side="no", mid=0.70,
                    kept=("rest@player=normal->FADE",), start="2026-12-02T04:30:00+00:00"))
    assert r["event"] == pao.ORDER_EVENT and env.client.calls[0]["side"] == "no"


def test_reject_is_logged_and_counted_not_retried(env):
    env.client.ok = False
    r = go(env, row())
    assert r["event"] == pao.ORDER_EVENT and r["ok"] is False and r["reason"] == "submit_rejected"
    assert len(env.client.calls) == 1


def test_idempotent_per_leaf_market_day(env):
    assert go(env, row())["event"] == pao.ORDER_EVENT
    r2 = go(env, row())
    assert r2["event"] == pao.SKIP_EVENT and r2["reason"] == "already_ordered" and len(env.client.calls) == 1
    nxt = go(env, row(), now=NOW.replace(day=2, hour=0, minute=1, second=0) if False else datetime(2026, 12, 2, 23, 30, tzinfo=timezone.utc))
    assert nxt["reason"] != "already_ordered"


@pytest.mark.parametrize("kw,reason", [
    (dict(applied=False), "no_split_applied"),
    (dict(conflict=True), "conflict"),
    (dict(arm="NO_BET", side=None), "not_ride_or_fade"),
    (dict(kept=("rest@player=normal->RIDE",)), "not_a_kept_leaf"),
    (dict(leaf="NBA|NBA_PLAYER_POINTS|T3|1|na"), "not_a_kept_leaf"),
    (dict(side="no"), "side_disagrees"),
    (dict(start="2026-12-02T02:30:00+00:00"), "outside_band"),
    (dict(start="2026-12-01T23:00:00+00:00"), "tip_passed"),
])
def test_every_skip_has_its_own_counted_reason(env, kw, reason):
    r = go(env, row(**kw))
    assert r["event"] == pao.SKIP_EVENT and r["reason"] == reason and env.client.calls == []


def test_no_candidate_record_is_counted(env):
    r = row()
    r["router_candidates"] = {}
    assert go(env, r)["reason"] == "no_props_candidate"


def test_off_switch_does_nothing_and_dry_places_nothing(env):
    env.sw["PROPS_ARM_ORDERS"] = "off"
    assert go(env, row()) is None and not env.log.exists()
    env.sw["PROPS_ARM_ORDERS"] = "dry"
    r = go(env, row())
    assert r["event"] == pao.WOULD_EVENT and env.client.calls == []


def test_production_host_and_kill_switch_refuse(env, monkeypatch):
    monkeypatch.setattr(pao, "demo_host_ok", lambda: False)
    assert go(env, row())["reason"] == "production_host_refused"
    monkeypatch.setattr(pao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(pao.ksw, "halt_reason", lambda band_name=None: {"halted": True})
    assert go(env, row())["reason"] == "kill_switch_halted" and env.client.calls == []


def test_event_and_day_caps_have_their_own_reasons(env):
    assert pao.EVENT_CAP_USD == 51.0 and pao.DAY_CAP_USD == 408.0
    day = NOW.strftime("%Y-%m-%d")
    prior = [{"event": pao.ORDER_EVENT, "ok": True, "ts": day + "T10:00:00Z", "event_ticker": "EV", "stake_usd": 1.0}] * 51
    assert pao.cap_reason("EV", 1.0, day, prior) == "demo_book_event_cap"
    assert pao.cap_reason("OTHER", 1.0, day, prior) is None
    big = [{"event": pao.ORDER_EVENT, "ok": True, "ts": day + "T10:00:00Z", "event_ticker": "E%d" % (i // 40), "stake_usd": 1.0}
           for i in range(408)]
    assert pao.cap_reason("NEW", 1.0, day, big) == "demo_book_day_cap"


def test_cash_and_placement_skips_are_prefixed(env, monkeypatch):
    monkeypatch.setattr(pao.pol, "cash_skip_reason", lambda c, s: "low_balance")
    assert go(env, row())["reason"] == "cash:low_balance"
    monkeypatch.setattr(pao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(pao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SKIP", mid_price=None, reason="mid_gap", meta={}))
    assert go(env, row())["reason"] == "placement:mid_gap"


# --- settlement join: the order log feeds placement/join.records unchanged. Partial fill and void (player sits). -------------
def _orders(env):
    return [e for e in lines(env) if e["event"] == pao.ORDER_EVENT]


def _fill(oid, count, price=0.70, taker=False):
    return {"order_id": oid, "yes_price_dollars": price, "count_fp": count, "is_taker": taker, "created_time": "2026-12-01T23:31:00Z",
            "fee_cost_dollars": 0.02}


def test_join_fill_partial_and_void_known_answer(env):
    go(env, row())                                              # filled, wins
    go(env, row(ticker="KXNBAPTS-26DEC01AAABBB-P2-20"))          # partial fill, loses
    go(env, row(ticker="KXNBAPTS-26DEC01AAABBB-P3-20"))          # player sits: market finalizes with no yes/no result
    go(env, row(ticker="KXNBAPTS-26DEC01AAABBB-P4-20"))          # never filled, would have won
    orders = _orders(env)
    fills = [_fill("oid-1", 1.0), _fill("oid-2", 0.4), _fill("oid-3", 1.0)]
    res = {"KXNBAPTS-26DEC01AAABBB-P1-20": {"result": "yes"}, "KXNBAPTS-26DEC01AAABBB-P2-20": {"result": "no"},
           "KXNBAPTS-26DEC01AAABBB-P3-20": {"result": "", "status": "finalized"}, "KXNBAPTS-26DEC01AAABBB-P4-20": {"result": "yes"}}
    later = datetime.now(timezone.utc) + timedelta(days=2)    # orders carry the real clock; a fixed date went stale on 2026-12-03 (GG-2028)
    recs = {r["ticker"]: r for r in pj.records(orders, fills, res.get, None, later)}
    p1, p2, p3, p4 = (recs["KXNBAPTS-26DEC01AAABBB-P%d-20" % i] for i in (1, 2, 3, 4))
    assert (p1["filled"], p1["won"], p1["contracts"]) == (True, True, 1.0)
    assert (p2["filled"], p2["won"], p2["contracts"]) == (True, False, 0.4)       # partial counts as a fill at the filled size
    assert p3["outcome"] == "void" and p3["won"] is None                           # sits -> void, out of E2 / E3
    assert (p4["filled"], p4["won"]) == (False, True)                              # non-fill, counterfactual win
    pa = pj.per_arm(list(recs.values()))["RIDE|post_epoch_all_sides"]
    assert pa["E1_orders"] == 4 and pa["E1_fills"] == 3 and pa["n_settled_fills"] == 2 and pa["n_nonfills_resolved"] == 1
    assert pa["E3_win_rate_fills"] == 0.5 and pa["E3_win_rate_nonfills_counterfactual"] == 1.0
    assert pj.join_health(list(recs.values()))["void"] == 1


def test_read_wrapper_counts_skips_and_splits_leaves(env):
    import importlib.util, sys
    from pathlib import Path
    sys.path.insert(0, str(Path(pao.__file__).resolve().parents[3] / "scripts"))
    spec = importlib.util.spec_from_file_location("par", Path(pao.__file__).resolve().parents[3] / "scripts" / "props_arm_orders_read.py")
    par = importlib.util.module_from_spec(spec); spec.loader.exec_module(par)
    go(env, row()); go(env, row(applied=False)); go(env, row(applied=False)); go(env, row(side="no"))
    rows = lines(env)
    assert par.skip_counts(rows) == {"total": 3, "by_reason": {"no_split_applied": 2, "side_disagrees": 1}}
    orders = [e for e in rows if e["event"] == pao.ORDER_EVENT]
    recs = pj.records(orders, [_fill("oid-1", 1.0)], {row()["market_ticker"]: {"result": "yes"}}.get, None, datetime(2026, 12, 3, tzinfo=timezone.utc))
    s = par.summarise(rows, recs)
    assert s["orders_rejected"] == 0 and s["events"][pao.ORDER_EVENT] == 1
    assert list(s["per_leaf"]) == ["%s|RIDE|post_epoch_all_sides" % LEAF]


def test_install_script_is_wired_and_default_off():
    from pathlib import Path
    root = Path(pao.__file__).resolve().parents[3]
    conf = (root / "deploy" / "cron.props_arm_orders").read_text()
    assert "PROPS_ARM_ORDERS=on" in conf and "scripts/run_props_arm_orders.py" in conf
    bt = (root / "scripts" / "box_tasks.py").read_text()
    for t in ("install", "readback", "uninstall"):
        assert '"props_arm_orders_%s"' % t in bt
    assert "PROPS_ARM_ORDERS" not in (root / "deploy" / "demo_fill.env").read_text()


# ---- W147.4: D6 layer 6 - prop order rows carry the size_for record; placed stake unchanged --------------------------------

def test_order_row_carries_size_for_and_stake_is_flat(env):
    r = go(env, row())
    sf = r["size_for"]
    assert sf["arm"] == "RIDE" and sf["kelly_placed"] is False and sf["kelly_fraction_live"] == 0.0
    assert sf["context"] == "props_order_book" and r["stake_usd"] == 1.0
    assert r["size_for_would_cut"] is False and r["size_for_cut_applied"] is False


def test_skips_after_eligibility_keep_reason_and_carry_size_for(env):
    r = go(env, row(start="2026-12-02T09:30:00+00:00"))  # 10 h to tip, T3 window is 15-60 min
    assert r["event"] == pao.SKIP_EVENT and r["reason"] == "outside_band"
    assert r["size_for"]["context"] == "row_level_empty_book"
    r2 = go(env, row(applied=False))
    assert r2["reason"] == "no_split_applied" and "size_for" not in r2


def test_coverage_credits_layer6_from_props_rows(env):
    from prediction_market_bot.decision_trees.coverage import order_evidence
    go(env, row())
    l6, _ = order_evidence(lines(env))
    assert ("NBA_PLAYER_POINTS", "T3") in l6


def _same_ticker_two_leaves(env):
    go(env, row())
    return go(env, row(leaf="NBA|NBA_PLAYER_POINTS|T3|2|na", kept=("minutes_trend@player=flat->RIDE",)))  # same market, same side, other leaf: one exposure


def test_cluster_cut_is_logged_but_not_applied_when_switch_off(env):
    r = _same_ticker_two_leaves(env)
    assert r["event"] == pao.ORDER_EVENT and r["stake_usd"] == 1.0 and len(env.client.calls) == 2
    assert r["size_for_would_cut"] is True and "same_game_cluster" in r["size_for"]["binding_caps"]
    assert r["size_for_cut_applied"] is False


def test_cluster_cut_applies_only_when_switch_on(env):
    env.sw["PROPS_SIZE_FOR_CUTS"] = "on"
    r = _same_ticker_two_leaves(env)
    assert r["event"] == pao.SKIP_EVENT and r["reason"].startswith("size_zero:") and len(env.client.calls) == 1


# ---- W156.5 (B-148): prop skips carry the logged YES mid, so D6 layer 2 is credited from them -------------------------------

def test_skip_after_field_check_carries_mid_yes_and_credits_layer2(env):
    from prediction_market_bot.decision_trees.coverage import price_evidence
    r = go(env, row(mid=0.64, start="2026-12-02T09:30:00+00:00"))  # outside_band skip: no price_yes, but the market was read
    assert r["reason"] == "outside_band" and "price_yes" not in r and r["mid_yes"] == 0.64
    assert price_evidence(lines(env)) == {("NBA_PLAYER_POINTS", "T3")}


def test_rows_before_the_field_check_carry_no_price_and_credit_nothing(env):
    from prediction_market_bot.decision_trees.coverage import price_evidence
    r = go(env, row(applied=False))  # no_split_applied: ineligible, never read the market
    assert "mid_yes" not in r and price_evidence(lines(env)) == set()


def test_order_row_golden_price_fields_and_flat_stake_unchanged(env):
    r = go(env, row(mid=0.70))
    assert (r["price_yes"], r["mid_yes"], r["stake_usd"], r["side"]) == (0.70, 0.70, 1.0, "yes")
    assert env.client.calls[0]["mid_price"] == 0.70 and env.client.calls[0]["size_usd"] == 1.0


def test_d6_read_slim_loader_keeps_mid_yes():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("d6r", Path(pao.__file__).resolve().parents[3] / "scripts" / "d6_read.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    assert "mid_yes" in m.ORDER_KEYS


# ---- W156.5: props_arm_orders_read --counts (counts and prices only) ----------------------------------------------------------

def _par():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("par2", Path(pao.__file__).resolve().parents[3] / "scripts" / "props_arm_orders_read.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def test_counts_per_day_cell_taker_share_and_cancels(env, tmp_path):
    par = _par()
    go(env, row())                                   # placed oid-1, fills below
    go(env, row(ticker="KXNBAPTS-26DEC01AAABBB-P2-20"))  # placed oid-2, no fill
    go(env, row(start="2026-12-02T09:30:00+00:00", ticker="KXNBAPTS-26DEC01AAABBB-P3-20"))  # skip
    cells, orders = par.counts_from_log(env.log, "2000-01-01")
    assert set(orders) == {"oid-1", "oid-2"}
    fills = {"oid-1": [3.0, 3.0]}                    # 3 contracts, all taker
    cancels = {"oid-2": "cancel_ok"}
    rep = par.counts_report(cells, orders, cancels, fills)
    (d,) = rep["per_day_cell"]
    assert (d["placed"], d["skipped"], d["orders_filled"], d["contracts_filled"], d["taker_share"]) == (2, 1, 1, 3.0, 1.0)
    assert d["cancels"] == {"no_cancel_event": 1, "cancel_ok": 1}
    assert rep["totals"]["orders_with_taker_fill"] == 1 and "production" in rep["price_source"]


def test_page_fills_keeps_only_our_orders_and_sums_taker():
    par = _par()
    pages = [{"fills": [{"order_id": "a", "count": 2, "is_taker": True}, {"order_id": "zz", "count": 9}], "cursor": "c"},
             {"fills": [{"order_id": "a", "count_fp": "1.0", "is_taker": False}], "cursor": ""}]
    class C:
        def _get(self, path, params=None, authenticated=False):
            assert authenticated is True
            return True, pages.pop(0)
    import time as _t; real = _t.sleep; _t.sleep = lambda s: None
    try:
        got, ok = par.page_fills(C(), 0, {"a"})
    finally:
        _t.sleep = real
    assert ok and got == {"a": [3.0, 2.0]}


def test_price_source_label_is_pinned_to_the_unauthenticated_getter():
    import inspect
    from prediction_market_bot.c5_execution import demo_fill_policy as pol
    from prediction_market_bot.c5_execution.kalshi_client import KalshiMarketClient as K
    assert "get_market_book" in inspect.getsource(pol.decide)
    book = inspect.getsource(K.get_market_book)
    assert "authenticated=True" not in book and "self._get(" in book          # -> _price_discovery_url() = production (T-114)
    assert "_price_discovery_url()" in inspect.getsource(K._get)


def test_counts_task_is_allowlisted_read_only():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("bt", Path(pao.__file__).resolve().parents[3] / "scripts" / "box_tasks.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    cmd = next(v for k, v in vars(m).items() if isinstance(v, dict) and "props_arm_orders_counts_read" in v)["props_arm_orders_counts_read"]
    assert "props_arm_orders_read.py --counts" in cmd and "MemoryMax" in cmd


def test_skips_in_the_log_change_no_decision_and_are_not_held(env):
    """12-28: 139,000 skips were loaded for every eligible row, about 500 MB on a 1 GB box. Only orders decide; only orders are kept."""
    first = go(env, row())
    assert first["event"] == pao.ORDER_EVENT
    with env.log.open("a") as fh:
        for i in range(2000):
            fh.write(json.dumps({"event": pao.SKIP_EVENT, "reason": "no_split_applied", "order_key": first["order_key"], "stake_usd": 999,
                                 "event_ticker": first["event_ticker"], "ok": True, "ts": "2026-12-01T23:31:00Z"}) + "\n")
    assert [e["event"] for e in pao._read(env.log)] == [pao.ORDER_EVENT]
    assert go(env, row())["reason"] == "already_ordered"                                   # the same market is still refused
    assert go(env, row(ticker="KXNBAPTS-26DEC01AAABBB-P2-20"))["event"] == pao.ORDER_EVENT  # skips never count toward a cap
