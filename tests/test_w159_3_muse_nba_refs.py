"""W159.3: the NBA refs reader is OFF by default, per-family gated, point-in-time, and feeds S5 only through nba_depth_adapter's own kwargs."""
import json
import tracemalloc

import pytest

from prediction_market_bot.archive_intake import nba_refs as nr
from prediction_market_bot.archive_intake import snapshots as sn
from prediction_market_bot.decision_trees.filter_supply import nba_depth_adapter, nba_depth_profiles
from prediction_market_bot.decision_trees.filters import nba_depth

PIN = "8243720dce1d669db74e37e04390ab567d52f153"
DAY = "refs-2026-12-01.jsonl"
ROW = {"event_ticker": "KXNBAGAME-26DEC01INDCLE", "ts_utc": "2026-12-01T20:00:00Z"}  # IND at CLE


def _r(at, crew=("A", "B", "C"), away="Indiana Pacers", home="Cleveland Cavaliers"):
    return {"game_id": f"2026-12-01_{away}-at-{home}", "home_team": home, "away_team": away, "crew_chief": crew[0], "referee": crew[1],
            "umpire": crew[2], "snapshot_at_utc": at, "source_url": "x"}


def _vendor(root, rows, name=DAY):
    body = "".join(json.dumps(r) + "\n" for r in rows).encode()
    sn.write_vendor(root / "nba", PIN, {name: body})
    return root / "nba"


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    for k in (sn.KEY, sn.FAMILIES_KEY):
        monkeypatch.delenv(k, raising=False)
    nr._day_rows.cache_clear()


def test_off_by_default_even_with_files_present(tmp_path):
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z")])
    assert nr.depth_inputs_for_row(ROW) == {}                     # production resolution: switch off -> nothing
    assert nr.crew_for_row(ROW, d) is not None                    # the parser itself works when handed a directory (tests only)
    assert sn.vendored_dir("nba", tmp_path, kind="refs") is None


def test_master_key_alone_does_not_turn_a_new_family_on(tmp_path, monkeypatch):
    _vendor(tmp_path, [_r("2026-12-01T14:58:00Z")])
    monkeypatch.setenv(sn.KEY, "on")
    assert sn.vendored_dir("nba", tmp_path, kind="refs") is None and sn.vendored_dir("nba", tmp_path) is None
    monkeypatch.setenv(sn.FAMILIES_KEY, "nba:refs")
    assert sn.vendored_dir("nba", tmp_path, kind="refs") == tmp_path / "nba"
    assert sn.vendored_dir("nba", tmp_path, kind="lineups") is None   # a different family stays off


def test_nhl_meaning_of_the_master_key_is_unchanged(tmp_path, monkeypatch):
    sn.write_vendor(tmp_path / "nhl", PIN, {"goalies-2026-11-10.jsonl": json.dumps({"snapshot_at_utc": "2026-11-10T20:00:00Z"}).encode() + b"\n"})
    monkeypatch.setenv(sn.KEY, "on")
    assert sn.vendored_dir("nhl", tmp_path) == tmp_path / "nhl"
    assert sn.vendored_dir("nhl", tmp_path, kind="goalies") == tmp_path / "nhl"


def test_latest_snapshot_at_or_before_the_row_wins_and_a_later_one_is_never_read(tmp_path):
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z", ("A", "B", "C")), _r("2026-12-01T17:58:00Z", ("D", "E", "F")),
                           _r("2026-12-01T21:00:00Z", ("X", "Y", "Z"))])
    assert nr.crew_for_row(ROW, d) == (["D", "E", "F"], "2026-12-01T17:58:00Z")
    early = dict(ROW, ts_utc="2026-12-01T15:00:00Z")
    assert nr.crew_for_row(early, d) == (["A", "B", "C"], "2026-12-01T14:58:00Z")
    assert nr.crew_for_row(dict(ROW, ts_utc="2026-12-01T14:57:59Z"), d) is None   # nothing stamped yet: abstain, never the later file row


def test_tba_slots_dropped_and_fewer_than_two_names_abstains(tmp_path):
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z", ("A", "TBA", "C"))])
    assert nr.crew_for_row(ROW, d) == (["A", "C"], "2026-12-01T14:58:00Z")
    d = _vendor(tmp_path / "b", [_r("2026-12-01T14:58:00Z", ("A", "TBA", ""))])
    assert nr.crew_for_row(ROW, d) is None


def test_other_game_other_day_and_unparsed_ticker_abstain(tmp_path):
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z", away="Boston Celtics", home="Atlanta Hawks")])
    assert nr.crew_for_row(ROW, d) is None
    assert nr.crew_for_row(dict(ROW, event_ticker="KXNBAGAME-26DEC02INDCLE"), d) is None
    assert nr.crew_for_row(dict(ROW, event_ticker="KXMLBGAME-26DEC01INDCLE"), d) is None
    assert nr.crew_for_row({"event_ticker": ROW["event_ticker"]}, d) is None


def test_prop_series_resolves_to_the_same_game(tmp_path):
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z")])
    assert nr.crew_for_row(dict(ROW, event_ticker="KXNBAPTS-26DEC01INDCLE"), d) is not None


def test_tampered_vendor_dir_is_refused_through_the_switch(tmp_path, monkeypatch):
    monkeypatch.setenv(sn.KEY, "on")
    monkeypatch.setenv(sn.FAMILIES_KEY, "nba:refs")
    d = _vendor(tmp_path, [_r("2026-12-01T14:58:00Z")])
    (d / DAY).write_bytes(b"tampered\n")
    assert sn.vendored_dir("nba", tmp_path, kind="refs") is None


def test_feeds_s5_through_the_adapter_logged_only():
    prof = nba_depth_profiles()
    names = sorted(prof["refs"])[:3]
    rows = [_r("2026-12-01T14:58:00Z", tuple(names))]
    import pathlib
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        d = _vendor(pathlib.Path(t), rows)
        kw = nr.depth_inputs_for_row(ROW, d)
    assert set(kw) == {"crew", "refs_snap_at"}
    out, why = nba_depth_adapter(ROW, prof, **kw)
    assert why is None and out["logged_only"]["ref_crew@total"] in ("low", "mid", "high")
    assert "ref_crew@total" not in out["leaves"]                  # S5 never splits
    assert nba_depth_adapter(ROW, prof)[0]["logged_only"]["ref_crew@total"] == "unknown"   # today's default


def test_snapshot_after_the_row_cannot_reach_ref_leaf(tmp_path):
    prof = nba_depth_profiles()
    d = _vendor(tmp_path, [_r("2026-12-01T21:00:00Z", tuple(sorted(prof["refs"])[:3]))])
    assert nr.depth_inputs_for_row(ROW, d) == {}
    with pytest.raises(nba_depth.PITViolation):                   # the downstream guard still exists if a caller ever bypasses the reader
        nba_depth.ref_leaf(prof, sorted(prof["refs"])[:3], "2026-12-01T21:00:00Z", ROW["ts_utc"])


def test_memory_of_a_realistic_year_of_files_is_small(tmp_path):
    rows = [_r(f"2026-12-01T{h:02d}:58:00Z", ("A", "B", "C"), away=a, home=h2) for h in (14, 17)
            for a, h2 in (("Indiana Pacers", "Cleveland Cavaliers"), ("Boston Celtics", "Atlanta Hawks"), ("Utah Jazz", "Denver Nuggets"),
                          ("Miami Heat", "Orlando Magic"), ("Phoenix Suns", "Portland Trail Blazers"), ("Toronto Raptors", "Chicago Bulls"),
                          ("Houston Rockets", "Dallas Mavericks"), ("Memphis Grizzlies", "San Antonio Spurs"))]
    d = _vendor(tmp_path, rows)
    tracemalloc.start()
    for _ in range(50):
        nr.crew_for_row(ROW, d)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert peak < 256_000, peak
