"""W167.1 (H-ENGINE-ORDERS-1): the engine order stream, and the proof that the frozen populations cannot see its rows."""
import importlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.decision_trees import engine_arm_orders as eao  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402
from prediction_market_bot.quant import leaf_map_v2_forward as lm2  # noqa: E402

NOW = datetime(2026, 12, 22, 21, 0, tzinfo=timezone.utc)
TIP = NOW + timedelta(hours=6)  # T2


class FakeClient:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id="eng-%d" % len(self.calls), error=None)


def row(ticker="KXNBASPREAD-26DEC22AAABBB-AAA4", event="KXNBASPREAD-26DEC22AAABBB", family="KXNBASPREAD", band="T2",
        tree="FADE", arm="MODEL_FADE", side="yes", known=True, tip=TIP):
    route = None if tree is None else {"tree": tree, "leaf_arm": arm, "side": side, "known": known,
                                        "leaf_id": "NBA|NBA_SPREAD|T2|3|flat", "reasons": []}
    return {"ts": "2026-12-22T20:59:00Z", "ticker": ticker, "event": event, "family": family, "sport": "NBA",
            "market_type": "NBA_SPREAD", "band": band, "game_key": "g", "row_source": "board", "yes_bid": 0.44, "yes_ask": 0.46,
            "engine_p": 0.55, "anchored_p": 0.50, "engine_route_basis": "anchored",
            "draws": {"inputs_stamp": {"tip_utc": tip.strftime("%Y-%m-%dT%H:%M:%SZ")} if tip else {}},
            "dual": {"engine": route, "serving": None}}


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setenv("DEMO_FILL_LOG", str(tmp_path / "logs" / "demo_fill.jsonl"))
    monkeypatch.setattr(eao.pol, "log_path", lambda: tmp_path / "logs" / "demo_fill.jsonl")
    monkeypatch.setattr(eao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(eao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(eao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(eao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(eao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(eao.pol, "refusal_context", lambda c, p: {})
    monkeypatch.setattr(eao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    return SimpleNamespace(tmp=tmp_path, client=FakeClient())


def go(env, r, families=frozenset({"KXNBASPREAD"}), m=eao.ON, st=None, now=NOW):
    st = st or eao.load_state(now, m, eao.order_log_path(), eao.other_stream_logs())
    return eao.act(r, env.client, st, now, families)


def test_default_family_list_is_empty_and_places_nothing(env, monkeypatch):
    monkeypatch.setattr(eao.pol, "switch_value", lambda n: "")
    assert eao.enabled_families() == frozenset()
    assert go(env, row(), families=eao.enabled_families()) is None
    assert env.client.calls == [] and not eao.order_log_path().exists()


def test_engine_route_places_one_flat_demo_order_tagged_engine_v1(env):
    r = go(env, row())
    assert r["event"] == "arm_order" and r["ok"] and r["source"] == "engine_v1"
    assert r["arm"] == "MODEL_FADE" and r["stake_usd"] == 1.0 and r["kelly_fraction"] == 0
    assert env.client.calls[0]["side"] == "yes" and env.client.calls[0]["band"] == eao.KILL_BAND
    line = json.loads(eao.order_log_path().read_text())
    assert line["book"] == "ENGINE_ARM_ORDERS" and line["source"] == "engine_v1"
    assert go(env, row())["reason"] == "already_ordered" and len(env.client.calls) == 1


@pytest.mark.parametrize("kw,reason", [
    (dict(tree=None), "no_engine_route"), (dict(tree="NO_BET", arm="NO_BET", side=None), "engine_no_bet"),
    (dict(known=False), "unknown_leaf"), (dict(arm="RIDE", tree="RIDE", side="yes"), "side_disagrees"), (dict(tip=None), "no_tip_time"),
    (dict(tip=NOW - timedelta(minutes=1)), "tip_passed"), (dict(band="T1"), "outside_band"),
])
def test_every_skip_is_a_logged_reason(env, kw, reason):
    r = go(env, row(**kw))
    assert r["event"] == "arm_skip" and r["reason"] == reason and env.client.calls == []
    assert json.loads(eao.order_log_path().read_text())["reason"] == reason


def test_family_not_listed_is_counted_but_not_written(env):
    assert go(env, row(), families=frozenset({"KXNFLSPREAD"}))["reason"] == "family_not_enabled"
    assert not eao.order_log_path().exists()


def test_market_already_ordered_by_another_demo_stream_is_skipped(env):
    arm_log = eao.other_stream_logs()[0]
    arm_log.parent.mkdir(parents=True)
    arm_log.write_text(json.dumps({"event": "arm_order", "ok": True, "ts": "2026-12-22T10:00:00Z", "ticker": row()["ticker"]}) + "\n")
    before = arm_log.read_text()
    assert go(env, row())["reason"] == "other_stream_on_market"
    assert env.client.calls == [] and arm_log.read_text() == before


def test_dry_run_logs_would_order_and_places_none(env):
    r = go(env, row(), m=eao.DRY)
    assert r["event"] == "arm_would_order" and env.client.calls == []


def test_cash_reserve_for_the_sealed_streams(env, monkeypatch):
    seen = []
    monkeypatch.setattr(eao.pol, "cash_skip_reason", lambda c, s: seen.append(s) or "insufficient_demo_cash")
    assert go(env, row())["reason"] == "cash_reserved_for_sealed_streams"
    assert seen == [eao.FLAT_STAKE_USD + eao.CASH_RESERVE_USD] and env.client.calls == []


# ---------------------------------------------------------------- frozen populations: same counts with and without engine_v1
def _engine_lines(env):
    """Real rows written by act(): one accepted order and one skip."""
    st = eao.load_state(NOW, eao.ON, eao.order_log_path(), eao.other_stream_logs())
    go(env, row(), st=st)
    go(env, row(ticker="KXNBASPREAD-26DEC22AAABBB-AAA7", tip=None), st=st)
    return [json.loads(x) for x in eao.order_log_path().read_text().splitlines()]


def _arm_fixture(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    base = {"event": "arm_order", "ok": True, "arm": "MODEL_FADE", "side": "yes", "book": "ARM_ORDERS", "mode": "on", "stake_usd": 1.0,
            "price_yes": 0.5, "entry_price": 0.5, "market_type": "NBA_SPREAD", "sport": "NBA", "book_at_submit": {"book_source": "demo"}}
    path.write_text("".join(json.dumps({**base, "order_id": "a%d" % i, "ticker": "T%d" % i, "ts": "2026-12-21T2%d:00:00Z" % i}) + "\n"
                            for i in range(3)))


def test_h_exec_4_5_and_demo_book_funnel_counts_ignore_the_engine_log(env):
    arm_log, props_log = eao.other_stream_logs()
    _arm_fixture(arm_log)
    dbf = importlib.import_module("demo_book_funnel_read")
    logs = {"game_arms": arm_log, "props": props_log}

    def counts():
        return len(fj.load_placed(arm_log)[0]), len(ar.load_ab_fields(arm_log)), dict(dbf.scan(logs, None)[3])

    without = counts()
    assert _engine_lines(env) and eao.order_log_path().exists()
    assert counts() == without == (3, 3, {"game_arms": 3})
    # the frozen readers name their log by path; none of those paths is the engine log
    engine_rel = Path("logs/engine_arm_orders/orders.jsonl")
    for mod in ("exec_fills_export", "ab_read"):
        assert importlib.import_module(mod).LOG.relative_to(REPO) == Path("logs/arm_orders/orders.jsonl") != engine_rel
    assert engine_rel not in [p.relative_to(REPO) for p in dbf.LOGS.values()]


def test_h_pooled_1_and_leaf_map_forward_drop_every_engine_row_even_if_fed_one(env):
    pl = importlib.import_module("pooled_1_look")
    shadow = {"sport": "NBA", "market_type": "NBA_SPREAD", "market_ticker": "M1", "run_id": "r1", "event_ticker": "E1", "band": "T2",
              "start_time_utc": "2026-12-23T03:00:00Z", "ts_utc": "2026-12-22T21:00:00Z", "yes_bid": 0.44, "yes_ask": 0.46,
              "mid": 0.45, "p_yes": 0.55, "y": 1.0}
    engine = _engine_lines(env)

    def pooled(rows):
        p = pl.Pool(with_outcome=False)
        for r in rows:
            p.add(r)
        return p.counts()["rows"].get("rows_kept", 0), p.counts()["games_with_position"]

    assert pooled([shadow]) == pooled([shadow] + engine) == (1, 1)
    assert len(lmf.forward_rows([shadow])) == len(lmf.forward_rows([shadow] + engine))
    assert not any(lm2.is_forward(e) and lmf.slim(e) for e in engine)


def test_install_appends_only_its_line_when_budget_green_and_refuses_when_red(monkeypatch):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import engine_arm_orders_install as ins

    tab = {"v": "0 1 * * * true\n"}
    read, write = lambda: tab["v"], lambda s: tab.update(v=s)
    monkeypatch.setattr(ins.aci, "_budget", lambda live_fn: {"budget": "x"})
    monkeypatch.setattr(ins.aci, "gate", lambda ev, keys: (["red item"], []))
    assert ins.install(read=read, write=write, backup=lambda c: "b") == 0 and tab["v"] == "0 1 * * * true\n"
    monkeypatch.setattr(ins.aci, "gate", lambda ev, keys: ([], []))
    assert ins.install(read=read, write=write, backup=lambda c: "b") == 0
    assert "0 1 * * * true" in tab["v"] and tab["v"].count("scripts/run_engine_arm_orders.py") == 1
    assert ins.uninstall(read=read, write=write, backup=lambda c: "b") == 0 and tab["v"] == "0 1 * * * true\n"


# ---------------------------------------------------------------- look scorer
def _scorer_inputs(n_games, won=lambda i: i % 4 != 0, pending=()):
    start = datetime(2026, 12, 23, 0, 0, tzinfo=timezone.utc)
    rows, recs = [], []
    for i in range(n_games):
        oid = "o%d" % i
        rows.append({"source": "engine_v1", "event": "arm_order", "ok": True, "order_id": oid, "arm": "MOMENTUM",
                     "family": "KXNBATOTAL", "ticker": "KXNBATOTAL-G%03d-220" % i, "hours_to_start_at_order": 1.0,
                     "ts": (start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M:%SZ")})
        recs.append({"order_id": oid, "filled": True, "won": won(i), "outcome": "pending" if i in pending else "resolved",
                     "fill_price": 0.5, "fee_per_contract": 0.01, "contracts": 2.0})
    return rows, recs, start


def test_scorer_prints_no_score_below_a_look_and_scores_the_first_n_at_it():
    sc = importlib.import_module("engine_orders_score")
    later = datetime(2027, 3, 2, 12, 0, tzinfo=timezone.utc)
    rows, recs, start = _scorer_inputs(52)
    cell = sc.report(rows, recs, start, later)["cells"]["KXNBATOTAL|MOMENTUM"]
    assert cell["games_with_fill"] == 52 and cell["looks"] == [] and cell["verdict"] == "COLLECTING"
    assert not {"net", "z", "sd"} & set(cell)
    rows, recs, start = _scorer_inputs(60)
    cell = sc.report(rows, recs, start, later)["cells"]["KXNBATOTAL|MOMENTUM"]
    assert [(x["look"], x["n"]) for x in cell["looks"]] == [(1, 53)] and cell["looks"][0]["net"] > 0


def test_scorer_waits_for_settlement_and_for_tuesday_and_drops_other_sources():
    sc = importlib.import_module("engine_orders_score")
    later = datetime(2027, 3, 2, 12, 0, tzinfo=timezone.utc)
    rows, recs, start = _scorer_inputs(60, pending={3})
    assert sc.report(rows, recs, start, later)["cells"]["KXNBATOTAL|MOMENTUM"]["looks"] == []
    rows, recs, start = _scorer_inputs(60)
    assert sc.report(rows, recs, start, start + timedelta(days=3))["cells"]["KXNBATOTAL|MOMENTUM"]["looks"] == []
    assert sc.look_opens(datetime(2026, 12, 29, 23, 0, tzinfo=timezone.utc)).strftime("%a %d %H") == "Tue 29 10"
    assert sc.report([{**r, "source": "arm"} for r in rows], recs, start, later)["orders"] == 0
    assert sc.population_start() is None


def test_scorer_closes_a_losing_cell_and_stops_looking():
    sc = importlib.import_module("engine_orders_score")
    rows, recs, start = _scorer_inputs(110, won=lambda i: i % 5 == 0)
    cell = sc.report(rows, recs, start, datetime(2027, 3, 2, 12, 0, tzinfo=timezone.utc))["cells"]["KXNBATOTAL|MOMENTUM"]
    assert cell["verdict"] == "NOT SUPPORTED" and len(cell["looks"]) == 1
