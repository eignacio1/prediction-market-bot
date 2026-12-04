"""W66.3 / W140.1: NFL injury snapshot, nflverse injuries + nflverse schedule, stamped with our own capture time (GG-732, GG-2037)."""
import importlib.util
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

spec = importlib.util.spec_from_file_location(
    "nfl_injury_snapshot", Path(__file__).resolve().parents[1] / "scripts" / "nfl_injury_snapshot.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

# Sunday 2026-10-11 13:30 ET = 17:30Z (EDT).  NOW is 12:00Z: 330 minutes before.
NOW = datetime(2026, 10, 11, 12, 0, tzinfo=timezone.utc)
META = {"source_url": "https://example/injuries_2026.parquet", "source_last_modified": "Sat, 10 Oct 2026 07:00:00 GMT",
        "source_sha256": "abc", "schedule_mtime_utc": "2026-10-11T06:00:00Z"}


def game(gid, day, time, home, away, week=5):
    return {"game_id": gid, "season": 2026, "week": week, "gameday": day, "gametime": time, "home_team": home, "away_team": away}


SCHED = pd.DataFrame([
    game("2026_05_PHI_JAX", "2026-10-11", "13:30", "JAX", "PHI"),     # 17:30Z, still ahead
    game("2026_05_CHI_GB", "2026-10-11", "07:00", "GB", "CHI"),       # 11:00Z, already started at NOW
    game("2026_05_LV_NE", "2026-10-11", "08:00", "NE", "LV"),         # 12:00Z == NOW: not strictly ahead
    game("2026_05_DAL_SEA", "2026-10-11", None, "SEA", "DAL"),        # no kickoff time on file
    game("2026_06_X_Y", "2026-10-25", "13:00", "NYG", "MIA", week=6)  # beyond the horizon
])


def inj(team, name, pos, report, practice, gid, week=5):
    return {"season": 2026, "week": week, "team": team, "gsis_id": gid, "position": pos, "full_name": name,
            "report_status": report, "report_primary_injury": "Ankle" if report else None, "report_secondary_injury": None,
            "practice_status": practice, "practice_primary_injury": None, "practice_secondary_injury": None}


FULL = "Full Participation in Practice"
INJ = pd.DataFrame([
    inj("JAX", "A QB", "QB", None, FULL, "10"),                     # QB kept even when healthy
    inj("JAX", "A WR", "WR", "Out", "Did Not Participate In Practice", "11"),
    inj("JAX", "A RB", "RB", None, FULL, "12"),                     # healthy non-QB: dropped
    inj("JAX", "A LB", "LB", None, "Limited Participation in Practice", "13"),   # practice limit alone is kept
    inj("PHI", "P QB", "QB", "Questionable", "Limited Participation in Practice", "20"),
    inj("GB", "G", "WR", "Out", None, "30"),                        # game already started
])


def test_only_pre_kickoff_games_strictly_after_now():
    games, no_ko = m.upcoming_games(SCHED, NOW)
    assert [g["game_id"] for g in games] == ["2026_05_PHI_JAX"]
    assert games[0]["kickoff_utc"] == "2026-10-11T17:30Z" and games[0]["minutes_to_kickoff"] == 330
    assert no_ko == 1                                              # the game with no gametime is counted, never guessed


def test_kickoff_converts_eastern_across_dst():
    assert m.kickoff_utc("2026-10-11", "13:30") == datetime(2026, 10, 11, 17, 30, tzinfo=timezone.utc)   # EDT
    assert m.kickoff_utc("2026-12-06", "13:00") == datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc)     # EST
    assert m.kickoff_utc("2026-12-06", None) is None


def test_rows_cover_the_slate_teams_and_qbs_only():
    games, _ = m.upcoming_games(SCHED, NOW)
    rows, present = m.build_rows(INJ, games)
    assert {r["name"] for r in rows} == {"A QB", "A WR", "A LB", "P QB"}
    assert all(r["game_id"] == "2026_05_PHI_JAX" for r in rows)
    assert present == {"2026_05_PHI_JAX": 5}


def test_snapshot_is_stamped_with_our_clock_and_carries_provenance_and_license(tmp_path):
    out = m.run(tmp_path, NOW, SCHED, INJ, META)
    assert out["status"] == "written" and out["qb_rows"] == 2
    snap = json.loads((tmp_path / "snapshots.jsonl").read_text())
    assert snap["captured_utc"] == "2026-10-11T12:00:00Z" and snap["schema_version"] == 2 and snap["source"] == "nflverse_injuries"
    assert "CC-BY-4.0" in snap["license"] and "GG-732" in snap["pit_basis"]
    assert snap["source_last_modified"] == META["source_last_modified"] and snap["source_sha256"] == "abc"
    assert snap["schedule_mtime_utc"] == "2026-10-11T06:00:00Z"
    assert "report_time" not in snap and "status_updated" not in json.dumps(snap["rows"])   # no invented upstream time


def test_a_snapshot_after_kickoff_is_never_written(tmp_path):
    after = datetime(2026, 10, 11, 17, 31, tzinfo=timezone.utc)
    out = m.run(tmp_path, after, SCHED, INJ, META)
    assert out["status"] == "no_upcoming_games" and not (tmp_path / "snapshots.jsonl").exists()
    exact = m.run(tmp_path, datetime(2026, 10, 11, 17, 30, tzinfo=timezone.utc), SCHED, INJ, META)
    assert exact["status"] == "no_upcoming_games"


def test_append_only_and_dedupe(tmp_path):
    a = m.run(tmp_path, NOW, SCHED, INJ, META)
    b = m.run(tmp_path, NOW, SCHED, INJ, {**META, "source_last_modified": "later"})   # upstream mtime alone is not a change
    assert a["status"] == "written" and b["status"] == "unchanged"
    assert len((tmp_path / "snapshots.jsonl").read_text().splitlines()) == 1
    assert len((tmp_path / "checks.jsonl").read_text().splitlines()) == 2
    inj2 = INJ.copy()
    inj2.loc[inj2.gsis_id == "10", "report_status"] = "Out"
    assert m.run(tmp_path, NOW, SCHED, inj2, META)["status"] == "written"
    assert len((tmp_path / "snapshots.jsonl").read_text().splitlines()) == 2


def test_week_not_yet_in_the_file_is_reported_not_read_as_no_injuries(tmp_path):
    inj_old = INJ.copy()
    inj_old["week"] = 4
    out = m.run(tmp_path, NOW, SCHED, inj_old, META)
    assert out["status"] == "injuries_not_published_for_week" and out["weeks"] == [5]
    assert not (tmp_path / "snapshots.jsonl").exists()


def test_one_game_without_rows_is_named(tmp_path):
    sched = pd.concat([SCHED, pd.DataFrame([game("2026_05_A_B", "2026-10-11", "16:25", "DEN", "KC")])], ignore_index=True)
    out = m.run(tmp_path, NOW, sched, INJ, META)
    assert out["status"] == "written" and out["games_without_injury_rows"] == ["2026_05_A_B"]


def test_no_games_writes_no_snapshot(tmp_path):
    out = m.run(tmp_path, datetime(2026, 10, 13, 6, 0, tzinfo=timezone.utc), SCHED.iloc[0:0], INJ, META)
    assert out["status"] == "no_upcoming_games" and not (tmp_path / "snapshots.jsonl").exists()


def test_script_has_no_espn_host():
    src = (Path(__file__).resolve().parents[1] / "scripts" / "nfl_injury_snapshot.py").read_text()
    assert "espn.com" not in src.replace("ESPN is not used", "") and "requests" not in src


def test_main_refuses_when_the_schedule_cache_is_missing(tmp_path, capsys):
    rc = m.main(["--store", str(tmp_path / "s"), "--schedule", str(tmp_path / "nope.parquet")])
    assert rc == 2 and "REFUSED" in capsys.readouterr().err and not (tmp_path / "s" / "snapshots.jsonl").exists()
