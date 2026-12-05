"""W146.3: B1H, the honest breadth count. A cell is WRITING only when its own ledger has a row inside the window ending at now and starting
36 h before its sport's last game start; identity-copy cells are shown, not counted; off the box it is "n/a", never 0."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import distance_to_optimum as d  # noqa: E402

NOW = datetime(2026, 12, 5, 17, 0, tzinfo=timezone.utc)
H = lambda h: NOW - timedelta(hours=h)
LAST_NFL, LAST_NHL = H(20), H(1)


def _row(p: Path, ts: datetime, **kw):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"ts_utc": ts.isoformat(), **kw}) + "\n")


def test_classify_states_and_window_edge():
    starts = {"NFL": LAST_NFL, "NHL": LAST_NHL, "MLB": None, "NBA": "unreadable"}
    rows = {("NFL_MONEYLINE", "T4NFL-ARITH"): (LAST_NFL - timedelta(hours=36, minutes=1), None),      # 1 min outside the window
            ("NFL_SPREAD", "T4NFL-ARITH"): (LAST_NFL - timedelta(hours=36), None),                     # on the edge: writing
            ("NFL_GAME_TOTAL", "T4NFL-ARITH"): (None, None),
            ("NHL_MONEYLINE", "T4NHL-ARITH"): (H(0.5), None),
            ("MLB_MONEYLINE", "T1"): (H(900), None),                                                   # no game on the schedule yet: any row is current
            ("NBA_MONEYLINE", "T1"): (H(1), None),                                                     # schedule unreadable: not claimed either way
            ("NFL_MONEYLINE", "T4NFL-FLOW"): (LAST_NFL, "flow_identity"),
            ("NFL_SPREAD", "T4NFL-FLOW"): (None, None)}
    cells = [(mt, b, "shadow") for mt, b in rows] + [("MLB_PLAYER_PROP_HITS", "T1", "shadow")]
    c = d.classify_cells(cells, starts, lambda mt, b: rows.get((mt, b), "unmapped"))
    assert c["writing"] == ["NFL_SPREAD / T4NFL-ARITH", "NHL_MONEYLINE / T4NHL-ARITH", "MLB_MONEYLINE / T1"]
    assert c["stale"] == ["NFL_MONEYLINE / T4NFL-ARITH"] and c["no_rows"] == ["NFL_GAME_TOTAL / T4NFL-ARITH"]
    assert c["unverifiable"] == ["NBA_MONEYLINE / T1", "MLB_PLAYER_PROP_HITS / T1"]
    assert c["identity"] == {"writing": ["NFL_MONEYLINE / T4NFL-FLOW"], "stale": [], "no_rows": ["NFL_SPREAD / T4NFL-FLOW"]}


def test_identity_band_is_identity_even_with_no_mode_field():
    c = d.classify_cells([("NFL_GAME_TOTAL", "T4NFL-FLOW", "shadow")], {"NFL": LAST_NFL}, lambda mt, b: (LAST_NFL, None))
    assert c["writing"] == [] and c["identity"]["writing"] == ["NFL_GAME_TOTAL / T4NFL-FLOW"]


def test_off_the_box_is_na_never_zero(tmp_path):
    (m,) = d.breadth_honest(tmp_path, NOW)
    assert m["id"] == "B1H" and m["value"] == "n/a" and m["status"] == "UNAVAILABLE" and "0" != m["value"]
    out = d.render({"generated": "x", "measures": [m]})
    assert "n/a" in out


def test_end_to_end_on_a_fake_box(tmp_path, monkeypatch):
    monkeypatch.setattr(d, "sport_last_starts", lambda repo, now: {"MLB": H(900), "NFL": LAST_NFL, "NBA": H(2), "NHL": LAST_NHL})
    nfl, nhl = tmp_path / "data/shadow/nfl_inplay", tmp_path / "data/shadow/nhl_inplay"
    old = LAST_NFL - timedelta(days=3)      # NFL in-play last wrote 3 days before the last NFL game: the feed died
    for mt in ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL"):
        _row(nfl / f"{mt}_T4NFL-ARITH.jsonl", old, mode="arith")
        _row(nfl / f"{mt}_T4NFL-FLOW.jsonl", old, mode="flow_identity")
    for mt in ("NHL_MONEYLINE", "NHL_PUCK_LINE", "NHL_GAME_TOTAL"):
        _row(nhl / f"{mt}_T4NHL-ARITH.jsonl", H(0.2))
    _row(nhl / "NHL_MONEYLINE_T5.jsonl", H(0.3))
    (m,) = d.breadth_honest(tmp_path, NOW)
    assert m["status"] == "OK"
    det = m["detail"]
    assert "NFL_MONEYLINE / T4NFL-ARITH" in det["stale"] and "NFL_TEAM_TOTAL / T4NFL-ARITH" in det["stale"]
    assert set(det["identity"]["stale"]) == {f"{mt} / T4NFL-FLOW" for mt in ("NFL_MONEYLINE", "NFL_SPREAD", "NFL_GAME_TOTAL", "NFL_TEAM_TOTAL")}
    assert "NHL_PUCK_LINE / T5" in det["no_rows"] and "NHL_MONEYLINE / T5" not in det["no_rows"]          # only ML wrote T5 here
    assert "NHL_MONEYLINE / T4NHL-FLOW" not in det["stale"]     # NOT_IMPLEMENTED: the registry does not call it logging, so B1H does not either
    n_writing = int(m["value"].split(" writing")[0])
    assert n_writing == 4                                       # 3 NHL ARITH + NHL ML T5; nothing else on this fake box has a file in a mapped root
    assert "identity-copy (not counted)" in m["value"] and "4 identity-copy" in m["value"]


def test_challenger_directory_cannot_hide_a_dead_arm(tmp_path, monkeypatch):
    """GG-892: a fresh row in a neighbouring directory must not make this cell look alive; the file name is exact and the roots are fixed."""
    monkeypatch.setattr(d, "sport_last_starts", lambda repo, now: {"NFL": LAST_NFL, "MLB": None, "NBA": None, "NHL": None})
    (tmp_path / "data/shadow/nfl_inplay").mkdir(parents=True)
    _row(tmp_path / "exp_output/PREGAME_SHADOW_NFLV3/NFL_NFL_MONEYLINE_T1.jsonl", H(1))
    assert d.cell_ledger(tmp_path, "NFL_MONEYLINE", "T4NFL-ARITH") == []
    assert d.cell_ledger(tmp_path, "NFL_MONEYLINE", "T1") == []     # PREGAME_SHADOW does not exist here; the V3 dir is never read


def test_families_outside_the_ledger_map_are_unverifiable_not_no_rows(tmp_path):
    """First box read (12-05 17:13Z) listed these as 'no rows' because their ledgers are not in the map: a map gap must not read as silence.
    W148.5: combo and pass-yds are now mapped from their writers; MLB hits stay unmapped."""
    (tmp_path / "exp_output/PREGAME_SHADOW").mkdir(parents=True)
    (tmp_path / "data/shadow/nfl_inplay").mkdir(parents=True)
    assert d.cell_ledger(tmp_path, "MLB_PLAYER_PROP_HITS", "T1") is None
    assert d.cell_ledger(tmp_path, "NBA_SAME_GAME_COMBO", "T3") is None          # its directory is absent: cannot be verified, never 'no rows'
    assert d.cell_ledger(tmp_path, "NFL_PLAYER_PASS_YDS", "T1") is None
    assert d.cell_ledger(tmp_path, "NFL_MONEYLINE", "T4NFL-ARITH") == []     # a mapped cell with no file is still 'no rows'


def test_nfl_inplay_ledgers_are_found_by_the_writers_lower_case_name(tmp_path):
    """W148.5: run_nfl_inplay_shadow files rows by the market type's VALUE (nfl_moneyline_T4NFL-ARITH.jsonl); the map looked up the enum name only,
    so on a case-sensitive box every NFL in-play cell read 'no rows' whatever the directory held."""
    nfl = tmp_path / "data/shadow/nfl_inplay"
    _row(nfl / "nfl_moneyline_T4NFL-ARITH.jsonl", H(30))
    _row(nfl / "nfl_moneyline_T5.jsonl", H(1))
    assert [p.name.lower() for p in d.cell_ledger(tmp_path, "NFL_MONEYLINE", "T4NFL-ARITH")] == ["nfl_moneyline_t4nfl-arith.jsonl"]   # .lower(): a Mac checkout is case-insensitive
    assert [p.name.lower() for p in d.cell_ledger(tmp_path, "NFL_MONEYLINE", "T5")] == ["nfl_moneyline_t5.jsonl"]
    assert d.cell_ledger(tmp_path, "NFL_SPREAD", "T5") == []                 # exact name: a neighbour's file is never matched


def test_combo_is_one_file_for_every_band_filtered_by_the_rows_band(tmp_path):
    f = tmp_path / "exp_output/COMBO_SHADOW/NBA_SAME_GAME_COMBO.jsonl"
    _row(f, H(9), minutes_to_tip=30)  # pre-tag history: derived on read (T3 = 15-60 min out)
    _row(f, H(5), band="T3")
    _row(f, H(1), band="T2")          # a newer row of ANOTHER band must not make T3 look alive
    files = d.cell_ledger(tmp_path, "NBA_SAME_GAME_COMBO", "T3")
    assert files == [f]
    last, _ = d._last_row(files, NOW, d.cell_row_filter("NBA_SAME_GAME_COMBO", "T3"))
    assert last == H(5)
    last2, _ = d._last_row(files, NOW, d.cell_row_filter("NBA_SAME_GAME_COMBO", "T2"))
    assert last2 == H(1)


def test_passyds_t1_is_only_the_pre24h_slot_of_the_newest_daily_files(tmp_path):
    base = tmp_path / "exp_output/PREGAME_SHADOW_PASSYDS"
    for i in range(5):
        _row(base / f"snap_2026-11-0{i + 1}.jsonl", H(100 - i), slot="pre24h")
    _row(base / "snap_2026-11-05.jsonl", H(1), slot="pre30")      # newest row is pre30: not T1
    files = d.cell_ledger(tmp_path, "NFL_PLAYER_PASS_YDS", "T1")
    assert [p.name for p in files] == ["snap_2026-11-03.jsonl", "snap_2026-11-04.jsonl", "snap_2026-11-05.jsonl"]
    last, _ = d._last_row(files, NOW, d.cell_row_filter("NFL_PLAYER_PASS_YDS", "T1"))
    assert last == H(96)           # the 11-05 file's pre24h row, not its newer pre30 row


def test_mlb_hits_is_out_of_season_not_unverifiable_while_mlb_has_no_game_in_window():
    starts = {"MLB": H(900), "NFL": LAST_NFL}
    cells = [("MLB_PLAYER_PROP_HITS", "T1", "shadow"), ("NFL_PLAYER_PASS_YDS", "T1", "shadow")]
    c = d.classify_cells(cells, starts, lambda mt, b: "unmapped", now=NOW)
    assert c["out_of_season"] == ["MLB_PLAYER_PROP_HITS / T1"] and c["unverifiable"] == ["NFL_PLAYER_PASS_YDS / T1"]
    # in season (a game inside the window) an unmapped MLB cell is unverifiable again, never 'out of season'
    c2 = d.classify_cells(cells[:1], {"MLB": H(5)}, lambda mt, b: "unmapped", now=NOW)
    assert c2["out_of_season"] == [] and c2["unverifiable"] == ["MLB_PLAYER_PROP_HITS / T1"]
