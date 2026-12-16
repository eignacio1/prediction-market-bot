import datetime as dt
import importlib.util
import pathlib

spec = importlib.util.spec_from_file_location("muse_check", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "muse_check.py")
mc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mc)
UTC = dt.timezone.utc


import pytest


@pytest.fixture(autouse=True)
def _fixed_test_plan(monkeypatch, request):
    """Logic tests use their own fixed plan (the 12-08 one), so a weekly plan change in MUSE_PLAN.json never breaks them."""
    if request.node.name == "test_plan_comes_from_the_plan_file":
        return
    for k, v in {"PLAN_WEEK": 83, "CAP_Q_DAY": 5, "CAP_Q_WEEK": 35, "CAP_NONSNAP_DAY": 15}.items():
        monkeypatch.setattr(mc, k, v)


def _now(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=UTC)


def test_week_start_and_clean_day():
    text = "2026-12-08T05:00:10Z main-agent week-setup\n2026-12-08T06:00:05Z queue-daily-099 queue usage=3%\n"
    b = mc.heartbeat_budget(text, _now("2026-12-08T06:30"))
    assert b["findings"] == []
    assert "2 runs this week" in b["line"] and f"q 1/{mc.CAP_Q_WEEK}" in b["line"]


def test_queue_cap_and_usage_burn():
    lines = ["2026-12-09T%02d:00:00Z queue-daily-0%02d queue usage=%d%%" % (h, h, 10 + h) for h in range(16, 23)]
    b = mc.heartbeat_budget("\n".join(lines), _now("2026-12-09T23:00"))
    msgs = " ".join(b["findings"])
    assert "OVER CAP" in msgs  # 7 queue runs on the same PT day
    assert "USAGE BURN" in msgs  # 32% used at ~26% of the week


def test_last_week_not_counted():
    text = "2026-12-07T10:00:00Z queue-daily-001 queue usage=90%\n2026-12-08T06:00:00Z queue-daily-099 queue usage=2%\n"
    b = mc.heartbeat_budget(text, _now("2026-12-08T07:00"))
    assert f"q 1/{mc.CAP_Q_WEEK}" in b["line"] and b["findings"] == []


def test_plan_comes_from_the_plan_file():
    p = mc.load_plan()
    assert mc.PLAN_WEEK == p["runs_week"] and mc.CAP_Q_WEEK == p["queue_per_week"]
    assert mc.RETIRED == set(p["retired"])
