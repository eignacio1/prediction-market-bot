"""W144.1: NFL coverage / pressure candidate splits (PM_NFL_COVERAGE_SPLITS, default OFF; PREREG 12_EXPLORATORY/nfl_coverage_splits/PREREG.md).

Pinned: (1) point in time -- the latest capture known at the row's time, never a later one (PITViolation), none / stale -> unknown;
(2) shrinkage and tercile arithmetic on a synthetic 32-team store; (3) flag OFF: the supply's output is byte-identical to nfl_adapter's;
(4) flag ON: only ``nflcov_*`` names are added, the router's arm / side / leaf / split verdict and the logged arm record is equal and the venue gets no
order either way (NFL per-leaf arm orders are parked, EXP-W110.5; the router test uses rows that reach REAL arms); (5) the leaves are reachable by the weekly evidence reader."""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import nfl_coverage_splits as ncs
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.evidence.weekly import split_leaves_of
from prediction_market_bot.decision_trees.shadow_route import router_fields

REPO = Path(__file__).resolve().parents[1]
UTC = timezone.utc
NAMES = sorted(ncs.TEAM_CODE)
T0 = datetime(2026, 10, 27, 21, 41, tzinfo=UTC)          # a Tuesday capture


def _doc(card, known, col_vals, seed):
    rng = random.Random(seed)
    rows = [{"team": n, "values": {c: round(rng.gauss(m, sd), 1) for c, (m, sd) in col_vals.items()}} for n in NAMES]
    return {"card": card, "fetched_at": known.isoformat(), "as_of": (known - timedelta(hours=9)).isoformat(), "rows": rows}


def _store(weeks=4, start=T0):
    st = {}
    for card, cols in ((ncs.CARD_COVERAGE, {ncs.COL_MAN: (35.0, 8.0)}), (ncs.CARD_DLINE, {ncs.COL_DPRESS: (37.0, 4.0)}),
                       (ncs.CARD_OLINE, {ncs.COL_OPRESS: (37.0, 4.0)})):
        st[card] = [ncs.parse_snapshot(card, _doc(card, start + timedelta(days=7 * w), cols, 100 * w + sum(map(ord, card)))) for w in range(weeks)]
    return st


def _row(ts, ev="KXNFLTOTAL-26NOV01KCBUF", **kw):
    return dict({"event_ticker": ev, "market_ticker": ev + "-45", "ts_utc": ts}, **kw)


# --- (1) point in time ---------------------------------------------------------------------------------------------------------

def test_row_sees_latest_capture_known_at_its_time_never_a_later_one():
    st = _store()
    snaps = st[ncs.CARD_DLINE]
    assert ncs.snapshot_as_of(snaps, T0 + timedelta(days=3)) is snaps[0]
    assert ncs.snapshot_as_of(snaps, T0 + timedelta(days=7, seconds=1)) is snaps[1]
    assert ncs.snapshot_as_of(snaps, T0) is snaps[0]                       # known_utc == row time is known
    assert ncs.snapshot_as_of(snaps, T0 - timedelta(seconds=1)) is None   # the capture lands after the row: nothing known


def test_use_snapshot_raises_pit_violation_for_a_later_capture():
    s = _store()[ncs.CARD_DLINE][1]
    with pytest.raises(ncs.PITViolation):
        ncs.use_snapshot(s, s.known_utc - timedelta(seconds=1))
    assert ncs.use_snapshot(s, s.known_utc) is s


def test_no_capture_or_stale_capture_is_unknown_not_scored():
    st = _store(weeks=1)
    early = ncs.coverage_leaves(_row((T0 - timedelta(days=1)).isoformat()), st)
    assert set(early.values()) == {"unknown"}
    stale = ncs.coverage_leaves(_row((T0 + timedelta(days=ncs.MAX_AGE_DAYS + 0.1)).isoformat()), st)
    assert set(stale.values()) == {"unknown"}
    fresh = ncs.coverage_leaves(_row((T0 + timedelta(days=5)).isoformat()), st)
    assert "unknown" not in fresh.values() and set(fresh) == {"nflcov_pressure@total", "nflcov_man@total"}


def test_row_time_changes_the_leaf_only_through_a_newer_capture():
    st = _store(weeks=6)
    ev = "KXNFLTOTAL-26NOV01KCBUF"
    seen = {ncs.coverage_leaves(_row((T0 + timedelta(days=d, hours=h)).isoformat(), ev), st)["nflcov_pressure@total"]
            for d in (0, 1, 2, 3, 4, 5, 6) for h in (0, 12)}
    assert len(seen) == 1                                                  # same week -> same capture -> same leaf


def test_snapshot_parse_rejects_a_malformed_table():
    d = _doc(ncs.CARD_DLINE, T0, {ncs.COL_DPRESS: (37.0, 4.0)}, 1)
    assert ncs.parse_snapshot(ncs.CARD_DLINE, d) is not None
    d["rows"] = d["rows"][:10]
    assert ncs.parse_snapshot(ncs.CARD_DLINE, d) is None
    assert ncs.parse_snapshot(ncs.CARD_DLINE, {"rows": []}) is None


def test_load_store_reads_files_and_skips_bad_ones(tmp_path):
    for card, col in ((ncs.CARD_COVERAGE, ncs.COL_MAN), (ncs.CARD_DLINE, ncs.COL_DPRESS), (ncs.CARD_OLINE, ncs.COL_OPRESS)):
        (tmp_path / card).mkdir()
        (tmp_path / card / "20261027T214102Z.json").write_text(json.dumps(_doc(card, T0, {col: (35.0, 6.0)}, 7)))
        (tmp_path / card / "20261103T214102Z.json").write_text("{not json")
    st = ncs.load_store(str(tmp_path))
    assert all(len(v) == 1 for v in st.values())
    assert ncs.coverage_leaves(_row((T0 + timedelta(days=1)).isoformat()), st)["nflcov_man@total"] != "unknown"
    assert ncs.load_store(str(tmp_path / "missing")) == {c: [] for c in st}


# --- (2) arithmetic ------------------------------------------------------------------------------------------------------------

def test_shrink_constants_follow_the_index_entry_reliabilities():
    assert ncs.K_SHRINK["man"] == pytest.approx(6 * 0.21 / 0.79)
    assert ncs.K_SHRINK["pressure"] == pytest.approx(6 * 0.69 / 0.31)
    assert ncs.games_played(datetime(2026, 9, 11, tzinfo=UTC)) == 1        # clipped to >= 1
    assert ncs.games_played(datetime(2026, 11, 17, tzinfo=UTC)) == 9
    assert ncs.games_played(datetime(2027, 3, 1, tzinfo=UTC)) == 18


def test_terciles_split_the_league_and_swapping_home_away_flips_the_side_leaf():
    st = _store(weeks=1)
    s = ncs.state_for((T0 + timedelta(days=1)).isoformat(), st)
    codes = sorted(s.man)
    import itertools
    count = {}
    for h, a in itertools.permutations(codes, 2):
        for k, v in s.leaves(h, a).items():
            count[(k, v)] = count.get((k, v), 0) + 1
            if k == "nflcov_pressure@side":
                flip = {"home_edge": "away_edge", "away_edge": "home_edge", "even": "even"}
                assert s.leaves(a, h)[k] == flip[v]
            if k == "nflcov_pressure@total":
                assert s.leaves(a, h)[k] == v                              # a game environment does not depend on who is home
    assert set(count) == {(k, leaf) for k, ls in ncs.ALL_LEAVES.items() for leaf in ls}
    for k, ls in ncs.ALL_LEAVES.items():
        n = [count[(k, leaf)] for leaf in ls]
        assert max(n) - min(n) <= 0.1 * sum(n)                             # about thirds


def test_a_team_missing_from_the_table_is_unknown():
    st = _store(weeks=1)
    s = ncs.state_for((T0 + timedelta(days=1)).isoformat(), st)
    assert set(s.leaves("KC", "ZZZ").values()) == {"unknown"}


def test_only_nfl_game_series_get_leaves():
    st = _store(weeks=1)
    ts = (T0 + timedelta(days=1)).isoformat()
    assert set(ncs.coverage_leaves(_row(ts, "KXNFLSPREAD-26NOV01KCBUF"), st)) == {"nflcov_pressure@side"}
    assert set(ncs.coverage_leaves(_row(ts, "KXNFLGAME-26NOV01KCBUF"), st)) == {"nflcov_pressure@side"}
    assert ncs.coverage_leaves(_row(ts, "KXNFLPASSYDS-26NOV01KCBUF"), st) is None
    assert ncs.coverage_leaves(_row(ts, "KXNBATOTAL-26NOV01NYKBOS"), st) is None
    assert ncs.coverage_leaves(_row(ts, "KXNFLTOTAL-garbage"), st) is None


# --- (3)/(4) the flag changes no arm and no order --------------------------------------------------------------------------------

BASE = {"horizon_hours_to_start": 1.0, "half_spread": 0.02, "p_yes": 0.5, "run_id": "r1", "sport": "NFL",
        "start_time_utc": "2026-11-01T18:00:00+00:00"}
TS = (T0 + timedelta(days=4, hours=15)).isoformat()


def _nfl_row(mt, series, band, mid, prev, suffix="KC"):
    ev = f"{series}-26NOV01KCBUF"
    return dict(BASE, market_type=mt, band=band, event_ticker=ev, market_ticker=f"{ev}-{suffix}", yes_bid=round(mid - 0.02, 4),
                yes_ask=round(mid + 0.02, 4), mid=mid, prev_mid=prev, ts_utc=TS)


# every row but the moneyline reaches a REAL arm under the shipped NFL leaf map (test_fixture_rows_place_real_orders)
ROWS = [
    _nfl_row("NFL_GAME_TOTAL", "KXNFLTOTAL", "T2", 0.08, 0.08),       # RIDE
    _nfl_row("NFL_GAME_TOTAL", "KXNFLTOTAL", "T2", 0.22, 0.17),       # FADE
    _nfl_row("NFL_GAME_TOTAL", "KXNFLTOTAL", "T3", 0.08, 0.13),       # MOMENTUM
    _nfl_row("NFL_TEAM_TOTAL", "KXNFLTEAMTOTAL", "T2", 0.22, 0.27),   # MOMENTUM
    _nfl_row("NFL_TEAM_TOTAL", "KXNFLTEAMTOTAL", "T2", 0.08, 0.08),   # RIDE
    _nfl_row("NFL_SPREAD", "KXNFLSPREAD", "T2", 0.22, 0.27),          # FADE
    _nfl_row("NFL_SPREAD", "KXNFLSPREAD", "T3", 0.08, 0.08),          # RIDE
    _nfl_row("NFL_MONEYLINE", "KXNFLGAME", "T2", 0.5, 0.5),           # NO_BET in v1 (a moneyline reaches no arm)
]
IDS = [f"{r['market_type']}-{r['band']}-{r['mid']}" for r in ROWS]
SERIES = {r["market_ticker"]: r["market_ticker"].split("-", 1)[0] for r in ROWS}
TESTED = {"weather": "benign", "matchup_total": "mu_mid", "matchup_side": "mu_mid"}
MAY_DIFFER = {"filters_fired", "filters_n", "split_untested_n", "filter_leaves"}


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    for k in ("PM_NFL_COVERAGE_SPLITS", "PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    monkeypatch.setattr(fsup, "nfl_adapter", lambda row, providers=None: (dict(TESTED), None))   # the weather / matchup providers need the box
    ncs._STATE.clear()


def _supply():
    return fsup.FilterSupply(coverage_store=_store())


def _routed(row, on, monkeypatch):
    monkeypatch.setenv("PM_NFL_COVERAGE_SPLITS", "on") if on else monkeypatch.delenv("PM_NFL_COVERAGE_SPLITS", raising=False)
    monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    sr._SEEN.clear()
    flt, note = _supply().for_row(row)
    return {**row, **router_fields(row, SERIES[row["market_ticker"]], prev_mid=row.get("prev_mid"), filters=flt, filters_note=note)}, flt


def test_flag_off_supply_output_is_byte_identical_to_the_adapter(monkeypatch):
    for r in ROWS:
        assert _supply().for_row(r) == (TESTED, None)
        monkeypatch.setenv("PM_NFL_COVERAGE_SPLITS", "0")
        assert _supply().for_row(r) == (TESTED, None)


def test_flag_on_adds_only_nflcov_names_and_never_overwrites(monkeypatch):
    monkeypatch.setenv("PM_NFL_COVERAGE_SPLITS", "on")
    for r in ROWS:
        flt, note = _supply().for_row(r)
        assert note is None and {k: v for k, v in flt.items() if not k.startswith("nflcov_")} == TESTED
        assert set(k for k in flt if k.startswith("nflcov_")) == set(ncs.CELLS[SERIES[r["market_ticker"]]])
        assert all(v != "unknown" for k, v in flt.items() if k.startswith("nflcov_"))
    nba = {"sport": "NBA", "event_ticker": "KXNBATOTAL-26NOV01NYKBOS", "market_ticker": "KXNBATOTAL-26NOV01NYKBOS-220", "ts_utc": TS}
    assert not any(k.startswith("nflcov_") for k in (fsup.FilterSupply(coverage_store=_store())._with_nfl_coverage(nba, ({"a": "b"}, None))[0] or {}))


def test_adapter_failure_or_no_filters_leaves_the_supply_output_alone(monkeypatch):
    monkeypatch.setenv("PM_NFL_COVERAGE_SPLITS", "on")
    assert _supply()._with_nfl_coverage(ROWS[0], (None, "nfl_weather_forecast_and_matchup_book_not_wired")) == (None, "nfl_weather_forecast_and_matchup_book_not_wired")
    boom = fsup.FilterSupply(coverage_store={"x": [SimpleNamespace(known_utc=T0 + timedelta(days=99))]})
    assert boom._with_nfl_coverage(ROWS[0], (dict(TESTED), None)) == ({**TESTED, "nflcov_pressure@total": "unknown", "nflcov_man@total": "unknown"}, None)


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
    cov = {k: v for k, v in f_on.items() if k.startswith("nflcov_")}
    assert cov and not any(k.startswith("nflcov_") for k in f_off)
    assert rn["filter_leaves"] == cov and "filter_leaves" not in ro or ro.get("filter_leaves") == {}
    assert not any(k.startswith("nflcov_") for k in ro.get("split_kept", []))
    assert rn["split_untested_n"] >= ro["split_untested_n"]                # the new names are looked up as untested, nothing else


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
    assert calls_off == calls_on == []                                     # NFL per-leaf arm orders are parked (EXP-W110.5): no venue call either way
    assert r_off["event"] == r_on["event"] == "arm_skip" and r_off["reason"] == r_on["reason"]
    ff_off, ff_on = r_off["split_path"].pop("filters_fired", []), r_on["split_path"].pop("filters_fired", [])
    r_off.pop("submit_ts_utc", None), r_on.pop("submit_ts_utc", None)
    assert set(ff_off) <= set(ff_on) and r_off == r_on


# --- (5) wiring ----------------------------------------------------------------------------------------------------------------

def test_candidate_leaves_and_weekly_reader_carry_the_new_names(monkeypatch):
    f = {**TESTED, "nflcov_pressure@total": "press_high", "nflcov_man@total": None}
    assert fsup.candidate_leaves(f) == {"nflcov_pressure@total": "press_high", "nflcov_man@total": "unknown"}
    row = {"router": {"filter_leaves": fsup.candidate_leaves(f)}}
    assert split_leaves_of(row) == {"filter.nflcov_pressure@total": "press_high", "filter.nflcov_man@total": "unknown"}


def test_switch_is_precommitted_off_and_in_the_logging_loader():
    from prediction_market_bot.decision_trees.logging_switches import LOGGING_KEYS
    assert ncs.FLAG in LOGGING_KEYS
    env = (REPO / "deploy" / "demo_fill.env").read_text().splitlines()
    assert "#PM_NFL_COVERAGE_SPLITS=on" in env and not any(ln.startswith("PM_NFL_COVERAGE_SPLITS") for ln in env)
    assert not ncs.coverage_splits_on()


def test_registered_cells_and_leaves_are_consistent():
    assert set(ncs.CELLS) == {"KXNFLTOTAL", "KXNFLTEAMTOTAL", "KXNFLSPREAD", "KXNFLGAME"}
    assert {n for ns in ncs.CELLS.values() for n in ns} == set(ncs.ALL_LEAVES)
    assert sum(len(v) for v in ncs.ALL_LEAVES.values()) == 9
