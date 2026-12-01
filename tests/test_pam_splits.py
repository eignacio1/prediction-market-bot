"""W135.2: PAM archetype candidate splits. Point in time, any PAM-schema sport, and flag OFF changes nothing."""
import datetime as dt
import json
from pathlib import Path

from prediction_market_bot.decision_trees import filter_supply as fsup
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.pam.schema import ArchetypeWeight, Basis, Classifier, PamRecord

D = dt.date


def rec(pid, arch, frm, until=None, rec_at=None, sport="nba"):
    return PamRecord(record_id=f"{sport}:{pid}:{frm}", sport=sport, player_id=str(pid),
                     archetypes=tuple(ArchetypeWeight(i, w) for i, w in arch), tier="mass",
                     classified_by=Classifier(kind="model", name="mass", version="t"), effective_from=frm,
                     effective_until=until, recorded_at=rec_at or frm, taxonomy_version="t")


RECS = [rec(1, [("PRF-1", 0.8), ("PRF-2", 0.2)], D(2026, 11, 1), D(2026, 12, 1)),
        rec(1, [("PRF-9", 1.0)], D(2026, 12, 1)),                       # later record: must not leak into earlier dates
        rec(2, [("PRF-6", 0.6), ("PRF-4", 0.4)], D(2026, 11, 1)),
        rec(3, [("PRF-4", 0.35), ("PRF-1", 0.33), ("PRF-6", 0.32)], D(2026, 11, 1)),
        rec(4, [("PRF-9", 1.0)], D(2026, 11, 1), rec_at=D(2026, 11, 20))]  # known only on 11-20
ENG = ps.PamSplits(RECS, ps.NBA_FAMILIES)
ROW = {"sport": "NBA", "event_ticker": "KXNBAGAME-26NOV12BOSCLE", "ts_utc": "2026-11-12T20:00:00+00:00"}
TABLE = {"data_through_utc": "2026-06-30T00:00:00+00:00", "teams": {
    "CLE": {"clutch_offence_ppp": 0.9, "clutch_defence_ppp": 0.2}, "BOS": {"clutch_offence_ppp": 0.7, "clutch_defence_ppp": 0.8}}}


def test_point_in_time_never_sees_later_or_unknown_records():
    assert ENG.player_leaf(1, "2026-11-12") == "creator"
    assert ENG.player_leaf(1, "2026-12-01") == "big"                    # the PRF-9 record, from its own date only
    assert ENG.player_leaf(1, "2026-10-31") == "unknown"                # before any record
    assert ENG.player_leaf(4, "2026-11-12") == "unknown"                # recorded_at 11-20 > 11-12: not known yet
    assert ENG.player_leaf(4, "2026-11-20") == "big"
    assert ENG.player_leaf(99, "2026-11-12") == "unknown" and ENG.player_leaf(None, "2026-11-12") == "unknown"
    assert ENG.player_leaf(3, "2026-11-12") == "mixed"                  # top weight below MIN_TOP


def test_lineup_leaves_need_coverage_and_are_minutes_weighted():
    assert ENG.lineup_leaf([1, 2], "2026-11-12") == "unknown"           # 2 classified < MIN_COVERED
    assert ENG.lineup_leaf([(1, 30), (2, 10), (3, 10)], "2026-11-12") == "creator"
    assert ENG.lineup_leaf([(1, 5), (2, 40), (3, 5)], "2026-11-12") == "big"


def test_candidates_cover_registered_cells_only():
    inp = {"home": [(1, 30), (2, 10), (3, 10)], "away": [(2, 40), (3, 5), (1, 5)], "player": 1, "opp": [(2, 40), (3, 5), (1, 5)]}
    d = dt.date(2026, 11, 12)
    assert ENG.candidates("NBA", "KXNBASPREAD", d, inp) == {"pam_lineup_mix@side": "creator>big"}
    assert set(ENG.candidates("NBA", "KXNBATOTAL", d, inp)) == {"pam_lineup_mix@total"}
    assert ENG.candidates("NBA", "KXNBAPTS", d, inp) == {"pam_player_x_opp@player": "creator|big"}
    assert ENG.candidates("NBA", "KXNBA3PT", d, inp) == {} and ENG.candidates("NHL", "KXNBASPREAD", d, inp) == {}
    assert ENG.candidates("NBA", "KXNBASPREAD", d, None) == {"pam_lineup_mix@side": "unknown>unknown"}   # no provider: unknown, never invented


def test_adapter_works_on_nfl_records_in_pam_schema():
    path = Path(__file__).resolve().parents[1] / "qualitative_data" / "pam_pit" / "nfl" / "records.jsonl"
    recs = [PamRecord.from_dict(json.loads(l)) for l in path.read_text().splitlines()[:400] if l.strip()]
    eng = ps.PamSplits(recs)                                            # identity families: the leaf is the archetype id
    r = recs[0]
    assert eng.player_leaf(r.player_id, r.effective_from).startswith("PIT-QB-") or eng.player_leaf(r.player_id, r.effective_from) == "mixed"
    assert eng.player_leaf(r.player_id, r.effective_from - dt.timedelta(days=4000)) == "unknown"


def _supply(**kw):
    return fsup.FilterSupply(nba_table_=TABLE, **kw)


def test_flag_off_is_identical_to_nba_adapter(monkeypatch):
    monkeypatch.delenv("PM_PAM_SPLITS", raising=False)
    inputs = lambda row: {"home": [1, 2, 3], "away": [1, 2, 3]}
    got = _supply(pam=ENG, pam_inputs=inputs).for_row(ROW)
    assert got == fsup.nba_adapter(ROW, TABLE)                           # the pre-change output, exactly
    assert not any(k.startswith("pam_") for k in got[0])
    monkeypatch.setenv("PM_PAM_SPLITS", "0")
    assert _supply(pam=ENG, pam_inputs=inputs).for_row(ROW) == got


def test_flag_on_adds_only_pam_keys_and_never_changes_existing(monkeypatch):
    base = fsup.nba_adapter(ROW, TABLE)
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    spread = {**ROW, "event_ticker": "KXNBASPREAD-26NOV12BOSCLE"}
    f, note = _supply(pam=ENG, pam_inputs=lambda r: {"home": [(1, 30), (2, 10), (3, 10)], "away": [(2, 40), (3, 5), (1, 5)]}).for_row(spread)
    assert note is None and f["pam_lineup_mix@side"] == "creator>big"
    assert {k: v for k, v in f.items() if not k.startswith("pam_")} == fsup.nba_adapter(spread, TABLE)[0]
    # an unregistered cell (the plain game series is registered; use an unparsed-ticker row) and a broken provider never raise
    boom = _supply(pam=ENG, pam_inputs=lambda r: 1 / 0).for_row(ROW)
    assert boom == base
    f2, _ = _supply().for_row(spread)                                    # no engine, no records on disk for the test root: leaves are explicit unknown
    assert f2["pam_lineup_mix@side"] in ("unknown>unknown",) or f2["pam_lineup_mix@side"].count(">") == 1


def test_flag_on_leaves_are_untested_and_cannot_change_an_arm():
    from prediction_market_bot.decision_trees import leaf_map as lm
    r = lm.FilterSplits.load().lookup("NBA", "KXNBASPREAD", {"pam_lineup_mix@side": "creator>big"})
    assert r["arm"] is None and not r["kept"] and not r["conflict"] and r["untested"]


def test_router_output_flag_off_matches_pre_change_and_flag_on_keeps_the_arm(monkeypatch):
    """Fixed fixture: router_fields with the supply's filters. Off == the filters nba_adapter alone gives (pre-change);
    on adds only untested pam leaves, so the arm and the kept / changed path do not move."""
    from prediction_market_bot.decision_trees.shadow_route import router_fields
    row = {"sport": "NBA", "market_type": "NBA_GAME_SPREAD", "band": "T3", "market_ticker": "KXNBASPREAD-26NOV12BOSCLE-CLE5",
           "event_ticker": "KXNBASPREAD-26NOV12BOSCLE", "yes_bid": 0.48, "yes_ask": 0.52, "ts_utc": "2026-11-12T20:00:00+00:00"}
    inputs = lambda r: {"home": [(1, 30), (2, 10), (3, 10)], "away": [(2, 40), (3, 5), (1, 5)]}
    monkeypatch.delenv("PM_PAM_SPLITS", raising=False)
    off_f, off_n = _supply(pam=ENG, pam_inputs=inputs).for_row(row)
    pre_f, pre_n = fsup.nba_adapter(row, TABLE)
    assert (off_f, off_n) == (pre_f, pre_n)
    base = router_fields(row, "KXNBASPREAD", filters=pre_f, filters_note=pre_n, prev_mid=0.5)
    assert router_fields(row, "KXNBASPREAD", filters=off_f, filters_note=off_n, prev_mid=0.5) == base
    monkeypatch.setenv("PM_PAM_SPLITS", "1")
    on_f, on_n = _supply(pam=ENG, pam_inputs=inputs).for_row(row)
    assert on_f["pam_lineup_mix@side"] == "creator>big"
    on = router_fields(row, "KXNBASPREAD", filters=on_f, filters_note=on_n, prev_mid=0.5)["router"]
    b = base["router"]
    assert on.get("arm") == b.get("arm") and on.get("branch") == b.get("branch")


def test_shipped_splits_file_has_no_pam_entries():
    doc = json.loads((Path(__file__).resolve().parents[1] / "src/prediction_market_bot/decision_trees/filter_splits.json").read_text())
    assert not any("pam" in str(x.get("filter")) for x in doc["splits"]) and doc["n"] == len(doc["splits"])
