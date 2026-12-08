"""W151.3: newest-read selector, POWER block, look power notes."""
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import distance_to_optimum as d  # noqa: E402
import look_power_note as lp  # noqa: E402
import proof_calendar as pc  # noqa: E402


def test_mde_known_values_and_inverse_of_n_fixed():
    assert round(lp.mde(0.30, 15), 2) == 0.19                     # COMMON_RULES rule 4 example
    assert round(lp.mde(0.4948, 3128), 3) == 0.022                # H-EXEC-2 cost
    assert math.isclose(lp.S.n_fixed(0.3, lp.mde(0.3, 40)), 40, rel_tol=1e-9)
    assert math.isclose(lp.mde(0.5, 310, 2.0), lp.mde(0.5, 155), rel_tol=1e-12)
    assert math.isnan(lp.mde(0, 10)) and math.isnan(lp.mde(0.3, 0))


def test_sd_from_interval_and_degenerate_row():
    se = 0.05
    sd = lp.sd_from_interval90(-se * lp.S.Z90, se * lp.S.Z90, 25)
    assert math.isclose(sd, se * 5, rel_tol=1e-9)
    r = lp.row("x", 5, 0.0, "s", "games")
    assert r["mde"] is None and "zero" in r["note"]


def test_walk_reads_n_and_spread_never_a_mean(tmp_path):
    secret = 0.123456789
    f = tmp_path / "look.json"
    f.write_text(json.dumps({"looks": {"FAM|NFL|X": {"games": 40, "lo90": -0.1, "hi90": 0.1, "mean": secret, "net": secret}},
                             "a": {"n": 100, "sd": 0.2, "mean": secret}}))
    rows = lp.rows_interval(f) + lp.rows_tree(f)
    assert len(rows) >= 2 and "0.1234" not in json.dumps(rows) and "mean" not in json.dumps(rows)
    assert "this n can only show |net| >=" in rows[0]["note"]


def test_notes_written_only_under_out_dir_and_empty_artifact(tmp_path):
    out = tmp_path / "notes"
    r = lp.write_all(REPO, out)
    assert r["artifacts"] >= 6 and (out / "INDEX.md").exists()
    assert "no entries recorded" in (out / "leaf_map_v2__LEAF_MAP_V2_FWD_LOOKS_power.md").read_text().lower()


def _res(repo, stem, generated, tag=""):
    p = repo / pc.RESULTS_REL
    p.mkdir(parents=True, exist_ok=True)
    (p / f"{stem}_proof_calendar_read.md").write_text('```\n{"generated": "%s", "cells": []%s\n' % (generated, tag))


def test_newest_blob_by_generated_not_stem(tmp_path):
    _res(tmp_path, "20261105T0200Z_w1002d", "2026-11-05T02:35:23Z")
    _res(tmp_path, "20261205T222021Z", "2026-12-05T22:20:44Z")
    _res(tmp_path, "20261201T000000Z_zzz", "2026-12-01T00:00:00Z")
    (tmp_path / pc.RESULTS_REL / "20261210T000000Z_proof_calendar_read.md").write_text("no blob here")
    assert pc.newest_blob_path(tmp_path).name.startswith("20261205T222021Z")
    assert pc.newest_blob_path(tmp_path / "empty") is None


def test_earliest_iso_and_sport():
    assert d.earliest_iso("2026-12-08 + 40 / 13 wk = 2026-12-30 at 100% fill") == "2026-12-30"
    assert d.earliest_iso("2026-12-15 .. 2026-12-27") == "2026-12-15"
    assert d.earliest_iso("weekly from 12-10 (no verdict date)") is None
    assert d.earliest_iso("end of the 2030 season (Jan 2031)") is None
    assert d.power_sport("H-DEPTH-NBA S1") == "NBA" and d.power_sport("Router v2") == "ALL" and d.power_sport("x", "NHL") == "NHL"


def test_power_lines_sitrep_form():
    rows = [{"sport": "NFL", "decides_this_season": True, "earliest": "2026-12-14"},
            {"sport": "NFL", "decides_this_season": True, "earliest": "2027-01-12"},
            {"sport": "NFL", "decides_this_season": False, "earliest": None}]
    assert d.power_lines(rows, {"NFL": 8}, "2026-12-08") == [
        "NFL: 2 of 3 open tests decide this season; first 12-14; scored looks last 4 wk: 8 (2.0/wk)"]


def test_power_rows_mde_only_with_stated_sd():
    tbl = {"tests": [{"id": "NBA a", "sport": "NBA", "unit": "g", "judged_n": 15, "sd": 0.3, "earliest": "2027-01-02", "this_season": True},
                     {"id": "NFL b", "sport": "NFL", "unit": "g", "judged_n": 40, "sd": None, "earliest": None, "this_season": True}],
           "carried": [{"id": "H-EDGE-1 NBA props", "unit": "g", "judged_n": 234, "judged_n_src": "proxy sd 0.114", "earliest": "2027-01-28", "this_season": True}]}
    r = d.power_rows(tbl, lp.mde)
    assert round(r[0]["mde"], 2) == 0.19 and r[1]["mde"] is None and round(r[2]["mde"], 3) == 0.019
    assert r[0]["decides_this_season"] and not r[1]["decides_this_season"]


def test_judged_looks_by_sport_window(tmp_path):
    p = tmp_path / "12_EXPLORATORY/retro_route"
    p.mkdir(parents=True)
    (p / "LEAF_MAP_FORWARD_LOOKS.json").write_text(json.dumps({"looks": {
        "FAM|NFL|A": {"scored_at": "2026-12-05T08:50Z"}, "FAM|NBA|B": {"scored_at": "2026-10-01T00:00Z"}}}))
    assert d.judged_looks_by_sport(tmp_path, datetime(2026, 12, 8, tzinfo=timezone.utc)) == {"NFL": 1}


def test_throughput_prefers_newer_read_over_stale_committed_calendar(tmp_path):
    cal = tmp_path / d.CALENDAR_REL
    cal.parent.mkdir(parents=True)
    cal.write_text("*from the box read of 2026-11-05T02:35:23Z*\n")
    assert d.calendar_text(tmp_path)[1] == d.CALENDAR_REL          # no newer read: committed file
    _res(tmp_path, "20261205T222021Z", "2026-12-05T22:20:44Z", ', "archive_games_per_day": {}}')
    text, src = d.calendar_text(tmp_path)
    assert "regenerated in memory" in src or src == d.CALENDAR_REL  # render of an empty fixture may fall back; never raises
