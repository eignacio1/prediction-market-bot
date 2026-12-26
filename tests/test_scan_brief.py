"""GG-2196: the short scan hid a scheduled job that failed three weeks running, and showed nothing for checks that never ran."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import scan_brief  # noqa: E402


def test_a_failed_scheduled_job_and_an_unrun_check_are_both_shown():
    text = """GITHUB ACTIONS STATUS (W68.1):
  NFL Event Store: last=failure (schedule, 85.7h ago)  *** ALARM: scheduled job ran and FAILED ***
  Docs Guard: last=success (push, 0.1h ago)
DEPLOY TRUTH (x):
  UNREACHABLE -- could not read VPS deployed HEAD
"""
    rows = scan_brief.brief(text)
    assert any("NFL Event Store" in r for r in rows) and not any("Docs Guard" in r for r in rows)
    assert rows[0].startswith("NOT CHECKED") and "DEPLOY TRUTH" in rows[0]


def test_a_clean_scan_stays_quiet():
    assert scan_brief.brief("DEPLOY TRUTH (x):\n  ok\n") == []
