"""W140.2 / GG-2036: the read-only staleness measure counts what the box has and has not got. Offline fixtures."""
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
M = importlib.import_module("nba_box_staleness_read")

KEYS = ["minutes", "points", "rebounds", "assists", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"]


def side(code, names):
    return {"team": {"abbreviation": code}, "statistics": [{"keys": KEYS, "athletes": [
        {"athlete": {"displayName": n}, "stats": ["30", "20", "5", "5", "2-5"]} for n in names]}]}


def game(date, home, away, hn, an):
    return {"date": date, "box": {"players": [side(home, hn), side(away, an)]}, "hdr": [f"{home}:home:100", f"{away}:away:90"]}


SCHED = {"snapshot_utc": "2026-12-01T00:00:00Z", "amendments": [],
         "games": [["2026-12-01", "ATL", "PHI", "2026-12-02T00:00Z"], ["2026-12-02", "ATL", "BOS", "2026-12-03T00:00Z"],
                   ["2026-12-02", "DAL", "SA", "2026-12-03T00:30Z"], ["2026-12-03", "NY", "GS", "2026-12-04T00:00Z"],
                   ["2026-12-04", "LAL", "DEN", "2026-12-05T00:00Z"]]}
NOW = datetime(2026, 12, 4, 6, 0, tzinfo=timezone.utc)


def test_expected_games_are_those_that_tipped_over_three_hours_ago():
    e = M.expected_games(NOW, "2026-12-02", SCHED, [])
    assert set(e) == {"2026-12-02|ATL|BOS", "2026-12-02|DAL|SAS", "2026-12-03|GSW|NYK"}       # 12-01 is before --since; 12-04 has not tipped


def test_missed_games_per_team_and_stale_players(tmp_path):
    box = {"1": game("2026-12-01", "ATL", "PHI", ["Trae"], ["Embiid"]), "2": game("2026-12-02", "DAL", "SA", ["Kyrie"], ["Wemby"])}
    e = M.expected_games(NOW, "2026-12-02", SCHED, [])
    bk = M.box_keys(box)
    assert bk == {"2026-12-01|ATL|PHI", "2026-12-02|DAL|SAS"}
    mt = M.team_missed(e, bk)
    assert mt == {"ATL": 1, "BOS": 1, "GSW": 1, "NYK": 1}
    assert M.stale_players(box, mt) == {0: 3, 1: 1}                 # Trae's team (ATL) missed one game; the other three are current


def test_players_store_keys_use_the_et_day_of_the_start():
    st = {"games": {"9": {"start_time_utc": "2026-12-03T00:30:00+00:00", "rows": [{"team": "DAL"}, {"team": "SAS"}]}}}
    assert M.player_store_keys(st) == {"2026-12-02|DAL|SAS"}        # 00:30Z is 7:30 pm ET the day before


def test_main_prints_and_writes_nothing(tmp_path, capsys, monkeypatch):
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "box.json").write_text(json.dumps({"1": game("2026-12-01", "ATL", "PHI", ["Trae"], ["Embiid"])}))
    monkeypatch.setattr(M.NS, "load", lambda path=None: SCHED)
    before = sorted(p.name for p in tmp_path.rglob("*"))
    assert M.main(["--raw", str(raw), "--players", str(tmp_path / "none.json"), "--now", "2026-12-04T06:00:00Z"]) == 0
    out = capsys.readouterr().out
    assert "expected since 2026-12-02: 3 games; missed in box.json: 3; missed in players_2027.json: 3" in out
    assert "NBA_PLAYER_THREES" in out and "NOT measured here" in out
    assert before == sorted(p.name for p in tmp_path.rglob("*"))


def test_box_task_is_allowlisted_read_only():
    import box_tasks
    cmd = box_tasks.TASKS["nba_box_staleness_read"]
    assert cmd.endswith("scripts/nba_box_staleness_read.py") and ">" not in cmd and "install" not in cmd
