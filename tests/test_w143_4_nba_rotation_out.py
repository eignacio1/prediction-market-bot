"""W143.4 -- (1) PM_NBA_BOX_SOURCE reaches the jobs that read box scores through the logging-switch loader; (2) NBA split S7 ``rotation_out@side`` /
``@total`` (EXP-NBADEPTH-003): grammar, point in time, flag gate, cache-only, never raises, cannot move an arm or an order."""
import ast
import datetime as dt
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

from prediction_market_bot.c1_signal_ingestion import nba_apisports as AP
from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import nba_pam_inputs as npi
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.filters import nba_depth as nd
from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS, load_logging_switches
from tests.test_w142_2_nba_pam_inputs import NYK, BOS, build_store, row

REPO = Path(__file__).resolve().parents[1]
UTC = timezone.utc
TS = "2026-12-05T18:00:00+00:00"            # 13:00 ET: the 11:30 ET slot (16:30Z) is the latest published
TIP = datetime(2026, 12, 6, 0, 30, tzinfo=UTC)   # 19:30 ET on 12-05; tip - 4 h = 15:30 ET, so 13:00 ET is the binding limit


# ------------------------------------------------------------------------------------------------------------------ 1. the switch path
def test_box_source_is_a_logging_key_and_is_loaded_only_when_uncommented(tmp_path):
    assert "PM_NBA_BOX_SOURCE" in LOGGING_KEYS
    f = tmp_path / "demo_fill.env"
    f.write_text("ARM_ORDERS=on\n#PM_NBA_BOX_SOURCE=apisports\n")
    env: dict = {}
    assert load_logging_switches(f, env) == {} and not AP.source_selected(env)            # commented = OFF = espn
    f.write_text("ARM_ORDERS=on\nPM_NBA_BOX_SOURCE=apisports\n")
    assert load_logging_switches(f, env) == {"PM_NBA_BOX_SOURCE": "apisports"} and AP.source_selected(env)   # on
    assert "ARM_ORDERS" not in env
    env2 = {"PM_NBA_BOX_SOURCE": "espn"}
    assert load_logging_switches(f, env2) == {} and not AP.source_selected(env2)           # an explicit environment value wins


def test_shipped_env_ships_the_box_source_line_commented():
    text = (REPO / "deploy" / "demo_fill.env").read_text()
    assert re.search(r"^PM_NBA_BOX_SOURCE=apisports\s*$", text, re.M)   # SW-10 12-04: the window turned it on (DECISION_LOG)


def test_backfill_job_loads_the_switches_before_it_chooses_a_source():
    src = (REPO / "scripts" / "nba_player_box_backfill.py").read_text()
    assert "load_logging_switches()" in src and src.index("load_logging_switches()") < src.index("AP.source_selected()")
    code = "\n".join(ast.unparse(n) for n in ast.parse(src).body[1:])
    assert not re.search(r"ARM_ORDERS|submit_order|ARM_BOOK_CAPS|demo_fill", code)         # it asks the loader; it reads no order key


def _run_backfill(tmp_path, monkeypatch, env_line):
    """Run the real job's main() with ESPN and API-NBA both stubbed, an env file in place; report which source was called."""
    sys.path.insert(0, str(REPO / "scripts"))
    import importlib
    import nba_player_box_backfill as job
    importlib.reload(job)
    calls = []
    env = tmp_path / "demo_fill.env"
    env.write_text(env_line)
    import prediction_market_bot.decision_trees.logging_switches as L
    monkeypatch.setattr(L, "DEFAULT_PATH", env)
    monkeypatch.delenv("PM_NBA_BOX_SOURCE", raising=False)
    monkeypatch.setattr(job.AP, "run_sync", lambda *a, **k: calls.append("apisports") or {"stub": True})
    monkeypatch.setattr(job.P, "backfill_players", lambda *a, **k: calls.append("espn") or 0)
    monkeypatch.setattr(job.P, "load_players", lambda *a, **k: {"games": {}})
    monkeypatch.setattr(sys, "argv", ["x", "--seasons", "2027", "--root", str(tmp_path / "raw")])
    assert job.main() == 0
    monkeypatch.delenv("PM_NBA_BOX_SOURCE", raising=False)
    return calls


def test_switch_path_off_unchanged_on_appends(tmp_path, monkeypatch):
    assert _run_backfill(tmp_path, monkeypatch, "ARM_ORDERS=on\n#PM_NBA_BOX_SOURCE=apisports\n") == ["espn"]       # off: ESPN, API-NBA never called
    assert _run_backfill(tmp_path, monkeypatch, "ARM_ORDERS=on\nPM_NBA_BOX_SOURCE=apisports\n") == ["apisports"]  # on: API-NBA, ESPN never called


# ------------------------------------------------------------------------------------------------------------------ 2. S7 grammar
def _ro(home, away, slot="2026-12-05T16:30:00+00:00"):
    return {"home": home, "away": away, "slot_utc": slot}


def test_leaf_grammar():
    f = lambda **k: nd.rotation_out_leaves(_ro(**k), TS)  # noqa: E731
    assert f(home=["A"], away=["B"]) == {n: "both_top_out" for n in nd.S7_NAMES}
    assert f(home=["A"], away=[])["rotation_out@side"] == "home_top_out"
    assert f(home=[], away=["B"])["rotation_out@total"] == "away_top_out"
    assert f(home=[], away=[])["rotation_out@side"] == "none_top_out"
    assert set(nd.LEAVES_ROTATION_OUT) == {"both_top_out", "home_top_out", "away_top_out", "none_top_out"}


def test_unknown_is_explicit_never_a_leaf():
    unk = {n: "unknown" for n in nd.S7_NAMES}
    assert nd.rotation_out_leaves(None, TS) == unk and nd.rotation_out_leaves({}, TS) == unk
    assert nd.rotation_out_leaves(_ro(None, []), TS) == unk and nd.rotation_out_leaves(_ro([], None), TS) == unk   # one side unknown = unknown
    assert nd.rotation_out_leaves(_ro([], [], slot=None), TS) == unk
    assert nd.rotation_out_leaves(_ro([], []), None) == unk and nd.rotation_out_leaves(_ro([], []), "not a time") == unk


def test_report_after_the_row_raises():
    with pytest.raises(nd.PITViolation):
        nd.rotation_out_leaves(_ro([], [], slot="2026-12-05T19:00:00+00:00"), TS)


def test_depth_filters_adds_s7_and_leaves_s1_s6_untouched():
    from tests.test_nba_depth import _prof
    p = _prof()
    f = nd.depth_filters("T5", "T0", p, row_season=2026, ts_utc="2026-11-10T12:00:00Z", rotation_out=_ro(["A"], [], slot="2026-11-10T11:30:00+00:00"))
    assert set(f) == set(nd.SPLIT_NAMES) and f["rotation_out@side"] == "home_top_out"
    g = nd.depth_filters("T5", "T0", p, row_season=2026, ts_utc="2026-11-10T12:00:00Z")
    assert g["rotation_out@side"] == g["rotation_out@total"] == "unknown"                  # no input -> unknown
    assert {k: v for k, v in f.items() if k not in nd.S7_NAMES} == {k: v for k, v in g.items() if k not in nd.S7_NAMES}


def test_s7_cannot_move_an_arm_or_a_routed_field(monkeypatch):
    ds = lm.DepthSplits.load()
    assert not any(s["filter"] in nd.S7_NAMES for s in ds.doc["splits"])                    # in no nba_depth_v2.json entry
    depth = {"pace_prod@total": "high", "net_rating@side": "home_edge", "shotzone_matchup@side": "neutral", "home_road_gap@side": "away_edge"}
    s7 = {"rotation_out@side": "both_top_out", "rotation_out@total": "both_top_out"}
    for mt in ("NBA_SPREAD", "NBA_MONEYLINE", "NBA_GAME_TOTAL", "NBA_TEAM_TOTAL"):
        for band in ("T1", "T2", "T3"):
            assert ds.lookup(mt, band, depth) == ds.lookup(mt, band, {**depth, **s7})
    monkeypatch.delenv("PM_LEAF_MAP_VERSION", raising=False)
    book = {"sport": "NBA", "market_type": "NBA_GAME_TOTAL", "band": "T1", "market_ticker": "KXNBATOTAL-26NOV19ATLBOS-215",
            "event_ticker": "KXNBATOTAL-26NOV19ATLBOS", "yes_bid": 0.48, "yes_ask": 0.52, "p_yes": 0.55, "horizon_hours_to_start": 30.0}
    for env in (None, "v1+nba_depth"):
        if env:
            monkeypatch.setenv("PM_LEAF_MAP_VERSION", env)
        mk = lambda extra: {"leaves": {**depth, **extra}, "logged_only": {}, "archive_sha": nd.ARCHIVE_SHA, "season": 2025}  # noqa: E731
        a = sr.router_fields(book, "KXNBATOTAL", prev_mid=0.5, filters={}, depth=mk({}))["router"]
        b = sr.router_fields(book, "KXNBATOTAL", prev_mid=0.5, filters={}, depth=mk(s7))["router"]
        for k in a:
            if k != "depth_leaves":
                assert a[k] == b[k], k                                                       # arm, side, split_path, kept, placement: identical
        assert b["depth_leaves"] == {**a["depth_leaves"], **s7}                              # the only difference is the logged leaves


# ------------------------------------------------------------------------------------------------------------------ 3. the provider
@pytest.fixture
def env(tmp_path, monkeypatch):
    npi._STATE.clear()
    store = build_store(tmp_path / "nba")
    inj = tmp_path / "inj"
    inj.mkdir()
    # the real schedule is not the point here: BOS (home) v NYK (away) tips TIP
    idx = {"by_team": {"BOS": [(TIP, "2026-12-05")], "NYK": [(TIP, "2026-12-05")]}, "pair": {("BOS", "NYK"): [(TIP, "2026-12-05")]}}
    monkeypatch.setattr(nd, "_schedule_index", lambda ts: idx)
    for k in ("PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS"):
        monkeypatch.delenv(k, raising=False)
    return {"store": store, "inj": str(inj), "dir": inj, "mp": monkeypatch}


def _report(env, slot, data):
    (env["dir"] / f"inj_2026-12-05_{slot}.json").write_text(json.dumps(data))


def _game_row(ts=TS):
    return row("KXNBAGAME", ev_tail="-26DEC05NYKBOS", ts=ts)


def test_provider_flags_off_touches_nothing(env, monkeypatch):
    monkeypatch.setattr(npi, "_load", lambda *a, **k: (_ for _ in ()).throw(AssertionError("store touched with the flags off")))
    assert npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"]) is None


def test_provider_names_the_top_five_players_listed_out(env):
    env["mp"].setenv("PM_PAM_SPLITS", "on")
    # NYK expected top 5 by mean minutes: edwards, caruso(NYK3)... via the store's ranking; nesmith (NYK5) is 6th; BOS: reaves (BOS0) is first
    _report(env, "1130", {"anthony edwards": "Out", "bam adebayo": "Doubtful", "aaron nesmith": "Out", "austin reaves": "Questionable"})
    r = npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"])
    assert r["slot_utc"] == "2026-12-05T16:30:00+00:00"
    assert r["away"] == ["Anthony Edwards"]                       # NYK: top-5 Out only; Doubtful is not Out, the 6th man is outside the top 5
    assert r["home"] == []                                        # BOS: Questionable is not Out
    leaves = nd.rotation_out_leaves(r, TS)
    assert leaves["rotation_out@side"] == "away_top_out"


def test_provider_uses_only_slots_published_before_the_row_and_before_tip_minus_4h(env):
    env["mp"].setenv("PM_PAM_SPLITS", "on")
    _report(env, "1130", {"anthony edwards": "Questionable"})
    _report(env, "1530", {"anthony edwards": "Out"})              # 15:30 ET = 20:30Z: after the row (18:00Z) and exactly at tip - 4 h
    r = npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"])
    assert r["away"] == [] and r["slot_utc"] == "2026-12-05T16:30:00+00:00"
    late = npi.nba_rotation_inputs(_game_row("2026-12-05T21:00:00+00:00"), env["store"], env["inj"])
    assert late["away"] == ["Anthony Edwards"] and late["slot_utc"] == "2026-12-05T20:30:00+00:00"
    assert npi.nba_rotation_inputs(_game_row("2026-12-05T14:00:00+00:00"), env["store"], env["inj"]) is None   # 09:00 ET: nothing published yet -> unknown


def test_provider_unknown_when_no_report_an_empty_report_or_a_cold_team(env, tmp_path):
    env["mp"].setenv("PM_PAM_SPLITS", "on")
    assert npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"]) is None            # no cached report; and nothing was fetched or written
    assert list(env["dir"].iterdir()) == []
    _report(env, "1130", {})
    assert npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"]) is None            # an empty parse is not "nobody out"
    _report(env, "1130", {"anthony edwards": "Out"})
    npi._STATE.clear()
    cold = build_store(tmp_path / "cold", cold=True)                                          # 2 previous games < MIN_PRIOR_GAMES
    r = npi.nba_rotation_inputs(_game_row(), cold, env["inj"])
    assert r["home"] is None and r["away"] is None
    assert nd.rotation_out_leaves(r, TS)["rotation_out@side"] == "unknown"
    assert npi.nba_rotation_inputs(_game_row(), str(tmp_path / "nowhere"), env["inj"]) is None   # no store file
    assert npi.nba_rotation_inputs({**_game_row(), "sport": "NHL"}, env["store"], env["inj"]) is None
    assert npi.nba_rotation_inputs({**_game_row(), "event_ticker": "junk"}, env["store"], env["inj"]) is None


def test_provider_never_calls_the_network(env, monkeypatch):
    env["mp"].setenv("PM_PAM_SPLITS", "on")
    import urllib.request
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: (_ for _ in ()).throw(AssertionError("network call")))
    _report(env, "1130", {"anthony edwards": "Out"})
    assert npi.nba_rotation_inputs(_game_row(), env["store"], env["inj"])["away"] == ["Anthony Edwards"]
    assert npi.nba_rotation_inputs(_game_row("2026-12-05T21:00:00+00:00"), env["store"], env["inj"]) is not None   # 15:30 slot absent -> earlier slot, still no fetch


# ------------------------------------------------------------------------------------------------------------------ 4. through the supply
def test_default_supply_carries_the_provider_and_flags_off_rows_are_unknown(env):
    sup = fsup.default_supply()
    assert sup.depth_inputs is not None
    d = sup.depth_for_row(_game_row())
    assert d is not None and d["leaves"]["rotation_out@side"] == "unknown"                    # flags off: unknown, S1-S6 still present
    assert {"pace_prod@total", "rest@side"} <= set(d["leaves"])


def test_supply_row_carries_known_s7_leaves_when_the_flag_is_on(env):
    env["mp"].setenv("PM_PAM_SPLITS", "on")
    _report(env, "1130", {"anthony edwards": "Out", "austin reaves": "Out"})
    sup = fsup.FilterSupply(depth_inputs=lambda r: {"rotation_out": npi.nba_rotation_inputs(r, env["store"], env["inj"])})
    d = sup.depth_for_row(_game_row())
    assert d["leaves"]["rotation_out@side"] == d["leaves"]["rotation_out@total"] == "both_top_out"
    assert d["logged_only"].keys() == {"lineup_status", "ref_crew@total"}


def test_a_provider_that_raises_costs_the_row_nothing(env):
    sup = fsup.FilterSupply(depth_inputs=lambda r: {"rotation_out": npi.nba_rotation_inputs({"ts_utc": "bad"}, env["store"], env["inj"])})
    d = sup.depth_for_row(_game_row())
    assert d is not None and d["leaves"]["rotation_out@side"] == "unknown"
