"""W141.1: the three logging switches (PM_FILTER_LEAVES, PM_PAM_SPLITS, PM_ARCHIVE_SPLITS) change NO order.

Proof shape: one fixed fixture of routed rows (NHL total with a real PAM engine + provider, NBA game / total / player prop with the real
NBA percentile table and PAM / archive engines that have no roster provider), pushed through the filter supply -> router_fields ->
arm_orders.act with the flags OFF and ON. Compared: every router field except the ones that are SUPPOSED to change, and the order the
fake venue receives (ticker, side, size, price, client order id) plus every field of the logged order record except split_path.filters_fired.
Also pinned: the env lines are in deploy/demo_fill.env commented out; weekly.split_leaves_of reads the logged leaves, and a composite
leaf with an unknown component pools as unknown (it is not a scored leaf)."""
import json
import os
import re
from pathlib import Path
from types import SimpleNamespace

import pytest

from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import archive_splits as asp
from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees.evidence.weekly import split_leaves_of
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.shadow_route import router_fields
from tests.test_w138_2_leaf_logging import ENG as NHL_ENG  # a real PamSplits over synthetic NHL goalie / forward records

REPO = Path(__file__).resolve().parents[1]
FLAGS = ("PM_FILTER_LEAVES", "PM_PAM_SPLITS", "PM_ARCHIVE_SPLITS")
# router keys the flags are allowed to move: the fired list / count of filters (candidate leaf values enter ``filters``), the untested count of
# the split lookup, and the new filter_leaves key itself. Everything else, the arm / side / leaf / split verdict included, must be equal.
MAY_DIFFER = {"filters_fired", "filters_n", "split_untested_n", "filter_leaves"}

BASE = {"horizon_hours_to_start": 1.0, "half_spread": 0.02, "p_yes": 0.5, "run_id": "r1"}


def _row(sport, mt, series, ev, ts, band, mid, prev, suffix="1"):
    return dict(BASE, sport=sport, market_type=mt, band=band, event_ticker=ev, market_ticker=f"{ev}-{suffix}", yes_bid=round(mid - 0.02, 4),
                yes_ask=round(mid + 0.02, 4), mid=mid, prev_mid=prev, ts_utc=ts)


NHL_EV, NBA_EV, NBA_TS = "KXNHLTOTAL-26NOV12BOSTOR", "-26DEC05NYKBOS", "2026-12-05T18:00:00+00:00"
# every row below routes to a REAL arm under the shipped leaf map (checked in test_fixture_rows_place_real_orders): a NO_BET row would prove nothing about size / price
ROWS = [
    _row("NHL", "NHL_GAME_TOTAL", "KXNHLTOTAL", NHL_EV, "2026-11-12T20:00:00+00:00", "T2", 0.14, 0.09),            # RIDE
    _row("NHL", "NHL_GAME_TOTAL", "KXNHLTOTAL", NHL_EV, "2026-11-12T20:00:00+00:00", "T2", 0.22, 0.22, "2"),       # FADE
    _row("NHL", "NHL_GAME_TOTAL", "KXNHLTOTAL", NHL_EV, "2026-11-12T20:00:00+00:00", "T2", 0.38, 0.33, "3"),       # MOMENTUM
    _row("NBA", "NBA_GAME_TOTAL", "KXNBATOTAL", "KXNBATOTAL" + NBA_EV, NBA_TS, "T2", 0.14, 0.09),                 # MOMENTUM
    _row("NBA", "NBA_SPREAD", "KXNBASPREAD", "KXNBASPREAD" + NBA_EV, NBA_TS, "T2", 0.14, 0.09),                   # RIDE
    _row("NBA", "NBA_TEAM_TOTAL", "KXNBATEAMTOTAL", "KXNBATEAMTOTAL" + NBA_EV, NBA_TS, "T2", 0.14, 0.09),         # FADE
    _row("NBA", "NBA_TEAM_TOTAL", "KXNBATEAMTOTAL", "KXNBATEAMTOTAL" + NBA_EV, NBA_TS, "T2", 0.14, 0.19, "2"),    # RIDE
    # props: v1 has no player-prop leaves (NO_BET); the prop order path reads router_candidates.nba_props, compared field for field below
    _row("NBA", "NBA_PLAYER_POINTS", "KXNBAPTS", "KXNBAPTS" + NBA_EV, NBA_TS, "T3", 0.40, None, "X25"),
]
IDS = [f"{r['market_type']}-{r['band']}-{r['market_ticker'].rsplit('-', 1)[1]}" for r in ROWS]
SERIES = {r["market_ticker"]: r["market_ticker"].split("-", 1)[0] for r in ROWS}


def _supply():
    """A fresh supply whose PAM / archive engines are injected (no file reads, no store): NHL gets the real goalie provider answer, NBA none
    (the box has no NBA rotation provider: every NBA PAM / archive leaf is explicitly unknown)."""
    nhl_stub = lambda row: ({"nhl_rest@side": "home_rested"}, None)   # one TESTED filter, so the candidate leaves ride beside a tested one
    return fsup.FilterSupply(nhl=nhl_stub, pam=NHL_ENG, archive=asp.ArchiveSplits([]),
                             pam_inputs=lambda row: {"goalies": ["101", "102"], "danger_mix": 0.52} if row["sport"] == "NHL" else None)


def _routed(row, flags_on, monkeypatch):
    for f in FLAGS:
        monkeypatch.setenv(f, "on") if flags_on else monkeypatch.delenv(f, raising=False)
    monkeypatch.setenv("PM_NHL_DEPTH", "off")      # nhl_depth reads the Muse archive / store; not what is compared here
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")  # the candidate arms use the same filters: they must not move either
    series = SERIES[row["market_ticker"]]
    sr._SEEN.clear()                               # the router remembers each ticker's last mid: a second run must not see the first one's
    flt, note = _supply().for_row(row)
    out = router_fields(row, series, prev_mid=row.get("prev_mid"), filters=flt, filters_note=note)
    return {**row, **out}, flt


@pytest.mark.parametrize("row", ROWS, ids=IDS)
def test_flags_on_vs_off_router_block_differs_only_where_declared(row, monkeypatch):
    off, f_off = _routed(row, False, monkeypatch)
    on, f_on = _routed(row, True, monkeypatch)
    ro, rn = off["router"], on["router"]
    assert {k for k in set(ro) | set(rn) if ro.get(k) != rn.get(k)} <= MAY_DIFFER
    for k in ("arm", "side", "branch", "leaf_id", "reason", "split_kept", "split_conflict", "arm_pre_split", "split_path"):
        assert ro[k] == rn[k], k
    assert off["router_candidates"] == on["router_candidates"]            # every candidate map's arm, side, leaf equal too
    assert "filter_leaves" not in ro                                       # off: the key is absent
    cand = {k: v for k, v in f_on.items() if k.startswith(("pam_", "arch_"))}
    assert cand and not any(k.startswith(("pam_", "arch_")) for k in f_off)   # the candidate leaves exist only with the flags on
    assert rn["filter_leaves"] == {k: ("unknown" if v in (None, "") else str(v)) for k, v in cand.items()}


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


def _order(row, flags_on, monkeypatch, venue, tag):
    routed, _ = _routed(row, flags_on, monkeypatch)
    client = _Venue()
    rec = ao.act(routed, client, log=venue.tmp / f"{tag}.jsonl")
    return rec, client.calls


@pytest.mark.parametrize("row", ROWS, ids=IDS)
def test_flags_on_vs_off_order_is_identical(row, monkeypatch, venue):
    r_off, calls_off = _order(row, False, monkeypatch, venue, "off")
    r_on, calls_on = _order(row, True, monkeypatch, venue, "on")
    if row["market_type"] == "NBA_PLAYER_POINTS":
        for r in (r_off, r_on):
            r["split_path"].pop("filters_fired")
        assert calls_off == calls_on == [] and r_off == r_on and r_off["reason"] == "no_bet"   # v1 never orders a prop
        return
    assert r_off["event"] == ao.ORDER_EVENT and len(calls_off) == 1                  # a real order, so size and price are compared
    assert calls_off == calls_on                                           # ticker, side, size_usd, mid_price, band, client_order_id
    ff_off, ff_on = r_off["split_path"].pop("filters_fired"), r_on["split_path"].pop("filters_fired")
    r_off.pop("submit_ts_utc", None), r_on.pop("submit_ts_utc", None)      # W142.2: a wall-clock stamp; two calls straddling a second boundary differed (flake)
    assert set(ff_off) <= set(ff_on)                                       # only ever MORE names listed, never fewer
    assert r_off == r_on                                                   # event, stake, price, size_for, placement, leaf, every other field


def test_fixture_rows_place_real_orders(monkeypatch, venue):
    """Guard against a vacuous proof: the non-prop fixture rows must reach the venue, covering RIDE, FADE and MOMENTUM, in both sports."""
    arms, sports = set(), set()
    for row in ROWS:
        if row["market_type"] == "NBA_PLAYER_POINTS":
            continue
        rec, calls = _order(row, True, monkeypatch, venue, "guard")
        assert rec["event"] == ao.ORDER_EVENT and len(calls) == 1, (row["market_ticker"], rec.get("reason"))
        arms.add(rec["arm"]); sports.add(row["sport"])
    assert {"RIDE", "FADE", "MOMENTUM"} <= arms and sports == {"NHL", "NBA"}


def test_demo_fill_env_lines_are_present_and_commented():
    txt = (REPO / "deploy" / "demo_fill.env").read_text()
    for f in FLAGS:
        assert re.search(rf"^#{f}=on$", txt, re.M), f
        assert not re.search(rf"^{f}=", txt, re.M), f"{f} must be OFF (commented) until the window switches it on"
    live = [ln for ln in txt.splitlines() if ln.strip() and not ln.startswith("#")]
    assert all(re.fullmatch(r"[A-Z0-9_]+=\S+", ln) for ln in live)         # plain KEY=VALUE: the cron `export $(grep -v '^#' f | xargs)` line stays valid


def test_weekly_reads_the_logged_leaves_and_composite_unknown_pools_as_unknown(monkeypatch):
    monkeypatch.delenv("PM_SPLIT_POOLING", raising=False)
    on, _ = _routed(ROWS[3], True, monkeypatch)                           # NBA total: every PAM / archive leaf is "unknown>unknown"
    got = split_leaves_of(on)
    assert got and set(got.values()) == {"unknown"}                       # not a scored child called "unknown>unknown"
    assert set(got) == {"filter.pam_lineup_mix@total", "filter.arch_def_overall@total", "filter.arch_def_rim@total"}
    nhl, _ = _routed(ROWS[0], True, monkeypatch)
    assert split_leaves_of(nhl)["filter.pam_goalie_danger@total"] not in ("unknown", None)    # a real leaf survives
    half = {"router": {"filter_leaves": {"pam_lineup_mix@side": "creator>unknown", "pam_player_x_opp@player": "wing|unknown",
                                         "pam_lineup_mix@total": "big", "arch_def_rim@side": "tough>soft"}}}
    assert split_leaves_of(half) == {"filter.pam_lineup_mix@side": "unknown", "filter.pam_player_x_opp@player": "unknown",
                                     "filter.pam_lineup_mix@total": "big", "filter.arch_def_rim@side": "tough>soft"}
    # the depth block is NOT normalised: only the filter_leaves block got the composite rule
    assert split_leaves_of({"router": {"depth_leaves": {"s1": "fast>slow"}}}) == {"depth.s1": "fast>slow"}


def test_flag_off_series_has_no_filter_splits_and_on_adds_one_series_per_name(monkeypatch):
    from prediction_market_bot.decision_trees.evidence import weekly
    row_off, _ = _routed(ROWS[0], False, monkeypatch)
    row_on, _ = _routed(ROWS[0], True, monkeypatch)
    assert not any(k.startswith("NHL|split:filter.") for k in weekly.series_of([_settled(row_off)], split_pooling=True))
    keys = [k for k in weekly.series_of([_settled(row_on)], split_pooling=True) if k.startswith("NHL|split:filter.")]
    assert "NHL|split:filter.pam_goalie_danger@total" in keys
    # pooling flag off: the series of a row are exactly what they were, filter leaves present or not
    a, b = weekly.series_of([_settled(row_off)], split_pooling=False), weekly.series_of([_settled(row_on)], split_pooling=False)
    assert {k: [(o.key, o.game) for o in v] for k, v in a.items()} == {k: [(o.key, o.game) for o in v] for k, v in b.items()}


def _settled(r):
    """A routed row dressed like a settled box shadow row (the fields retro_route reads)."""
    return {**r, "y": 1.0, "start_time_utc": "2026-11-12T23:00:00Z", "mid": r["mid"], "yes_bid": r["yes_bid"], "yes_ask": r["yes_ask"],
            "game_id": r["event_ticker"], "outcome": 1}
