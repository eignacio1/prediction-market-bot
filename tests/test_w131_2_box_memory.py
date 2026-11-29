"""W131.2 / GG-2014: interpreter-only process count, OOM timestamps, and streamed loaders keep their semantics."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("bmr", ROOT / "scripts" / "box_memory_read.py")
bmr = importlib.util.module_from_spec(spec)
sys.modules["bmr"] = bmr
spec.loader.exec_module(bmr)


def test_is_interpreter_ignores_wrappers():
    assert bmr.is_interpreter(["/usr/bin/python3", "x.py"])
    assert bmr.is_interpreter(["python3.11", "x.py"])
    assert not bmr.is_interpreter(["/bin/sh", "-c", "python3 x.py"])
    assert not bmr.is_interpreter(["flock", "-n", "8", "python3"])
    assert not bmr.is_interpreter([])


def test_parse_oom_carries_timestamp():
    t = "2026-11-28T03:04:05+00:00 host kernel: Out of memory: Killed process 123 (python3) total-vm:1kB, anon-rss:204800kB, file-rss:0kB"
    r = bmr.parse_oom(t)
    assert r[0]["pid"] in (123, "123") and r[0]["ts"].startswith("2026-11-28T03:04:05")
    assert round(r[0]["anon_rss_mb"]) == 200


def test_pending_cancels_streamed(tmp_path):
    from prediction_market_bot.c5_execution import demo_fill_policy as d
    p = tmp_path / "log.jsonl"
    rows = [
        {"event": "cancel_scheduled", "order_id": "a"}, {"event": "cancel_scheduled", "order_id": "b"},
        {"event": "cancel_ok", "order_id": "a"},
    ]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    assert set(d.pending_cancels(p)) == {"b"}


def test_ledger_load_streamed_skips_torn_line(tmp_path):
    from prediction_market_bot.pregame_shadow.ledger import CellLedger
    led = CellLedger(tmp_path, "nba", "mt", "T3")
    led.path.write_text(json.dumps({"run_id": "r1", "market_ticker": "K1"}) + "\n{torn\n\n"
                        + json.dumps({"run_id": "r2", "market_ticker": "K2"}) + "\n")
    assert led._load() == {("r1", "K1"), ("r2", "K2")}


def test_w132_1_only_wanted_run_ids_held_and_dedup_exact(tmp_path):
    from prediction_market_bot.pregame_shadow.ledger import CellLedger, ROW_FIELDS
    led = CellLedger(tmp_path, "nba", "mt", "T3")
    led.path.write_text("".join(json.dumps({"run_id": f"old{i}", "market_ticker": "K"}) + "\n" for i in range(50)))
    assert not led._load(only_wanted=True)                      # no historical keys resident
    led._wanted.add("old7"); led._keys = None
    assert led._load(only_wanted=True) == {("old7", "K")}       # a repeated run_id is still caught
    row = {f: "x" for f in ROW_FIELDS}; row.update(run_id="old7", market_ticker="K")
    assert led.append(row) is False                              # duplicate rejected
    row["run_id"] = "new"
    assert led.append(row) is True and led.append(row) is False  # new run_id appended once
