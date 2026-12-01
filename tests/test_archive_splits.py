"""W136.1: archive (Muse defense dashboard) candidate splits. Vendoring caps, point in time, frozen cuts, and flag OFF changes nothing."""
import json
import sys
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees import archive_splits as asp
from prediction_market_bot.decision_trees import filter_supply as fsup

ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "qualitative_data" / "archive_vendor"
sys.path.insert(0, str(ROOT / "scripts"))
import archive_intake as ai  # noqa: E402


def row(name, cat="overall", diff=-6.0, gp=60, dfga=10.0, asof="2026-06-30", sd="2026-10-29"):
    return {"player": name, "team": "XXX", "cat": cat, "diff_pct": diff, "gp": gp, "dfga": dfga, "asof": asof, "source_date": sd}


ROWS = [row("Stopper One", diff=-6.0), row("Soft Two", diff=6.0), row("Mid Three", diff=0.2),
        row("Stopper One", cat="lt6", diff=-9.0), row("Thin Guy", gp=5)]
ENG = asp.ArchiveSplits(ROWS)
ROW = {"sport": "NBA", "event_ticker": "KXNBAGAME-26NOV12BOSCLE", "ts_utc": "2026-11-12T20:00:00+00:00"}
TABLE = {"data_through_utc": "2026-06-30T00:00:00+00:00", "teams": {
    "CLE": {"clutch_offence_ppp": 0.9, "clutch_defence_ppp": 0.2}, "BOS": {"clutch_offence_ppp": 0.7, "clutch_defence_ppp": 0.8}}}


def test_vendor_manifest_pins_sha_and_respects_caps():
    m = json.loads((VENDOR / "MANIFEST.json").read_text())
    assert len(m["archive_sha"]) == 40 and m["deviation"]
    assert ai.verify(VENDOR) == []
    assert all(f["bytes"] <= ai.MAX_FILE_BYTES for f in m["files"]) and m["total_bytes"] <= ai.MAX_TOTAL_BYTES


def test_projection_copies_values_verbatim():
    raw = "\n".join(json.dumps({"id": f"p-l3-nba-{i}", "player": "A B", "team": "BOS", "split": "defense dashboard: Overall",
                                "metric": m, "value": v, "asof": "2026-06-30", "source_date": "2026-10-28", "applies_to": "2025-26",
                                "notes": "Sample: GP 77 (site value)."}) for i, (m, v) in enumerate([
        ("frequency % of defended shots (x)", 100.0), ("defended field goals made per game (x)", 3.3),
        ("defended field goals attempted per game (x)", 7.0), ("defended field goal percentage (x)", 47.1),
        ("defended FG% minus shooters' normal FG%, percentage points (x)", -4.6)])).encode()
    (r,) = ai.project(raw)
    assert (r["freq"], r["dfgm"], r["dfga"], r["dfg_pct"], r["diff_pct"], r["gp"]) == (100.0, 3.3, 7.0, 47.1, -4.6, 77)


def test_intake_rejects_a_branch_name_not_a_pin():
    with pytest.raises(SystemExit):
        ai.intake("main", "2025-26", VENDOR)


def test_frozen_cuts_match_the_vendored_table():
    rows = [json.loads(l) for l in open(VENDOR / "nba" / "defense_dashboard_2025-26.jsonl")]
    for cat, (lo, hi) in asp.CUTS.items():
        s = sorted(v for v in (asp.shrunk(r) for r in rows if r["cat"] == cat) if v is not None)
        assert (round(s[len(s) // 3], 3), round(s[2 * len(s) // 3], 3)) == (lo, hi)


def test_point_in_time_never_sees_a_later_scrape_or_the_asof_day():
    assert ENG.lineup_leaf([("Stopper One", 30)], "overall", "2026-11-12") == "tough"
    assert ENG.lineup_leaf([("Stopper One", 30)], "overall", "2026-10-28") == "unknown"   # before source_date 10-29
    assert ENG.lineup_leaf([("Stopper One", 30)], "overall", "2026-06-30") == "unknown"   # asof must be strictly before D
    assert ENG.lineup_leaf([("Stopper One", 30)], "overall", "2026-10-29") == "tough"


def test_unknowns_thin_and_coverage():
    assert ENG.lineup_leaf([("Thin Guy", 30)], "overall", "2026-11-12") == "unknown"           # < MIN_GP
    assert ENG.lineup_leaf([("Nobody", 30)], "overall", "2026-11-12") == "unknown"
    assert ENG.lineup_leaf(None, "overall", "2026-11-12") == "unknown" and ENG.lineup_leaf([], "overall", "2026-11-12") == "unknown"
    assert ENG.lineup_leaf([("Stopper One", 10), ("Nobody", 30)], "overall", "2026-11-12") == "unknown"   # 25% of minutes covered
    assert asp.norm_name("Stopper  One Jr.") == asp.norm_name("stopper one")


def test_candidates_per_cell_and_never_raises():
    inp = {"home": [("Stopper One", 30)], "away": [("Soft Two", 30)], "opp": [("Soft Two", 30)]}
    side = ENG.candidates("NBA", "KXNBASPREAD", "2026-11-12", inp)
    assert side == {"arch_def_overall@side": "tough>soft", "arch_def_rim@side": "tough>unknown"}
    assert ENG.candidates("NBA", "KXNBATOTAL", "2026-11-12", inp)["arch_def_overall@total"] == "mid"
    assert ENG.candidates("NBA", "KXNBAPTS", "2026-11-12", inp)["arch_def_overall@player"] == "soft"
    assert ENG.candidates("NBA", "KXNBAWHATEVER", "2026-11-12", inp) == {} and ENG.candidates("NFL", "KXNBAGAME", "2026-11-12", inp) == {}
    assert ENG.candidates("NBA", "KXNBAGAME", "not-a-date", inp) == {}


def _supply(**kw):
    return fsup.FilterSupply(nba_table_=TABLE, **kw)


def test_flag_off_is_identical_to_the_pre_change_filters(monkeypatch):
    monkeypatch.delenv("PM_ARCHIVE_SPLITS", raising=False)
    inputs = lambda r: {"home": [("Stopper One", 30)], "away": [("Soft Two", 30)]}
    got = _supply(archive=ENG, archive_inputs=inputs).for_row(ROW)
    assert got == fsup.nba_adapter(ROW, TABLE)
    assert not any(k.startswith("arch_") for k in (got[0] or {}))


def test_flag_on_adds_only_new_untested_keys(monkeypatch):
    from prediction_market_bot.decision_trees import leaf_map as lm
    monkeypatch.setenv("PM_ARCHIVE_SPLITS", "1")
    inputs = lambda r: {"home": [("Stopper One", 30)], "away": [("Soft Two", 30)]}
    base, note = fsup.nba_adapter(ROW, TABLE)
    on, on_note = _supply(archive=ENG, archive_inputs=inputs).for_row(ROW)
    assert on_note == note and {k: v for k, v in on.items() if not k.startswith("arch_")} == base
    assert on["arch_def_overall@side"] == "tough>soft"
    r = lm.FilterSplits.load().lookup("NBA", "KXNBAGAME", {"arch_def_overall@side": "tough>soft"})
    assert r["arm"] is None and not r["kept"] and not r["conflict"] and r["untested"]


def test_flag_on_without_provider_or_engine_never_raises(monkeypatch):
    monkeypatch.setenv("PM_ARCHIVE_SPLITS", "1")
    got = _supply(archive=ENG).for_row(ROW)                   # no roster provider: leaves explicitly unknown
    assert got[0]["arch_def_overall@side"] == "unknown>unknown"
    bad = _supply(archive=ENG, archive_inputs=lambda r: 1 / 0).for_row(ROW)
    assert bad == fsup.nba_adapter(ROW, TABLE)


def test_shipped_splits_file_has_no_archive_entries():
    doc = json.loads((ROOT / "src/prediction_market_bot/decision_trees/filter_splits.json").read_text())
    assert not any("arch_def" in str(x.get("filter")) for x in doc["splits"])
