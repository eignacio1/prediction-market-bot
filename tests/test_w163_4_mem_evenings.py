"""W163.4: mem_sample_read --evenings / --summary and the box key."""
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import mem_sample_read as R  # noqa: E402


def row(day, hh, mm, avail, top="nba_combo_shadow.py", mb=300.0, top2="pytest", mb2=139.0):
    return {"ts": datetime(2026, 12, day, hh, mm, tzinfo=timezone.utc), "avail": avail, "swap": 900.0, "load": 1.0,
            "top_mb": mb, "top": top, "top2_mb": mb2, "top2": top2}


ROWS = [row(16, 0, 10, 400), row(16, 0, 49, 163), row(16, 1, 59, 260), row(16, 2, 5, 500), row(16, 12, 0, 50), row(17, 0, 45, 231), row(17, 3, 1, 450)]


def test_hourly_minimum_and_blame_use_gate_hours_only():
    e = R.evening_attribution(ROWS, nights=7)
    assert e["per_hour_min"][0] == 163 and e["per_hour_min"][1] == 260 and e["per_hour_min"][2] == 500 and e["per_hour_min"][5] is None
    assert e["under"] == 3 and e["hours_seen"] == 5          # 12:00Z (avail 50) is outside 00Z-07Z
    assert e["blame"]["nba_combo_shadow.py"][0] == 3 and e["blame"]["pytest"][0] == 3


def test_nights_limit():
    e = R.evening_attribution(ROWS, nights=1)
    assert [d.day for d in e["dates"]] == [17] and e["hours_seen"] == 2


def test_summary_line_red_and_green():
    assert R.summary_line(ROWS).startswith("MEM GATE RED")
    assert R.summary_line([row(16, 1, 0, 400)]).startswith("MEM GATE GREEN")
    assert "NO SAMPLES" in R.summary_line([])


def test_box_key_is_read_only_and_allowlisted():
    import box_tasks as bt
    cmd = bt.TASKS["mem_evening_attrib"]
    assert "--evenings 7" in cmd and "--summary" in cmd and "ps -eo" in cmd
    assert not any(w in cmd for w in ("crontab -", "rm ", "systemctl", "kill", ">> ", "install"))
