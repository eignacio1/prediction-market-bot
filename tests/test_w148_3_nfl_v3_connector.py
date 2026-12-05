"""W148.3: NFL engine v3 credited in D1 (meta read off the code) and its weather / matchup inputs connected to the router row as logged-only splits."""
import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))


def test_v3_meta_matches_code():
    import nfl_v3_meta_build as mb
    assert (REPO / "models" / "nfl_board_v3_meta.json").read_text() == mb.render(mb.build()), "rebuild: python3 scripts/nfl_v3_meta_build.py"


def test_v3_meta_names_are_the_dataclass_fields():
    import dataclasses
    from prediction_market_bot.nfl_engine import board_v3 as b3
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    meta = json.loads((REPO / "models" / "nfl_board_v3_meta.json").read_text())
    for f in dataclasses.fields(WeatherContext):
        assert (f"weather_{f.name}" in meta["feature_names"]) == (f.name not in ("source", "lead_h"))
    for s in ("home", "away"):
        for c in dataclasses.fields(b3.SideCross):
            assert f"matchup_{s}_off_{c.name}" in meta["feature_names"]


def test_d1_credits_weather_and_matchup_to_nfl_v3():
    import distance_to_optimum as d
    rows = {r["id"]: r for r in d.depth_models(REPO)}
    r = rows["nfl_board_v3"]
    assert r["status"] == "OK", r
    assert r["classes"] == ["matchup", "weather"]
    assert rows["nfl_pregame_v1"]["classes"] == ["team"]       # v1 unchanged


# ======================================================================================================================================
# The connector: PM_NFL_V3_SPLITS (OFF), logged-only router-row field, PREREG 12_EXPLORATORY/nfl_v3_splits/PREREG.md (H-DEPTH-NFL-V3-1)
# ======================================================================================================================================
import hashlib  # noqa: E402
from datetime import datetime, timedelta, timezone  # noqa: E402

import pytest  # noqa: E402

sys.path.insert(0, str(REPO / "tests"))
from prediction_market_bot.decision_trees import nfl_v3_splits as v3s  # noqa: E402
from prediction_market_bot.decision_trees import shadow_route as sr  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import router_fields  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_forecaster import parse_event_ticker  # noqa: E402

UTC = timezone.utc
T_V3 = datetime(2026, 12, 6, 17, 5, tzinfo=UTC)
GKEY = v3s.game_key(*parse_event_ticker("KXNFLTOTAL-26DEC07NYGDAL")[1:])


def _w(**kw):
    return {"used": True, "status": "forecast", "roof": "outdoors", "temp_f": 55.0, "wind_mph": 5.0, "precip_mm": 0.0, "lead_h": 30.0, **kw}


def _m(xp_h=0.0, xr_h=0.0, xp_a=0.0, xr_a=0.0, weeks_missing=0):
    return {"home_off": {"xp": xp_h, "xr": xr_h, "xk": 0.01}, "away_off": {"xp": xp_a, "xr": xr_a, "xk": -0.01}, "weeks_missing": weeks_missing}


def test_wx_leaf_is_n22_weather_leaf_on_the_recorded_forecast():
    assert v3s.wx_leaf(_w()) == "calm"
    assert v3s.wx_leaf(_w(wind_mph=16.0)) == "windy"
    assert v3s.wx_leaf(_w(temp_f=30.0)) == "cold"
    assert v3s.wx_leaf(_w(precip_mm=1.0)) == "wet"
    assert v3s.wx_leaf(_w(roof="dome", temp_f=None, wind_mph=None, precip_mm=None, lead_h=99.0)) == "indoor"
    assert v3s.wx_leaf(_w(used=False, status="no_forecast")) == "unknown" and v3s.wx_leaf(None) == "unknown"


def test_cut_points_are_the_frozen_historical_book_terciles_and_no_v3_row_set_them():
    cuts = json.loads((REPO / "12_EXPLORATORY" / "nfl_v3_splits" / "cuts.json").read_text())
    assert (v3s.PASS_SUM_LO, v3s.PASS_SUM_HI, v3s.SIDE_DIFF_CUT) == (cuts["pass_sum_q33"], cuts["pass_sum_q67"], cuts["side_diff_q67"])
    assert cuts["seasons"] == [2024, 2025] and cuts["n_games"] > 500
    assert "PREGAME_SHADOW_NFLV3" not in (REPO / "12_EXPLORATORY" / "nfl_v3_splits" / "cuts.py").read_text().split('"""')[2]


def test_matchup_leaves_boundaries_symmetry_and_staleness():
    assert v3s.xpass_leaf(_m(xp_h=-0.03, xp_a=-0.01)) == "xpass_low" and v3s.xpass_leaf(_m(xp_h=0.03, xp_a=0.03)) == "xpass_high"
    assert v3s.xpass_leaf(_m(xp_h=0.0, xp_a=0.01)) == "xpass_mid"
    assert v3s.xside_leaf(_m(xp_h=0.1)) == "home_edge" and v3s.xside_leaf(_m(xp_a=0.1)) == "away_edge" and v3s.xside_leaf(_m(xp_h=0.02)) == "even"
    flip = {"home_edge": "away_edge", "away_edge": "home_edge", "even": "even"}
    for h, a in ((0.1, 0.0), (0.0, 0.1), (0.03, 0.02), (0.05, 0.12)):
        assert v3s.xside_leaf(_m(xp_h=a, xp_a=h)) == flip[v3s.xside_leaf(_m(xp_h=h, xp_a=a))]
    assert v3s.xpass_leaf(_m(weeks_missing=2)) == v3s.xside_leaf(_m(weeks_missing=2)) == "unknown"     # a stale book is a counted unknown
    assert v3s.xpass_leaf(_m(weeks_missing=1)) == "xpass_mid"
    assert v3s.xpass_leaf(None) == v3s.xside_leaf({"home_off": None, "away_off": None, "weeks_missing": 0}) == "unknown"


def test_shift_leaf_is_one_tick_either_way():
    assert [v3s.shift_leaf(x) for x in (0.01, 0.0099, 0.0, -0.0099, -0.01, None)] == ["v3_up", "v3_flat", "v3_flat", "v3_flat", "v3_down", "unknown"]


def _carry(ts=T_V3, shift=0.02, tk="KXNFLTOTAL-26DEC07NYGDAL-45", **g):
    inp = {"weather": _w(**g.get("w", {})), "matchup": _m(**g.get("m", {}))}
    return {"games": {GKEY: [{"ts_utc": ts.isoformat(), **inp}]}, "markets": {tk: [{"ts_utc": ts.isoformat(), "shift": shift}]}}


def _row(ts, series="KXNFLTOTAL", tk=None, **kw):
    ev = f"{series}-26DEC07NYGDAL"
    return {"sport": "NFL", "event_ticker": ev, "market_ticker": tk or f"{ev}-45", "ts_utc": ts.isoformat(), **kw}


def test_router_field_reads_the_latest_entry_known_at_the_row_and_stamps_its_age():
    f = v3s.router_field(_row(T_V3 + timedelta(hours=6)), "KXNFLTOTAL", _carry(w={"wind_mph": 18.0}, m={"xp_h": 0.08, "xp_a": 0.01}))
    assert f["status"] == "ok" and f["age_h"] == 6.0 and f["v3_ts_utc"] == T_V3.isoformat() and f["prereg"] == "H-DEPTH-NFL-V3-1"
    assert f["leaves"] == {"nflv3_wx@total": "windy", "nflv3_xpass@total": "xpass_high", "nflv3_shift@total": "v3_up"}
    assert f["inputs"]["wind_mph"] == 18.0 and f["inputs"]["shift"] == 0.02


def test_router_field_never_uses_an_entry_after_the_row_and_refuses_stale_ones():
    c = _carry()
    early = v3s.router_field(_row(T_V3 - timedelta(minutes=1)), "KXNFLTOTAL", c)
    assert early["status"] == "unknown:pit_not_yet_held" and set(early["leaves"].values()) == {"unknown"}
    stale = v3s.router_field(_row(T_V3 + timedelta(hours=73)), "KXNFLTOTAL", c)
    assert stale["status"] == "unknown:stale" and stale["age_h"] == 73.0 and set(stale["leaves"].values()) == {"unknown"}
    assert v3s.router_field(_row(T_V3 + timedelta(hours=72)), "KXNFLTOTAL", c)["status"] == "ok"
    none = v3s.router_field(_row(T_V3), "KXNFLTOTAL", {})
    assert none["status"] == "unknown:no_carry" and set(none["leaves"].values()) == {"unknown"}


def test_shift_is_only_carried_from_the_same_stage_and_sides_get_their_own_names():
    c = _carry()
    c["markets"]["KXNFLTOTAL-26DEC07NYGDAL-45"][0]["ts_utc"] = (T_V3 - timedelta(hours=3)).isoformat()
    assert v3s.router_field(_row(T_V3 + timedelta(hours=1)), "KXNFLTOTAL", c)["leaves"]["nflv3_shift@total"] == "unknown"
    c2 = _carry(tk="KXNFLSPREAD-26DEC07NYGDAL-DAL3", shift=-0.03, m={"xp_h": 0.1})
    f = v3s.router_field(_row(T_V3, "KXNFLSPREAD", "KXNFLSPREAD-26DEC07NYGDAL-DAL3"), "KXNFLSPREAD", c2)
    assert f["leaves"] == {"nflv3_xside@side": "home_edge", "nflv3_shift@side": "v3_down"}


def test_only_nfl_game_series_get_the_field_and_garbage_never_raises():
    c = _carry()
    assert v3s.router_field(_row(T_V3, "KXNFLPASSYDS"), "KXNFLPASSYDS", c) is None
    assert v3s.router_field(_row(T_V3, "KXNBATOTAL"), "KXNBATOTAL", c) is None
    assert v3s.router_field({"event_ticker": "KXNFLTOTAL-garbage", "market_ticker": "x", "ts_utc": T_V3.isoformat()}, "KXNFLTOTAL", c) is None
    bad = v3s.router_field(_row(T_V3), "KXNFLTOTAL", {"games": {GKEY: [{"ts_utc": "not a time"}]}})
    assert bad["status"].startswith("error:") and set(bad["leaves"].values()) == {"unknown"}
    assert set(v3s.CELLS) == {"KXNFLTOTAL", "KXNFLTEAMTOTAL", "KXNFLSPREAD", "KXNFLGAME"}
    assert {n for ns in v3s.CELLS.values() for n in ns} == set(v3s.ALL_LEAVES)
    for series, names in v3s.CELLS.items():
        r = v3s.router_field(_row(T_V3, series), series, _carry())
        assert set(r["leaves"]) == set(names)
        assert all(v in v3s.ALL_LEAVES[k] + ("unknown",) for k, v in r["leaves"].items())


# ---- the router row and the order: byte-identical with the key ON and OFF apart from the one added field ------------------------------

def _routed_rows():
    from test_w144_1_nfl_coverage_splits import ROWS, SERIES
    return ROWS, SERIES


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    for k in ("PM_NFL_V3_SPLITS", "PM_NFL_COVERAGE_SPLITS", "PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS", "PM_NFL_PAM_WR_SPLITS"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    monkeypatch.setenv("NFL_V3_CARRY_DIR", str(tmp_path / "carry"))
    from prediction_market_bot.decision_trees import filter_supply as fsup
    monkeypatch.setattr(fsup, "nfl_adapter", lambda row, providers=None: ({"weather": "benign", "matchup_total": "mu_mid", "matchup_side": "mu_mid"}, None))


def _write_carry_for(row, tmp_path):
    ev = parse_event_ticker(row["event_ticker"])
    key = v3s.game_key(*ev[1:])
    ts = datetime.fromisoformat(row["ts_utc"]) - timedelta(hours=5)
    ent = {"ts_utc": ts.isoformat(), "weather": _w(wind_mph=20.0), "matchup": _m(xp_h=0.09)}
    d = tmp_path / "carry"
    d.mkdir(exist_ok=True)
    (d / "_carry.json").write_text(json.dumps({"games": {key: [ent]}, "markets": {row["market_ticker"]: [{"ts_utc": ts.isoformat(), "shift": 0.015}]}}))
    v3s._CACHE.clear()


def _route(row, series, on, monkeypatch):
    monkeypatch.setenv("PM_NFL_V3_SPLITS", "on") if on else monkeypatch.delenv("PM_NFL_V3_SPLITS", raising=False)
    monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    sr._SEEN.clear()
    return router_fields(row, series, prev_mid=row.get("prev_mid"), filters={"weather": "benign", "matchup_total": "mu_mid", "matchup_side": "mu_mid"})


def test_router_row_is_byte_identical_with_the_key_on_and_off_except_the_one_field(monkeypatch, tmp_path):
    rows, series = _routed_rows()
    for r in rows:
        _write_carry_for(r, tmp_path)
        off = _route(r, series[r["market_ticker"]], False, monkeypatch)
        on = _route(r, series[r["market_ticker"]], True, monkeypatch)
        assert "nfl_v3" not in off["router"]
        added = dict(on["router"])
        f = added.pop("nfl_v3")
        assert json.dumps(added, sort_keys=True, default=str) == json.dumps(off["router"], sort_keys=True, default=str)     # every other byte equal
        assert {k: v for k, v in on.items() if k != "router"} == {k: v for k, v in off.items() if k != "router"}
        assert f["status"] == "ok" and f["age_h"] == 5.0 and set(f["leaves"]) == set(v3s.CELLS[series[r["market_ticker"]]])
        assert not any(k.startswith("nflv3_") for k in off["router"].get("filter_leaves", {}) | on["router"].get("filter_leaves", {}))     # not a filter, not a split


def test_a_non_nfl_row_gets_no_field_even_with_the_key_on(monkeypatch, tmp_path):
    rows, series = _routed_rows()
    r = dict(rows[0], sport="NBA")
    _write_carry_for(rows[0], tmp_path)
    assert "nfl_v3" not in _route(r, series[rows[0]["market_ticker"]], True, monkeypatch)["router"]


def test_the_order_the_venue_receives_is_identical_with_the_key_on(monkeypatch, tmp_path):
    import test_w144_1_nfl_coverage_splits as w144
    from prediction_market_bot.decision_trees import arm_orders as ao
    from types import SimpleNamespace
    sw = {"ARM_ORDERS": "on"}
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: sw.get(n))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    rows, series = _routed_rows()
    for i, r in enumerate(rows):
        _write_carry_for(r, tmp_path)
        outs = []
        for on in (False, True):
            routed = {**r, **_route(r, series[r["market_ticker"]], on, monkeypatch)}
            c = w144._Venue()
            res = ao.act(routed, c, log=tmp_path / f"o{i}{on}.jsonl")
            res.pop("submit_ts_utc", None)
            outs.append((res, c.calls))
        assert outs[0] == outs[1]


# ---- the v3 stage writes the carry (key on only) and the ledger rows never change -------------------------------------------------------

@pytest.fixture
def quiet_router(monkeypatch):
    import test_w141_4_nfl_v3_challenger as t41
    from prediction_market_bot.pregame_shadow import runner
    monkeypatch.setattr(runner, "router_fields", lambda *a, **k: {})
    monkeypatch.setattr(runner, "default_supply", lambda: t41._Supply())


def _run_stage(tmp, tag):
    import test_w141_4_nfl_v3_challenger as t41
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    from prediction_market_bot.pregame_shadow import nfl_v3_challenger as v3
    d = tmp / tag
    prov = t41._Prov(WeatherContext("forecast", "outdoors", 40.0, 14.0, 0.0, 30.0), cross_h=(0.05, 0.02, 0.0))
    slate = t41._slate()
    rec = v3.run_stage(list_markets=lambda s: (True, slate[s]), cells=t41.CELLS, kickoff_for=t41._kick, library=(t41._sched(), "lib-sha"),
                       providers=prov, ledger_dir=d, run_id="R1", code_sha="abc", now_fn=lambda: t41.NOW, n_draws=t41.N)
    return d, rec


def _cells_digest(d):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(d.glob("NFLV3_*.jsonl"))}


def test_stage_writes_the_carry_only_with_the_key_on_and_v3_ledger_rows_are_identical(tmp_path, quiet_router, monkeypatch):
    d_off, rec_off = _run_stage(tmp_path, "off")
    assert not (d_off / "_carry.json").exists() and "carry" not in rec_off
    monkeypatch.setenv("PM_NFL_V3_SPLITS", "on")
    d_on, rec_on = _run_stage(tmp_path, "on")
    assert _cells_digest(d_off) == _cells_digest(d_on) and _cells_digest(d_on)          # ledger bytes identical, key on or off
    assert rec_on["carry"] == {"games": 1, "markets": rec_on["carry"]["markets"]} and rec_on["carry"]["markets"] > 20
    carry = json.loads((d_on / "_carry.json").read_text())
    (key, [ent]), = carry["games"].items()
    assert ent["weather"]["wind_mph"] == 14.0 and ent["matchup"]["home_off"]["xp"] == 0.05 and "inputs" not in ent
    assert len(carry["markets"]) == rec_on["carry"]["markets"]


def test_round_trip_a_router_row_after_the_v3_stage_reads_the_stage_it_follows(tmp_path, quiet_router, monkeypatch):
    import test_w141_4_nfl_v3_challenger as t41
    monkeypatch.setenv("PM_NFL_V3_SPLITS", "on")
    d, _ = _run_stage(tmp_path, "rt")
    carry = json.loads((d / "_carry.json").read_text())
    tk = sorted(carry["markets"])[0]
    series = tk.split("-", 1)[0]
    row = {"sport": "NFL", "event_ticker": tk.rsplit("-", 1)[0], "market_ticker": tk, "ts_utc": (t41.NOW + timedelta(hours=4)).isoformat()}
    f = v3s.router_field(row, series, carry)
    assert f["status"] == "ok" and f["age_h"] > 3.9 and f["leaves"]
    assert f["inputs"]["wind_mph"] == 14.0 and f["inputs"]["shift"] is not None
    assert v3s.router_field({**row, "ts_utc": (t41.NOW - timedelta(minutes=1)).isoformat()}, series, carry)["status"] == "unknown:pit_not_yet_held"


def test_write_carry_keeps_three_entries_prunes_old_games_and_never_raises(tmp_path):
    for i in range(5):
        v3s.write_carry(tmp_path, {GKEY: {"weather": _w(), "matchup": _m()}}, {"T-1": 0.0}, T_V3 + timedelta(hours=i), now=T_V3 + timedelta(hours=i))
    c = json.loads((tmp_path / "_carry.json").read_text())
    assert len(c["games"][GKEY]) == 3 and len(c["markets"]["T-1"]) == 3 and c["games"][GKEY][-1]["ts_utc"] == (T_V3 + timedelta(hours=4)).isoformat()
    v3s.write_carry(tmp_path, {"old": {"weather": _w(), "matchup": _m()}}, {}, T_V3 - timedelta(days=30), now=T_V3 + timedelta(hours=4))
    assert "old" not in json.loads((tmp_path / "_carry.json").read_text())["games"]
    (tmp_path / "_carry.json").write_text("{not json")
    assert "error" in v3s.write_carry(tmp_path, {GKEY: {}}, {}, T_V3)


def test_switch_is_precommitted_off_in_the_logging_loader_and_the_stage_flag_stays_separate():
    from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS, WAVE148_KEYS
    assert WAVE148_KEYS == (v3s.FLAG,) and v3s.FLAG in LOGGING_KEYS
    env = (REPO / "deploy" / "demo_fill.env").read_text().splitlines()
    assert "#PM_NFL_V3_SPLITS=on" in env and not any(ln.startswith("PM_NFL_V3_SPLITS") for ln in env)
    assert "PM_NFL_ENGINE_V3=on" in env                                    # the input source (SW-10 D9) is a different key
    assert not v3s.v3_splits_on()


def test_prereg_exists_and_names_the_flag_the_cuts_and_the_judged_n():
    t = (REPO / "12_EXPLORATORY" / "nfl_v3_splits" / "PREREG.md").read_text()
    for needle in ("H-DEPTH-NFL-V3-1", "PM_NFL_V3_SPLITS", "cuts.json", "games per leaf", "NOT YET JUDGED", "no_carry"):
        assert needle in t
