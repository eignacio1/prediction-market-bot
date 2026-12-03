"""W138.2: (1) router rows log the PAM / archive candidate leaf VALUES behind PM_FILTER_LEAVES (default off, byte-identical off);
(2) pam_inputs gives the NHL PAM leaf its inputs from the NHL event store, point in time."""
import datetime as dt
import hashlib
import json

import pandas as pd
import pytest

from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import pam_inputs as pi
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.decision_trees.evidence.weekly import split_leaves_of
from prediction_market_bot.decision_trees.shadow_route import router_fields
from prediction_market_bot.pam.schema import ArchetypeWeight, Classifier, PamRecord

D = dt.date

# ---- (1) the hook -----------------------------------------------------------------------------------------------------------------
ROW = {"sport": "NHL", "market_type": "NHL_GAME_TOTAL", "band": "T3", "event_ticker": "KXNHLTOTAL-26NOV12BOSTOR",
       "market_ticker": "KXNHLTOTAL-26NOV12BOSTOR-6", "yes_bid": 0.48, "yes_ask": 0.52, "ts_utc": "2026-11-12T20:00:00+00:00",
       "horizon_hours_to_start": 3.0, "half_spread": 0.02, "p_yes": 0.5}
FILT = {"nhl_rest@side": "home_rested", "pam_goalie_danger@total": "STRONG|mix_mid", "arch_def_overall@total": "unknown"}
# sha256 of json.dumps(router_fields(ROW, ..., FILT), sort_keys=True, default=str) taken on origin/main (1a11bb5) BEFORE this change
PRE_CHANGE_SHA = "25dffa5ac0a874d1d929ff9b19384cd984ecc22c0bd4a8c5f07636ab9cb5297e"


def _fields():
    return router_fields(ROW, "KXNHLTOTAL", prev_mid=0.5, filters=dict(FILT), filters_note=None)


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "off")   # the v1 block only; candidates are not what this test pins
    monkeypatch.delenv("PM_FILTER_LEAVES", raising=False)
    monkeypatch.delenv("PM_PAM_SPLITS", raising=False)


def test_flag_off_route_rows_are_byte_identical_to_pre_change(monkeypatch):
    for v in (None, "0", "off", ""):
        monkeypatch.delenv("PM_FILTER_LEAVES", raising=False) if v is None else monkeypatch.setenv("PM_FILTER_LEAVES", v)
        out = _fields()
        assert "filter_leaves" not in out["router"]
        assert hashlib.sha256(json.dumps(out, sort_keys=True, default=str).encode()).hexdigest() == PRE_CHANGE_SHA


def test_flag_on_logs_candidate_values_unknown_kept_and_changes_nothing_else(monkeypatch):
    base = _fields()["router"]
    monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    on = _fields()["router"]
    fl = on.pop("filter_leaves")
    assert fl == {"pam_goalie_danger@total": "STRONG|mix_mid", "arch_def_overall@total": "unknown"}
    assert on == base                                           # every other field, the arm included, is unchanged


def test_no_candidates_no_key_and_weekly_reads_the_shape(monkeypatch):
    monkeypatch.setenv("PM_FILTER_LEAVES", "on")
    out = router_fields(ROW, "KXNHLTOTAL", prev_mid=0.5, filters={"nhl_rest@side": "home_rested"}, filters_note=None)["router"]
    assert "filter_leaves" not in out
    r = router_fields(ROW, "KXNHLTOTAL", prev_mid=0.5, filters={**FILT, "pam_lineup_mix@side": None}, filters_note=None)   # None -> "unknown", kept
    assert split_leaves_of(r) == {"filter.pam_goalie_danger@total": "STRONG|mix_mid", "filter.arch_def_overall@total": "unknown",
                                  "filter.pam_lineup_mix@side": "unknown"}


# ---- (2) the provider --------------------------------------------------------------------------------------------------------------
def rec(pid, arch, vol=None, danger=None):
    ex = {"profile": {"danger_share": danger}, "volume": vol} if danger is not None else {}
    return PamRecord(record_id=f"nhl:{pid}", sport="nhl", player_id=str(pid), archetypes=tuple(ArchetypeWeight(i, w) for i, w in arch),
                     tier="mass", classified_by=Classifier(kind="model", name="mass", version="t"), effective_from=D(2026, 9, 30),
                     effective_until=None, recorded_at=D(2026, 9, 30), taxonomy_version="t", extra=ex)


# teams 1 (BOS) 2 (TOR) 3 (MTL) 4 (OTT); goalies 101..104 (one per team), 105 = a backup with no PAM record; forwards 1000+100*team+k
STOP, LEAK = [("PIT-NHL-G-HD", 1.0)], [("PIT-NHL-G-LEAK", 1.0)]
RECS = [rec(101, STOP), rec(102, LEAK), rec(103, [("PIT-NHL-G-BAL", 1.0)]), rec(104, STOP)]
for t in (1, 2, 3):                      # team 4's forwards have NO records -> its mix is unknown
    for k in range(12):
        RECS.append(rec(1000 + 100 * t + k, [("PIT-NHL-F-SLOT", 1.0)], vol=1000.0, danger=0.40 + 0.06 * (t - 1)))
ENG = ps.PamSplits(RECS)
ABBR = {1: ("BOS", "BOS"), 2: ("TOR", "TOR"), 3: ("MTL", "MTL"), 4: ("OTT", "OTT")}
# (date, away, home, away goalie, home goalie)
SLATE = [("2026-10-10", 2, 1, 102, 101), ("2026-10-12", 3, 2, 103, 102), ("2026-10-14", 1, 3, 101, 103), ("2026-10-16", 4, 2, 104, 102),
         ("2026-10-18", 2, 1, 102, 101), ("2026-10-20", 3, 1, 103, 101), ("2026-10-22", 1, 2, 101, 102), ("2026-10-24", 3, 4, 103, 104),
         ("2026-10-26", 2, 3, 102, 103), ("2026-10-28", 1, 4, 101, 104)]


def _store(tmp_path, monkeypatch, slate=SLATE, played_through="2026-10-26"):
    games, box, gid = [], [], 2026020000
    for date, a, h, ag, hg in slate:
        gid += 1
        games.append({"game_id": gid, "game_date_et": date, "start_time_utc": f"{date}T23:00:00Z", "home": ABBR[h][0], "away": ABBR[a][0],
                      "home_team_id": h, "away_team_id": a})
        if date > played_through:
            continue
        for tid, g in ((a, ag), (h, hg)):
            box.append({"game_id": gid, "team_id": tid, "player_id": g, "group": "goalies", "toi_s": 3600, "starter": True})
            box.append({"game_id": gid, "team_id": tid, "player_id": 106, "group": "goalies", "toi_s": 0, "starter": False})
            for k in range(14):          # 14 forwards; the top 12 by TOI are k=0..11
                box.append({"game_id": gid, "team_id": tid, "player_id": 1000 + 100 * tid + k, "group": "forwards", "toi_s": 1200 - 10 * k, "starter": None})
    pd.DataFrame(games).to_parquet(tmp_path / "games_2026.parquet")
    pd.DataFrame(box).to_parquet(tmp_path / "box_players_2026.parquet")
    from prediction_market_bot.c1_signal_ingestion import nhl_event_store
    monkeypatch.setattr(nhl_event_store, "store_seasons", lambda today=None: [2026])
    pi._STATE.clear()
    return str(tmp_path)


def _row(date, a, h, ts=None, series="KXNHLTOTAL"):
    ev = f"{series}-{date[2:4]}{'OCT'}{date[8:10]}{ABBR[a][0]}{ABBR[h][0]}"
    return {"sport": "NHL", "event_ticker": ev, "market_ticker": ev + "-6", "ts_utc": ts or f"{date}T20:00:00+00:00"}


def test_inputs_expected_goalies_and_game_mix_known_answer(tmp_path, monkeypatch):
    store = _store(tmp_path, monkeypatch)
    got = pi.pam_inputs(_row("2026-10-24", 3, 4), store=store, engine=ENG)       # MTL at OTT; OTT forwards have no record
    assert got["goalies"] == ["104", "103"] and got["danger_mix"] is None
    got = pi.pam_inputs(_row("2026-10-26", 2, 3), store=store, engine=ENG)       # TOR at MTL: team mixes 0.46 and 0.52
    assert got["goalies"] == ["103", "102"]
    assert got["danger_mix"] == pytest.approx((0.46 + 0.52) / 2)
    assert ENG.goalie_danger_leaf(got["goalies"], got["danger_mix"], D(2026, 10, 26)) == "WEAK|mix_low"   # BAL + LEAK -> score -1 -> WEAK; mix 0.49 <= 0.4946


def test_pair_class_from_the_two_expected_goalies(tmp_path, monkeypatch):
    store = _store(tmp_path, monkeypatch)
    got = pi.pam_inputs(_row("2026-10-22", 1, 2), store=store, engine=ENG)       # BOS (STOP 101) at TOR (LEAK 102): score 0
    assert got["goalies"] == ["102", "101"]
    assert ENG.goalie_danger_leaf(got["goalies"], got["danger_mix"], D(2026, 10, 22)).startswith("NEUTRAL|")


def test_strictly_before_the_game_and_before_the_row(tmp_path, monkeypatch):
    store = _store(tmp_path, monkeypatch)
    # the goalie's history uses games BEFORE the game date only: on 10-10 nobody has history
    assert pi.pam_inputs(_row("2026-10-10", 2, 1), store=store, engine=ENG) == {"goalies": [None, None], "danger_mix": None}
    # a row logged while the team's previous game was still being played (start 23:00Z, row 00:30Z+1 = 1.5h later) cannot see it
    early = pi.pam_inputs(_row("2026-10-14", 1, 3, ts="2026-10-12T00:30:00+00:00"), store=store, engine=ENG)   # TOR-MTL (10-12) not started? it starts 23:00Z on 10-12
    assert early["goalies"][0] is None               # MTL (home): its only prior game starts after the row: unknown, not leaked
    assert early["goalies"][1] == "101"              # BOS (away) played 10-10, before the row
    late = pi.pam_inputs(_row("2026-10-14", 1, 3, ts="2026-10-13T12:00:00+00:00"), store=store, engine=ENG)
    assert late["goalies"][0] == "103"


def test_last_ten_modal_goalie_uses_nhl_depth_rule(tmp_path, monkeypatch):
    slate = [(f"2026-10-{d:02d}", 2, 1, 102, 101 if d < 20 else 105) for d in range(1, 24)]   # BOS: 101 until 10-19, then 105 starts
    store = _store(tmp_path, monkeypatch, slate=slate, played_through="2026-10-23")
    # on 10-23 BOS's last 10 starters are 10-13..10-22 = 101 x7 (13..19), 105 x3 -> 101 stays the expected starter
    assert pi.pam_inputs(_row("2026-10-23", 2, 1), store=store, engine=ENG)["goalies"][0] == "101"


def test_none_for_other_sports_other_series_flag_off_and_unknown_game(tmp_path, monkeypatch):
    store = _store(tmp_path, monkeypatch)
    assert pi.pam_inputs({**_row("2026-10-24", 3, 4), "sport": "NBA"}, store=store, engine=ENG) is None
    assert pi.pam_inputs(_row("2026-10-24", 3, 4, series="KXNHLGAME"), store=store, engine=ENG) is None
    assert pi.pam_inputs(_row("2026-10-24", 3, 4), store=store) is None                 # no engine injected, PM_PAM_SPLITS unset: store untouched
    assert pi.pam_inputs({**_row("2026-10-24", 3, 4), "event_ticker": "KXNHLTOTAL-26OCT24XXXYYY"}, store=store, engine=ENG) \
        == {"goalies": [None, None], "danger_mix": None}                                   # game not in the store: explicit unknown inputs


def test_flag_off_never_loads_the_store(tmp_path, monkeypatch):
    store = _store(tmp_path, monkeypatch)
    pi._STATE.clear()
    assert pi.pam_inputs(_row("2026-10-24", 3, 4), store=store) is None
    assert pi._STATE == {}


def test_fixed_slate_share_of_nhl_rows_with_a_known_pam_leaf(tmp_path, monkeypatch):
    """Whole chain on the fixed slate: FilterSupply (flag on) -> pam_inputs -> leaf -> route_row filter_leaves. Prints the share."""
    store = _store(tmp_path, monkeypatch)
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    monkeypatch.setenv("PM_FILTER_LEAVES", "1")
    sup = fsup.FilterSupply(nhl=lambda r: ({"nhl_rest@side": "home_rested"}, None), pam=ENG, pam_inputs=lambda r: pi.pam_inputs(r, store=store, engine=ENG))
    leaves = []
    for date, a, h, *_ in SLATE:
        if date > "2026-10-26":
            continue                                             # played games only: a row exists for the 10-28 game but its box is absent (history is fine)
        row = {**_row(date, a, h), "market_type": "NHL_GAME_TOTAL", "band": "T3", "yes_bid": 0.48, "yes_ask": 0.52, "horizon_hours_to_start": 3.0}
        f, note = sup.for_row(row)
        out = router_fields(row, "KXNHLTOTAL", prev_mid=0.5, filters=f, filters_note=note)["router"]
        leaves.append(out["filter_leaves"]["pam_goalie_danger@total"])
    # unknown: 10-10 / 10-12 / 10-16 (a team with no prior game), 10-24 (OTT's forwards have no PAM record); known: the other 5 of 9
    assert leaves == ["unknown", "unknown", "STRONG|mix_low", "unknown", "NEUTRAL|mix_low", "STRONG|mix_low", "NEUTRAL|mix_low", "unknown", "WEAK|mix_low"]
    assert sum(x != "unknown" for x in leaves) / len(leaves) == pytest.approx(5 / 9)
