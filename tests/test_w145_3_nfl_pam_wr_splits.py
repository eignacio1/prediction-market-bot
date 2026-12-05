"""W145.3: NFL team WR archetype mix x opposing pass defence candidate split (PM_NFL_PAM_WR_SPLITS, default OFF; PREREG 12_EXPLORATORY/nfl_pam_wr_splits/PREREG.md).

Pinned: (1) point in time -- a record counts from its effective_from (a 2025-season look-back reads 2024 records), a depth snapshot from its own dt,
defence games strictly before the row date; (2) the mix arithmetic, norec and tercile rules; (3) pure-Python shrinkage equals passyds_model's;
(4) flag OFF: the supply output and the passing-yards row are byte-identical; (5) flag ON: only ``nflwr_`` names are added and the router's arm, the order
the venue would get and model_p are unchanged; (6) the leaf reaches the weekly pooling reader; (7) the compact-state builder on synthetic parquets;
(8) memory on a full-league slate."""
import json
import random
import tracemalloc
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import nfl_pam_wr_splits as npw
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.evidence.weekly import split_leaves_of
from prediction_market_bot.decision_trees.shadow_route import router_fields

REPO = Path(__file__).resolve().parents[1]
UTC = timezone.utc
TEAMS = ["ARI", "ATL", "BAL", "BUF", "CAR", "CHI", "CIN", "CLE", "DAL", "DEN", "DET", "GB", "HOU", "IND", "JAX", "KC",
         "LA", "LAC", "LV", "MIA", "MIN", "NE", "NO", "NYG", "NYJ", "PHI", "PIT", "SEA", "SF", "TB", "TEN", "WAS"]
NOW = datetime(2026, 11, 1, 12, 0, tzinfo=UTC)
EFF = date(2026, 3, 1)


def _rec(pid, vert, targets=100.0, eff=EFF):
    return {"player_id": pid, "record_id": f"nfl:wr:{eff.year - 1}:{pid}", "effective_from": eff.isoformat(),
            "archetypes": [{"id": "WR-VERT", "weight": vert}, {"id": "WR-MID", "weight": 1.0 - vert}], "extra": {"features": {"targets": targets}}}


def _records(norec_teams=("ARI", "ATL", "BAL", "CAR")):
    rows = []
    for i, t in enumerate(TEAMS):
        if t in norec_teams:
            rows.append(_rec(f"{t}1", 0.5))                 # only one of three recorded -> norec
            continue
        for k in range(3):
            rows.append(_rec(f"{t}{k + 1}", min(1.0, (i * 3 + k) / 100.0)))
    return npw.Records(rows)


def _doc(depth_dt="2026-11-01T07:00:00Z", defence_seed=7):
    rng = random.Random(defence_seed)
    depth = {t: [[depth_dt, [f"{t}1", f"{t}2", f"{t}3"], depth_dt]] for t in TEAMS}
    defence = {}
    for t in TEAMS:
        base = rng.gauss(230, 25)
        defence[t] = [[(date(2026, 9, 10) + timedelta(days=7 * w)).isoformat(), round(base + rng.gauss(0, 20), 1)] for w in range(7)]
    return {"schema": 1, "built_utc": "2026-11-01T08:00:00Z", "depth": depth, "defence": defence}


def _state(**kw):
    return npw.WrState(_doc(**kw), _records())


# --- (1) point in time ----------------------------------------------------------------------------------------------------------

def test_record_counts_from_its_effective_date_and_a_2025_lookback_uses_2024_records():
    rows = [_rec("p", 0.2, eff=date(2024, 3, 1)), _rec("p", 0.6, eff=date(2025, 3, 1)), _rec("p", 0.9, eff=date(2026, 3, 1))]
    r = npw.Records(rows)
    assert r.as_of("p", date(2024, 2, 29)) is None                    # the 2023-season record is not known before 2024-03-01
    assert r.as_of("p", date(2024, 3, 1))[2]["WR-VERT"] == 0.2
    assert r.as_of("p", date(2025, 11, 1))[2]["WR-VERT"] == 0.6      # a 2025-season game reads the 2024-season record
    assert r.as_of("p", date(2026, 2, 28))[2]["WR-VERT"] == 0.6
    assert r.as_of("p", date(2026, 12, 1))[2]["WR-VERT"] == 0.9
    assert r.as_of("nobody", date(2026, 12, 1)) is None


def test_real_records_file_loads_with_three_effective_dates():
    r = npw.load_records()
    eff = {rec[0] for v in r.by_player.values() for rec in v}
    assert eff == {date(2024, 3, 1), date(2025, 3, 1), date(2026, 3, 1)}


def test_depth_snapshot_is_never_later_than_the_row_and_goes_stale():
    st = _state()
    assert st.snapshot("KC", NOW) is not None
    assert st.snapshot("KC", datetime(2026, 11, 1, 6, 59, tzinfo=UTC)) is None                       # the snapshot lands after the row: nothing known
    assert st.snapshot("KC", datetime(2026, 11, 11, 7, 0, tzinfo=UTC)) is not None                   # 10 days old still passes
    assert st.snapshot("KC", datetime(2026, 11, 11, 7, 1, tzinfo=UTC)) is None                       # older: unknown, not a stale leaf
    assert st.snapshot("ZZZ", NOW) is None


def test_a_lineup_span_keeps_the_age_clock_running_from_the_last_snapshot_seen():
    doc = _doc()
    doc["depth"]["KC"] = [["2026-10-01T07:00:00Z", ["KC1", "KC2", "KC3"], "2026-10-30T07:00:00Z"]]
    st = npw.WrState(doc, _records())
    assert st.snapshot("KC", NOW) is not None                                                         # same lineup seen on 10-30: 2 days old
    assert st.snapshot("KC", datetime(2026, 10, 15, tzinfo=UTC)) is not None                          # inside the span
    assert st.snapshot("KC", datetime(2026, 12, 1, tzinfo=UTC)) is None


def test_a_depth_snapshot_after_the_row_raises_pit_violation(monkeypatch):
    st = _state()
    monkeypatch.setattr(npw.bisect, "bisect_right", lambda a, x: len(a))     # force the impossible selection: the guard is the contract
    with pytest.raises(npw.PITViolation):
        st.snapshot("KC", datetime(2026, 11, 1, 6, 0, tzinfo=UTC))


def test_defence_uses_only_games_before_the_row_date():
    st = _state()
    floor = date(2025, 3, 1)
    day = date(2026, 9, 24)                                                         # games 09-10 and 09-17 only: below MIN_DEF_GAMES
    assert st.defence_dev("KC", day, floor) is None
    assert st.defence_dev("KC", date(2026, 9, 25), floor) is not None            # 09-10, 09-17, 09-24
    doc = _doc()
    doc["defence"]["KC"].append(["2026-11-01", 999.0])                             # a game ON the row date is not yet played
    a = npw.WrState(doc, _records()).defence_dev("KC", NOW.date(), floor)
    assert a == st.defence_dev("KC", NOW.date(), floor)


# --- (2) leaves ---------------------------------------------------------------------------------------------------------------

def test_mix_is_target_weighted_over_the_recorded_receivers():
    recs = npw.Records([_rec("a", 1.0, targets=300.0), _rec("b", 0.0, targets=100.0), _rec("c", 0.0, targets=100.0)])
    doc = _doc()
    doc["depth"]["KC"] = [["2026-10-30T07:00:00Z", ["a", "b", "c"], "2026-10-30T07:00:00Z"]]
    m = npw.WrState(doc, recs).mix("KC", NOW)
    assert m["n_rec"] == 3 and m["mix"]["WR-VERT"] == pytest.approx(300 / 500) and m["mix"]["WR-MID"] == pytest.approx(200 / 500)
    assert sum(m["mix"].values()) == pytest.approx(1.0)


def test_fewer_than_two_recorded_receivers_is_norec_and_unknown_depth_is_unknown():
    st = _state()
    assert st.parts("ARI", "KC", NOW)["off"] == "norec"
    assert st.parts("KC", "ARI", NOW)["off"] in ("vert_low", "vert_mid", "vert_high")
    assert st.leaf("ZZZ", "KC", NOW) == "unknown"
    assert st.leaf("KC", "ZZZ", NOW) == "unknown"                                  # unknown opponent defence
    assert st.leaf("ARI", "KC", NOW).startswith("norec|pd_")


def test_terciles_split_the_league_into_about_thirds():
    st = _state()
    leaves = [st.leaf(t, "KC", NOW) for t in TEAMS if t != "KC"]
    offs = [l.split("|")[0] for l in leaves]
    assert {"vert_low", "vert_mid", "vert_high", "norec"} == set(offs)
    n = [offs.count(k) for k in ("vert_low", "vert_mid", "vert_high")]
    assert max(n) - min(n) <= 4 and offs.count("norec") == 4
    pds = [st.parts("KC", t, NOW)["pd"] for t in TEAMS if t != "KC"]
    k = [pds.count(x) for x in npw.PD_LEAVES]
    assert min(k) >= 8 and set(pds) == set(npw.PD_LEAVES)
    assert all(l in npw.ALL_LEAVES for l in leaves)


def test_a_soft_defence_is_the_one_that_allows_more_yards():
    st = _state()
    mean = {t: sum(y for _, y in g) / len(g) for t, g in st.defence.items()}
    soft, stout = max(mean, key=mean.get), min(mean, key=mean.get)
    assert st.parts("KC", soft, NOW)["pd"] == "pd_soft" and st.parts("KC", stout, NOW)["pd"] == "pd_stout"


def test_shrinkage_equals_the_frozen_model_helper():
    import numpy as np
    from prediction_market_bot.pregame_shadow import passyds_model as pm
    assert (npw.HALFLIFE, npw.SHRINK_K) == (pm.HALFLIFE, pm.SHRINK_K)
    for vals, prior in (([250.0], 230.0), ([210.0, 260.0, 240.0, 300.0], 235.0), ([], 200.0)):
        assert npw.shrunk_mean(vals, prior) == pytest.approx(pm._shrunk(np.array(vals, float), prior))


def test_only_team_total_rows_get_a_leaf():
    st = _state()
    ts = NOW.isoformat()
    row = lambda ev, mk: {"event_ticker": ev, "market_ticker": mk, "ts_utc": ts}
    got = npw.wr_leaves(row("KXNFLTEAMTOTAL-26NOV01KCBUF", "KXNFLTEAMTOTAL-26NOV01KCBUF-KC25"), st)
    assert set(got) == {npw.NAME} and got[npw.NAME] == st.leaf("KC", "BUF", NOW)
    home = npw.wr_leaves(row("KXNFLTEAMTOTAL-26NOV01KCBUF", "KXNFLTEAMTOTAL-26NOV01KCBUF-BUF21"), st)
    assert home[npw.NAME] == st.leaf("BUF", "KC", NOW)                                   # each side reads its own offence
    for ev, mk in (("KXNFLTOTAL-26NOV01KCBUF", "KXNFLTOTAL-26NOV01KCBUF-45"), ("KXNFLSPREAD-26NOV01KCBUF", "KXNFLSPREAD-26NOV01KCBUF-KC3"),
                   ("KXNFLPASSYDS-26NOV01KCBUF", "KXNFLPASSYDS-26NOV01KCBUF-KCMAHOMES15-250"), ("KXNBATOTAL-26NOV01NYKBOS", "KXNBATOTAL-26NOV01NYKBOS-220"),
                   ("KXNFLTEAMTOTAL-garbage", "KXNFLTEAMTOTAL-garbage-KC3")):
        assert npw.wr_leaves(row(ev, mk), st) is None


def test_kalshi_codes_map_to_the_state_teams():
    st = _state()
    r = {"event_ticker": "KXNFLTEAMTOTAL-26NOV01LARJAC", "market_ticker": "KXNFLTEAMTOTAL-26NOV01LARJAC-LAR24", "ts_utc": NOW.isoformat()}
    assert npw.wr_leaves(r, st)[npw.NAME] == st.leaf("LA", "JAX", NOW) != "unknown"


def test_no_state_file_means_unknown_not_an_error(tmp_path, monkeypatch):
    monkeypatch.setenv("PAM_WR_STATE_DIR", str(tmp_path))
    npw._LOADED.clear()
    assert npw.load_state() is None
    r = {"event_ticker": "KXNFLTEAMTOTAL-26NOV01KCBUF", "market_ticker": "KXNFLTEAMTOTAL-26NOV01KCBUF-KC25", "ts_utc": NOW.isoformat()}
    assert npw.wr_leaves(r) == {npw.NAME: "unknown"}
    (tmp_path / "state.json").write_text("{not json")
    assert npw.load_state() is None
    (tmp_path / "state.json").write_text(json.dumps({**_doc(), "schema": 99}))
    assert npw.load_state() is None


# --- (4)/(5) the flag changes no arm, no order, no model_p -----------------------------------------------------------------------

BASE = {"horizon_hours_to_start": 1.0, "half_spread": 0.02, "p_yes": 0.5, "run_id": "r1", "sport": "NFL", "start_time_utc": "2026-11-01T18:00:00+00:00"}


def _tt(band, mid, prev, suffix="KC25"):
    ev = "KXNFLTEAMTOTAL-26NOV01KCBUF"
    return dict(BASE, market_type="NFL_TEAM_TOTAL", band=band, event_ticker=ev, market_ticker=f"{ev}-{suffix}", yes_bid=round(mid - 0.02, 4),
                yes_ask=round(mid + 0.02, 4), mid=mid, prev_mid=prev, ts_utc=NOW.isoformat())


def _other(mt, series, band, mid, prev, suffix):
    ev = f"{series}-26NOV01KCBUF"
    return dict(BASE, market_type=mt, band=band, event_ticker=ev, market_ticker=f"{ev}-{suffix}", yes_bid=round(mid - 0.02, 4),
                yes_ask=round(mid + 0.02, 4), mid=mid, prev_mid=prev, ts_utc=NOW.isoformat())


ROWS = [_tt("T2", 0.22, 0.27), _tt("T2", 0.08, 0.08), _tt("T3", 0.22, 0.17, "BUF21"),
        _other("NFL_GAME_TOTAL", "KXNFLTOTAL", "T2", 0.08, 0.08, "45"), _other("NFL_SPREAD", "KXNFLSPREAD", "T2", 0.22, 0.27, "KC3"),
        _other("NFL_MONEYLINE", "KXNFLGAME", "T2", 0.5, 0.5, "KC")]
IDS = [f"{r['market_type']}-{r['band']}-{r['mid']}-{r['market_ticker'].rsplit('-', 1)[1]}" for r in ROWS]
SERIES = {r["market_ticker"]: r["market_ticker"].split("-", 1)[0] for r in ROWS}
TESTED = {"weather": "benign", "matchup_total": "mu_mid", "matchup_side": "mu_mid"}
MAY_DIFFER = {"filters_fired", "filters_n", "split_untested_n", "filter_leaves"}


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    for k in ("PM_NFL_PAM_WR_SPLITS", "PM_NFL_COVERAGE_SPLITS", "PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    monkeypatch.setattr(fsup, "nfl_adapter", lambda row, providers=None: (dict(TESTED), None))   # the weather / matchup providers need the box


def _supply():
    return fsup.FilterSupply(pam_wr_state=_state())


def _routed(row, on, monkeypatch):
    monkeypatch.setenv("PM_NFL_PAM_WR_SPLITS", "on") if on else monkeypatch.delenv("PM_NFL_PAM_WR_SPLITS", raising=False)
    monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    sr._SEEN.clear()
    flt, note = _supply().for_row(row)
    return {**row, **router_fields(row, SERIES[row["market_ticker"]], prev_mid=row.get("prev_mid"), filters=flt, filters_note=note)}, flt


def test_flag_off_supply_output_is_byte_identical_to_the_adapter(monkeypatch):
    for r in ROWS:
        assert _supply().for_row(r) == (TESTED, None)
        monkeypatch.setenv("PM_NFL_PAM_WR_SPLITS", "0")
        assert _supply().for_row(r) == (TESTED, None)


def test_flag_on_adds_only_the_nflwr_name_on_team_totals_and_never_overwrites(monkeypatch):
    monkeypatch.setenv("PM_NFL_PAM_WR_SPLITS", "on")
    for r in ROWS:
        flt, note = _supply().for_row(r)
        assert note is None and {k: v for k, v in flt.items() if not k.startswith("nflwr_")} == TESTED
        wr = {k: v for k, v in flt.items() if k.startswith("nflwr_")}
        if SERIES[r["market_ticker"]] == "KXNFLTEAMTOTAL":
            assert set(wr) == {npw.NAME} and wr[npw.NAME] in npw.ALL_LEAVES
        else:
            assert wr == {}
    nba = {"sport": "NBA", "event_ticker": "KXNBATOTAL-26NOV01NYKBOS", "market_ticker": "KXNBATOTAL-26NOV01NYKBOS-220", "ts_utc": NOW.isoformat()}
    assert (_supply()._with_nfl_pam_wr(nba, ({"a": "b"}, None))[0]) == {"a": "b"}


def test_adapter_failure_or_no_filters_or_no_state_leaves_the_supply_output_alone(monkeypatch, tmp_path):
    monkeypatch.setenv("PM_NFL_PAM_WR_SPLITS", "on")
    assert _supply()._with_nfl_pam_wr(ROWS[0], (None, "not_wired")) == (None, "not_wired")
    monkeypatch.setenv("PAM_WR_STATE_DIR", str(tmp_path))
    npw._LOADED.clear()
    out, _ = fsup.FilterSupply().for_row(ROWS[0])
    assert out == {**TESTED, npw.NAME: "unknown"}                                       # no state file on the box: a counted unknown, nothing else


@pytest.mark.parametrize("row", ROWS, ids=IDS)
def test_router_decision_is_identical_with_the_flag_on(row, monkeypatch):
    off, f_off = _routed(row, False, monkeypatch)
    on, f_on = _routed(row, True, monkeypatch)
    ro, rn = off["router"], on["router"]
    assert {k for k in set(ro) | set(rn) if ro.get(k) != rn.get(k)} <= MAY_DIFFER
    for k in ("arm", "side", "branch", "leaf_id", "reason", "split_kept", "split_conflict", "arm_pre_split", "split_path"):
        assert ro[k] == rn[k], k
    assert off["router_candidates"] == on["router_candidates"]
    assert rn["split_kept"] == [] and set(ro["filters_fired"]) <= set(rn["filters_fired"])
    wr = {k: v for k, v in f_on.items() if k.startswith("nflwr_")}
    assert not any(k.startswith("nflwr_") for k in f_off)
    if wr:
        assert rn["filter_leaves"] == wr and "filter_leaves" not in ro or ro.get("filter_leaves") == {}
        assert rn["split_untested_n"] >= ro["split_untested_n"]                          # looked up as untested, nothing else
    assert not any(k.startswith("nflwr_") for k in rn.get("split_kept", []))


class _Venue:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id="oid-1", error=None)


@pytest.fixture
def venue(tmp_path, monkeypatch):
    sw = {"ARM_ORDERS": "on"}
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: sw.get(n))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: None)
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(action="SUBMIT", mid_price=mid, reason="ok", meta={}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    return SimpleNamespace(tmp=tmp_path)


def _order(row, on, monkeypatch, venue, tag):
    routed, _ = _routed(row, on, monkeypatch)
    client = _Venue()
    return ao.act(routed, client, log=venue.tmp / f"{tag}.jsonl"), client.calls


@pytest.mark.parametrize("row", ROWS, ids=IDS)
def test_order_the_venue_receives_is_identical_with_the_flag_on(row, monkeypatch, venue):
    r_off, calls_off = _order(row, False, monkeypatch, venue, "off")
    r_on, calls_on = _order(row, True, monkeypatch, venue, "on")
    assert calls_off == calls_on                                                          # same venue calls (none: NFL per-leaf arm orders are parked, EXP-W110.5)
    assert r_off["event"] == r_on["event"] and r_off["reason"] == r_on["reason"]
    ff_off, ff_on = r_off["split_path"].pop("filters_fired", []), r_on["split_path"].pop("filters_fired", [])
    r_off.pop("submit_ts_utc", None), r_on.pop("submit_ts_utc", None)
    assert set(ff_off) <= set(ff_on) and r_off == r_on


# --- passing-yards row -----------------------------------------------------------------------------------------------------------

class _RT:
    def fields(self, m, now):
        return {"model_p": 0.41, "model_id": "passyds_strike_v1", "model_sha256": "x", "model_status": "ok", "model_mu": 251.0,
                "factor_inputs": {"qb_shrunk": 250.0, "opp_dev": 3.0, "home": 1.0, "qb_team": "KC", "opp": "BUF"}, "factor_as_of": {}}


def test_passing_yards_row_is_identical_with_the_flag_off_and_model_p_untouched_with_it_on(monkeypatch):
    from prediction_market_bot.pregame_shadow import passyds_model as pm
    monkeypatch.setattr(pm, "_RT", _RT())
    monkeypatch.delenv("PM_PAM_NFL_LOG", raising=False)
    m = {"event_ticker": "KXNFLPASSYDS-26NOV01KCBUF", "floor_strike": 249.5}
    off = pm.model_fields(m, NOW)
    assert "pam_wr" not in off and off == _RT().fields(m, NOW)                                # byte-identical to before the wave
    monkeypatch.setenv("PM_NFL_PAM_WR_SPLITS", "on")
    monkeypatch.setattr(npw, "load_state", lambda *a, **k: _state())
    on = pm.model_fields(m, NOW)
    assert {k: v for k, v in on.items() if k != "pam_wr"} == off
    f = on["pam_wr"]
    assert f["status"] == "ok" and f["split"] == npw.NAME and f["leaf"] == _state().leaf("KC", "BUF", NOW) and f["leaf"] in npw.ALL_LEAVES
    assert f["depth_dt"] == "2026-11-01T07:00:00+00:00" and f["state_built_utc"] == "2026-11-01T08:00:00Z"


def test_passyds_field_degrades_to_unknown_never_raises(monkeypatch):
    assert npw.passyds_field(None, NOW)["status"] == "unknown"
    assert npw.passyds_field({"qb_team": "KC", "opp": "BUF"}, NOW, state=_state())["status"] == "ok"
    monkeypatch.setattr(npw, "load_state", lambda *a, **k: None)
    assert npw.passyds_field({"qb_team": "KC", "opp": "BUF"}, NOW) == {"status": "unknown", "reason": "no_state"}
    class Boom:
        def parts(self, *a):
            raise RuntimeError("x")
    assert npw.passyds_field({"qb_team": "KC", "opp": "BUF"}, NOW, state=Boom())["status"] == "error"


def test_snapshot_job_reads_only_the_logging_switches_and_the_cron_line_is_untouched():
    src = (REPO / "scripts" / "passyds_prekickoff_snapshot.py").read_text()
    assert "load_logging_switches()" in src and "refresh_state" in src
    cron = (REPO / "deploy" / "cron.passyds_prekickoff").read_text()
    assert "demo_fill.env" not in cron and "PM_NFL_PAM_WR_SPLITS" not in cron


# --- (6) wiring ----------------------------------------------------------------------------------------------------------------

def test_candidate_leaves_and_weekly_reader_carry_the_new_name():
    f = {**TESTED, npw.NAME: "vert_high|pd_soft"}
    assert fsup.candidate_leaves(f) == {npw.NAME: "vert_high|pd_soft"}
    assert split_leaves_of({"router": {"filter_leaves": fsup.candidate_leaves(f)}}) == {f"filter.{npw.NAME}": "vert_high|pd_soft"}
    assert split_leaves_of({"router": {"filter_leaves": {npw.NAME: "unknown"}}}) == {f"filter.{npw.NAME}": "unknown"}
    assert split_leaves_of({"router": {"filter_leaves": {npw.NAME: "norec|unknown"}}}) == {f"filter.{npw.NAME}": "unknown"}   # a composite with an unknown pools at the parent
    assert {l for l in npw.ALL_LEAVES} == {f"{o}|{p}" for o in npw.OFF_LEAVES for p in npw.PD_LEAVES} and len(npw.ALL_LEAVES) == 12


def test_switch_is_precommitted_off_and_in_the_logging_loader(tmp_path):
    from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS, load_logging_switches
    assert npw.FLAG in LOGGING_KEYS
    env = (REPO / "deploy" / "demo_fill.env").read_text().splitlines()
    assert "#PM_NFL_PAM_WR_SPLITS=on" in env and not any(ln.startswith("PM_NFL_PAM_WR_SPLITS") for ln in env)
    assert not npw.pam_wr_splits_on()
    f = tmp_path / "e.env"
    f.write_text("PM_NFL_PAM_WR_SPLITS=on\nARM_ORDERS=on\n")
    got = {}
    assert load_logging_switches(f, got) == {"PM_NFL_PAM_WR_SPLITS": "on"} and "ARM_ORDERS" not in got


# --- (7) builder on synthetic parquets -------------------------------------------------------------------------------------------

def test_builder_reduces_depth_charts_and_defence_games(tmp_path):
    import pandas as pd
    from prediction_market_bot.decision_trees import nfl_pam_wr_build as b
    d = pd.DataFrame([
        {"dt": "2026-10-30T07:00:00Z", "team": "KC", "gsis_id": g, "pos_abb": "WR", "pos_rank": r} for g, r in (("a", 1), ("b", 2), ("c", 3), ("d", 4))
    ] + [{"dt": "2026-10-30T07:00:00Z", "team": "KC", "gsis_id": "a", "pos_abb": "WR", "pos_rank": 3},          # a repeat in another formation group
         {"dt": "2026-10-30T07:00:00Z", "team": "KC", "gsis_id": "z", "pos_abb": "TE", "pos_rank": 1}]
        + [{"dt": "2026-10-31T07:00:00Z", "team": "KC", "gsis_id": g, "pos_abb": "WR", "pos_rank": r} for g, r in (("a", 1), ("b", 2), ("c", 3))]
        + [{"dt": "2026-11-01T07:00:00Z", "team": "KC", "gsis_id": g, "pos_abb": "WR", "pos_rank": r} for g, r in (("b", 1), ("a", 2), ("c", 3))])
    p = tmp_path / "depth.parquet"
    d.to_parquet(p)
    out = b.depth_wr(p)
    assert out == {"KC": [["2026-10-30T07:00:00Z", ["a", "b", "c"], "2026-10-31T07:00:00Z"], ["2026-11-01T07:00:00Z", ["b", "a", "c"], "2026-11-01T07:00:00Z"]]}
    ws = pd.DataFrame([{"position": "QB", "season_type": "REG", "game_id": "g1", "opponent_team": "BUF", "passing_yards": 200},
                       {"position": "QB", "season_type": "REG", "game_id": "g1", "opponent_team": "BUF", "passing_yards": 40},
                       {"position": "WR", "season_type": "REG", "game_id": "g1", "opponent_team": "BUF", "passing_yards": 0},
                       {"position": "QB", "season_type": "POST", "game_id": "g2", "opponent_team": "BUF", "passing_yards": 500}])
    sp, gp = tmp_path / "w.parquet", tmp_path / "g.parquet"
    ws.to_parquet(sp)
    pd.DataFrame([{"game_id": "g1", "gameday": "2026-10-04"}, {"game_id": "g2", "gameday": "2027-01-10"}]).to_parquet(gp)
    assert b.defence_games([sp], gp) == {"BUF": [["2026-10-04", 240.0]]}
    doc = {"schema": 1, "built_utc": "x", "depth": out, "defence": {"BUF": [["2026-10-04", 240.0]]}}
    path = b.write_state(doc, tmp_path / "s" / "state.json")
    assert json.loads(path.read_text()) == doc and not list((tmp_path / "s").glob("*.part"))


def test_refresh_state_is_fresh_when_young_and_never_raises(tmp_path, monkeypatch):
    from prediction_market_bot.decision_trees import nfl_pam_wr_build as b
    monkeypatch.setenv("PAM_WR_STATE_DIR", str(tmp_path))
    (tmp_path / "state.json").write_text("{}")
    assert b.refresh_state() == {"state": "fresh"}
    monkeypatch.setattr(b, "build", lambda **k: (_ for _ in ()).throw(OSError("offline")))
    r = b.refresh_state(max_age_s=-1.0)
    assert r["state"] == "error" and "OSError" in r["reason"]
    assert (tmp_path / "state.json").read_text() == "{}"                                      # the previous file stays


# --- (8) memory ----------------------------------------------------------------------------------------------------------------

def test_memory_on_a_full_league_slate_is_far_below_the_limit():
    st = _state()
    kal = {"LA": "LAR", "JAX": "JAC"}.get                                                  # Kalshi writes LAR / JAC; nflverse (the state) LA / JAX
    rows = [{"event_ticker": f"KXNFLTEAMTOTAL-26NOV01{kal(a, a)}{kal(h, h)}", "market_ticker": f"KXNFLTEAMTOTAL-26NOV01{kal(a, a)}{kal(h, h)}-{kal(t, t)}{20 + k}",
             "ts_utc": (NOW + timedelta(minutes=m)).isoformat()}
            for a, h in zip(TEAMS[::2], TEAMS[1::2]) for t in (a, h) for k in range(4) for m in range(0, 180, 20)]
    tracemalloc.start()
    for r in rows:
        assert npw.wr_leaves(r, st)[npw.NAME] in npw.ALL_LEAVES
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert peak < 2 * 1024 * 1024, peak
