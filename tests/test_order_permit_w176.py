"""W176.6: the order permit. Fail closed, budgets, the per-game limit, the switch, and frozen tests keeping every order."""
import json
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import evidence_gate as eg
from prediction_market_bot.decision_trees import order_permit as op
from prediction_market_bot.decision_trees import order_permit_io as opm

TODAY = date(2026, 12, 24)
NOW = datetime(2026, 12, 24, 0, 0, tzinfo=timezone.utc)
GAME = "26DEC23TORSAS"
CFG = op.load_config({"game_limit_usd": 5.0, "test": [
    {"id": "CAPPED", "streams": ["engine_arm"], "starts": "2026-12-01", "ends": "2026-12-31", "max_games": 2},
    {"id": "FROZEN", "streams": ["arm"], "arms": ["RIDE"], "starts": "2026-12-01", "ends": "2026-12-31", "cap_exempt": True}]})


def order(ticker=f"KXNBASPREAD-{GAME}-SAS5", side="yes", price=0.5, stake=1.0, arm="RIDE", leaf="L1", **kw):
    return {"ticker": ticker, "side": side, "price_yes": price, "stake_usd": stake, "arm": arm, "leaf_id": leaf,
            "sport": "nba", "market_type": "NBA_SPREAD", **kw}


def decide(stream="engine_arm", o=None, family=(), open_legs=(), used=None, cfg=CFG, today=TODAY):
    return op.decide(stream, o or order(), cfg, list(family), list(open_legs), used or {}, today)


@pytest.mark.parametrize("bad", [dict(ticker="T1"), dict(side="maybe"), dict(price=0.0), dict(price=1.0), dict(price=None),
                                 dict(stake=0.0), dict(stake=float("nan"))])
def test_bad_input_is_no_order(bad):
    assert decide(o=order(**bad)).kind == op.NONE


def test_unknown_stream_and_unnamed_order_are_none():
    assert decide("other").kind == op.NONE
    p = decide("ride")
    assert p.kind == op.NONE and "no evidence file" in p.reason


def test_a_test_permit_ends_at_its_date_or_its_sample():
    assert decide().test_id == "CAPPED"
    assert decide(today=date(2027, 1, 1)).kind == op.NONE
    assert decide(used={"CAPPED": {"NBA|a", "NBA|b"}}).kind == op.NONE
    assert decide(used={"CAPPED": {"NBA|a", f"NBA|{GAME}"}}).kind == op.MEASURING  # a game already in the sample


def test_scope_keys_narrow_and_a_misspelt_one_is_refused():
    assert decide("arm", order(arm="FADE")).kind == op.NONE
    with pytest.raises(ValueError):
        op.load_config({"game_limit_usd": 5, "test": [{"id": "X", "streams": ["arm"], "arm": ["RIDE"],
                                                       "starts": "2026-12-01", "ends": "2026-12-31"}]})


def test_game_limit_is_dollars_of_one_game_and_a_frozen_test_is_exempt():
    held = [order() for _ in range(5)]  # five copies of one rung: worst 1% = $5
    p = decide(open_legs=held)
    assert p.kind == op.NONE and p.reason.startswith("game limit") and p.game_worst_usd == 6.0
    assert decide(open_legs=held[:4]).kind == op.MEASURING
    assert decide(open_legs=[order(ticker="KXNBASPREAD-26DEC23MIABOS-BOS5") for _ in range(5)]).kind == op.MEASURING
    assert decide(o=order(side="no"), open_legs=held).kind == op.MEASURING  # an offsetting order lowers the worst case
    x = decide("arm", open_legs=held * 4)
    assert x.kind == op.MEASURING and x.test_id == "FROZEN" and x.allow


def test_an_open_order_that_cannot_be_priced_refuses_a_capped_order():
    assert decide(open_legs=[order(price=None)]).kind == op.NONE


def test_proven_needs_the_evidence_gate_and_one_order_per_game_per_leaf():
    family = [eg.Leaf("L1", 40, 0.05, 0.10)]
    p = decide("ride", family=family)
    assert p.kind == op.PROVEN
    assert decide("ride", o=order(leaf="L2"), family=family).kind == op.NONE
    assert decide("ride", family=family, open_legs=[order(leaf="L1")]).kind == op.NONE
    assert op.load_evidence({"expires": "2026-12-23", "family": [{"key": "L1", "games": 40, "mean": 1.0, "sd": 1.0}]}, TODAY) == []


def test_committed_config_loads_and_names_every_frozen_test():
    with opm.CONFIG_PATH.open("rb") as fh:
        cfg = op.load_config(opm.tomllib.load(fh))
    exempt = {t["id"] for t in cfg["tests"] if t["cap_exempt"]}
    assert exempt == {"H-PROPS-SHAPE-1", "EXP-NBAPROPS-002", "EARNED-NFL-LEAF", "H-POOLED-1", "H-DESK-LATE-1", "H-DESK-MID-1",
                      "H-DESK-LATE-MLB-1", "LEAF-MAP-FWD"}
    assert cfg["game_limit_usd"] == 5.0


@pytest.fixture
def switch(tmp_path, monkeypatch):
    monkeypatch.setenv(opm.pol.LOG_ENV, str(tmp_path / "demo_fills.jsonl"))
    sw = {"ARM_ORDERS": "on"}
    monkeypatch.setattr(opm.pol, "switch_value", lambda n: sw.get(n, ""))
    return sw


def test_off_and_unknown_values_read_and_write_nothing(switch):
    for v in ("", "off", "yes", "1"):
        switch[opm.SWITCH_ENV] = v
        assert opm.check("ride", order(), NOW) == (True, "off")
    assert not opm.permit_log_path().exists()


def test_log_writes_and_sends_and_on_withholds(switch):
    switch[opm.SWITCH_ENV] = "log"
    assert opm.check("ride", order(), NOW)[0]
    switch[opm.SWITCH_ENV] = "on"
    assert not opm.check("ride", order(), NOW)[0]
    rows = [json.loads(x) for x in opm.permit_log_path().read_text().splitlines()]
    assert [r["permit"] for r in rows] == [op.NONE, op.NONE] and [r["permit_mode"] for r in rows] == ["log", "on"]


def test_a_broken_budget_file_fails_closed_only_under_on(switch, tmp_path, monkeypatch):
    bad = tmp_path / "bad.toml"
    bad.write_text("game_limit_usd = \n")
    monkeypatch.setattr(opm, "CONFIG_PATH", bad)
    switch[opm.SWITCH_ENV] = "on"
    ok, why = opm.check("arm", order(), NOW)
    assert not ok and why.startswith("permit_error")
    switch[opm.SWITCH_ENV] = "log"
    assert opm.check("arm", order(), NOW)[0]


def test_open_orders_of_every_stream_count_against_the_game(switch):
    for stream, path in opm.order_logs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        r = {"event": "arm_order", "ok": True, "ticker": f"KXNBASPREAD-{GAME}-SAS5", "side": "yes", "price_yes": 0.5, "stake_usd": 1.0}
        if stream == "scorer_rest":
            r = {"event": "scorer_rest_order", "ok": True, "ticker": f"KXNBAPTS-{GAME}-SASX1-10", "price": 0.1, "stake_usd": 1.0}
        if stream == "ride":
            r["event"] = "ride_order"
        if stream == "shadow_flat_stake":
            r["event"] = "shadow_order"
        with path.open("a") as fh:
            fh.write(json.dumps(r) + "\n" + json.dumps({**r, "ok": False}) + "\nnot json " + GAME + "\n")
    legs = opm.open_legs(f"NBA|{GAME}")
    assert sorted(x["stream"] for x in legs) == sorted(opm.order_logs())
    assert all(op.make_leg(x["ticker"], x["side"], x["price_yes"], x["stake_usd"]) for x in legs)


# --- through a real call site: arm_orders.act ---

class Client:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id="o%d" % len(self.calls), error=None)


def arm_row(i, sport="nba", mt="NBA_SPREAD", arm="RIDE"):
    mid = 0.6
    return {"run_id": f"r{i}", "market_ticker": f"KXNBASPREAD-{GAME}-SAS5", "event_ticker": "EV1", "sport": sport,
            "market_type": mt, "band": "T1", "mid": mid, "yes_bid": 0.59, "yes_ask": 0.61,
            "router": {"branch": arm, "arm": arm, "side": "yes" if arm == "RIDE" else "no", "leaf_id": "L1"}}


def run_night(tmp_path, monkeypatch, switch_value, n=12):
    log_dir = tmp_path / switch_value
    monkeypatch.setenv(opm.pol.LOG_ENV, str(log_dir / "demo_fills.jsonl"))
    sw = {"ARM_ORDERS": "on", opm.SWITCH_ENV: switch_value}
    monkeypatch.setattr(ao.pol, "switch_value", lambda k: sw.get(k, ""))
    client, log = Client(), log_dir / "arm_orders" / "orders.jsonl"
    for i in range(n):
        ao.act(arm_row(i), client, now=NOW, log=log)
    return client.calls, [{k: v for k, v in json.loads(x).items() if k != "ts"} for x in log.read_text().splitlines()]


@pytest.fixture
def arm_env(monkeypatch):
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    monkeypatch.setattr(ao, "size_for", lambda arm, cell, ctx: 1.0)
    monkeypatch.setattr(ao, "sized_stake", lambda *a, **k: (1.0, {}))
    monkeypatch.setattr(ao, "cap_reason", lambda *a, **k: None)  # the day cap reads wall-clock log stamps: date-dependent


def test_frozen_orders_are_identical_off_log_and_on(tmp_path, monkeypatch, arm_env):
    off = run_night(tmp_path, monkeypatch, "off")
    assert len(off[0]) == 12 and not (tmp_path / "off" / "order_permit").exists()
    for v in ("log", "on"):
        calls, rows = run_night(tmp_path, monkeypatch, v)
        assert calls == off[0] and rows == off[1]


def test_on_without_a_named_test_places_nothing(tmp_path, monkeypatch, arm_env):
    cfg = tmp_path / "none.toml"
    cfg.write_text("game_limit_usd = 5.0\n")
    monkeypatch.setattr(opm, "CONFIG_PATH", cfg)
    calls, rows = run_night(tmp_path, monkeypatch, "on", n=2)
    assert calls == [] and {r["reason"] for r in rows} == {"permit_none"}


# --- the box replay, on one row in each stream's real log format ---

def replay_module():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("permit_replay", Path(__file__).parents[1] / "12_EXPLORATORY/order_permit/replay.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def real_rows():
    ts = "2026-12-23T23:00:00Z"
    sent = {"ok": True, "order_id": "o", "stake_usd": 1.0, "error": None, "ts": ts}
    priced = {**sent, "side": "yes", "price_yes": 0.5, "entry_price": 0.5}
    return {
        "arm": {**priced, "event": "arm_order", "row_id": "a", "ticker": f"KXNBASPREAD-{GAME}-SAS5", "sport": "nba",
                "market_type": "NBA_SPREAD", "band": "T1", "arm": "RIDE", "leaf_id": "L1"},
        "props_arm": {**priced, "event": "arm_order", "row_id": "b", "ticker": f"KXNBAPTS-{GAME}-SASX1-10", "sport": "nba",
                      "market_type": "NBA_PLAYER_POINTS", "arm": "RIDE", "leaf_id": "P1", "prereg": "EXP-NBAPROPS-002"},
        "props_shape": {**priced, "event": "arm_order", "row_id": "c", "ticker": f"KXNBAREB-{GAME}-SASX1-4", "sport": "nba",
                        "stat": "REB", "arm": "SHAPE", "prereg": "H-PROPS-SHAPE-1"},
        "engine_arm": {**priced, "event": "arm_order", "row_id": "d", "ticker": f"KXNBATOTAL-{GAME}-220", "sport": "nba",
                       "family": "TOTAL", "arm": "RIDE", "leaf_id": "E1"},
        "ride": {**sent, "event": "ride_order", "decision_id": "e", "ticker": f"KXNBAGAME-{GAME}-SAS", "route": "RIDE",
                 "side": "no", "price_yes": 0.6, "entry_price": 0.4},
        "scorer_rest": {**sent, "event": "scorer_rest_order", "ticker": f"KXNHLGOAL-26DEC23TORBOS-TORX1-1", "sport": "nhl",
                        "series": "KXNHLGOAL", "price": 0.12, "client_order_id": "cid", "contracts": 8},
        "shadow_flat_stake": {**priced, "event": "shadow_order", "row_id": "f", "ticker": f"KXNBASPREAD-{GAME}-SAS8", "arm": "control"},
    }


def test_replay_reads_every_streams_row_format_and_writes_nothing(switch, capsys, monkeypatch):
    rp = replay_module()
    for stream, path in opm.order_logs().items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(real_rows()[stream]) + "\n")
    orders, left = rp.read_orders(NOW.replace(day=20))
    assert sorted(s for _, s, _ in orders) == sorted(opm.order_logs()) and not left
    assert all(op.make_leg(o["ticker"], o["side"], o["price_yes"], o["stake_usd"]) for _, _, o in orders)
    with opm.CONFIG_PATH.open("rb") as fh:
        config = op.load_config(opm.tomllib.load(fh))
    got = {s: (p.kind, p.test_id) if p else None for _, s, _, p in rp.replay(orders, config)}
    assert got["arm"] == (op.MEASURING, "LEAF-MAP-FWD") and got["props_arm"] == (op.MEASURING, "EXP-NBAPROPS-002")
    assert got["props_shape"] == (op.MEASURING, "H-PROPS-SHAPE-1") and got["shadow_flat_stake"] is None
    assert got["engine_arm"] == got["ride"] == got["scorer_rest"] == (op.NONE, None)
    before = sorted(p for p in opm.pol.log_path().parent.rglob("*") if p.is_file())
    assert rp.main(["--days", "3650"]) == 0
    assert sorted(p for p in opm.pol.log_path().parent.rglob("*") if p.is_file()) == before
    assert "UNGATED" in capsys.readouterr().out


def test_the_box_task_is_allowlisted():
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location("bt", Path(__file__).parents[1] / "scripts/box_tasks.py")
    bt = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bt)
    assert "12_EXPLORATORY/order_permit/replay.py" in bt.TASKS["order_permit_replay_read"]
