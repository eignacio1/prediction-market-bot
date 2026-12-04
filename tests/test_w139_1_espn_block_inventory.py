"""W139.1: the ESPN-block inventory is read-only and reads what the box really has. Offline."""
import importlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
INV = importlib.import_module("espn_block_inventory")
NOW = datetime(2026, 12, 4, 12, 0, tzinfo=timezone.utc)


def _tree(tmp_path):
    raw = tmp_path / "data" / "raw" / "nba_props"
    raw.mkdir(parents=True)
    (raw / "tips.json").write_text(json.dumps({"2026-12-04|ATL|PHI": "2026-12-05T00:00Z", "2026-12-05|DAL|SAS": "2026-12-06T02:30Z"}))
    (raw / "tips_static.json").write_text(json.dumps(["2026-12-05|DAL|SAS"]))
    (raw / "box.json").write_text(json.dumps({"1": {"date": "2026-12-01"}, "2": {"date": "2026-12-02"}}))
    led = tmp_path / "exp_output" / "PREGAME_SHADOW_EXP047_C2"
    led.mkdir(parents=True)
    (led / "a.jsonl").write_text(json.dumps({"ts_utc": "2026-12-02T16:39:00+00:00"}) + "\n" + "not json\n")
    logs = tmp_path / "logs"
    logs.mkdir()
    (logs / "nba_engine_props_shadow.log").write_text(
        "refresh: espn_ok=False espn_calls=1 tips_espn=0 tips_static=2 box_games=2\n"
        "urllib.error.HTTPError: HTTP Error 403: Forbidden\n"
        "Traceback (most recent call last):\n  File \"x.py\", line 1, in <module>\n    boom()\nImportError: No module named 'pypdf'\nafter\n")
    return tmp_path


def test_tips_box_counts_static_and_dates(tmp_path):
    r = INV.tips_box(_tree(tmp_path), NOW)
    assert r["tips"]["keys"] == 2 and r["tips"]["from_static"] == 1 and r["tips"]["last"] == "2026-12-05"
    assert r["box"]["parses"] is True and r["box"]["games"] == 2 and r["box"]["latest_game_date"] == "2026-12-02"


def test_scan_log_finds_block_refresh_and_traceback(tmp_path):
    s = INV.scan_log(_tree(tmp_path) / "logs" / "nba_engine_props_shadow.log")
    assert "403" in s["last_block_line"] and s["last_refresh_line"].startswith("refresh: espn_ok=False")
    assert s["last_traceback"][-1].startswith("ImportError") and "after" not in s["last_traceback"]
    assert INV.scan_log(tmp_path / "nope.log") == {"present": False}


def test_last_row_ts_skips_garbage_and_newest_finds_files(tmp_path):
    t = _tree(tmp_path)
    f = INV.newest(t / "exp_output" / "PREGAME_SHADOW_EXP047_C2")
    assert f.name == "a.jsonl" and INV.last_row_ts(f) == "2026-12-02T16:39:00+00:00"
    assert INV.newest(t / "exp_output" / "absent") is None


def test_inventory_runs_read_only_without_probe(tmp_path, capsys):
    t = _tree(tmp_path)
    before = sorted((p, p.stat().st_mtime_ns) for p in t.rglob("*") if p.is_file())
    assert INV.main(["--root", str(t), "--now", "2026-12-04T12:00:00"]) == 0
    out = capsys.readouterr().out
    assert "props_refresh" in out and "nfl_injury" in out and "EXP-047-C2" in out and "probes" not in out
    assert before == sorted((p, p.stat().st_mtime_ns) for p in t.rglob("*") if p.is_file())     # wrote nothing


def test_every_consumer_host_is_a_known_consumer_not_a_workaround():
    hosts = " ".join(u for _, u in INV.PROBES)
    assert "site.web.api.espn.com" not in hosts and "site.web.api.espn.com" not in json.dumps(INV.CONSUMERS)


def test_box_task_is_allowlisted_read_only():
    import box_tasks
    cmd = box_tasks.TASKS["espn_block_inventory_read"]
    assert cmd.endswith("scripts/espn_block_inventory.py --probe") and ">" not in cmd and "install" not in cmd


def test_block_regex_ignores_a_session_id_and_finds_a_real_403():
    assert not INV.BLOCK.search("Session:  PT-4037A657")
    assert INV.BLOCK.search("REFUSED: upstream fetch failed: 403 Client Error: Forbidden for url: https://x")
    assert INV.BLOCK.search("urllib.error.HTTPError: HTTP Error 403: Forbidden")


def test_truncated_box_is_reported_not_raised_and_tracebacks_are_counted(tmp_path):
    t = _tree(tmp_path)
    (t / "data" / "raw" / "nba_props" / "box.json").write_text('{"1": {"date": "2026-12-0')
    assert INV.tips_box(t, NOW)["box"]["parses"] is False
    log = t / "logs" / "nba_engine_props_shadow.log"
    log.write_text(log.read_text() + "CHALLENGER_FAILED C2 run_id=x\n" + "Traceback (most recent call last):\n  File \"y\"\nImportError: No module named 'pypdf'\n")
    s = INV.scan_log(log)
    assert s["challenger_failed_lines"] == 1 and s["tracebacks_by_exception"] == {"ImportError: No module named 'pypdf'": 2}
