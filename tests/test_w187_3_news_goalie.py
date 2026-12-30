"""W187.3: the news poller (no network), the status-only goalie file, and hockey's late goalie pass. All switches default OFF."""
import importlib.util
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from prediction_market_bot.archive_intake import snapshots as sn  # noqa: E402
from prediction_market_bot.board_draws.box_sources import NhlBoxSource  # noqa: E402
import run_nhl_late_reprice as L  # noqa: E402

FLOW = ROOT / ".github" / "workflows" / "muse_live_refresh.yml"
NOW = datetime(2026, 12, 19, 22, 30, tzinfo=timezone.utc)
KEY = "TOR-NYR-2026-12-19"


def status_row(t="2026-12-19T22:00:00Z", home="A", away="B"):
    return {"game_id": KEY, "home_team": "h", "away_team": "a", "home_goalie": home, "away_goalie": away, "home_status": "Confirmed",
            "away_status": "Projected", "snapshot_at_utc": t, "source_url": "https://x"}


def jl(*rows):
    return b"".join(json.dumps(r).encode() + b"\n" for r in rows)


# ---- the status-only goalie file -------------------------------------------------------------------------------------------------
def test_status_rows_are_refused_until_the_switch_is_on(monkeypatch):
    monkeypatch.delenv(sn.STATUS_ROWS_KEY, raising=False)
    off = sn.validate_rows("nhl", "goalies", jl(status_row()))
    assert off and "home_confirmed" in off[0]
    monkeypatch.setenv(sn.STATUS_ROWS_KEY, "on")
    assert sn.validate_rows("nhl", "goalies", jl(status_row())) == []
    bare = {k: v for k, v in status_row().items() if not k.endswith("_status")}
    assert sn.validate_rows("nhl", "goalies", jl(bare))                     # neither field: still refused


def test_a_status_row_names_the_goalie_and_says_who_is_confirmed():
    from prediction_market_bot.nhl_engine.board_draws_v1 import starter_from_snapshot
    got = starter_from_snapshot([status_row()], KEY, NOW)
    assert got["home"] == {"name": "A", "confirmed": True} and got["away"] == {"name": "B", "confirmed": False}


# ---- the pass: nothing moves unless a goalie does --------------------------------------------------------------------------------
def rec(goalies, pending=False, tip="2026-12-20T00:00:00+00:00"):
    return {"game_key": "nhl:26DEC19NYRTOR", "snapshot_key": KEY, "tip": tip, "goalies": goalies, "pending": pending}


@pytest.mark.parametrize("had,now,pending,want", [
    ([None, None], ["A", "B"], False, "reprice"), (["A", "B"], ["A", "C"], False, "reprice"), (["A", "B"], ["A", "B"], False, "no_change"),
    (["A", "B"], ["A", "B"], True, "owed"), ([None, None], [None, None], False, "not_named"), (["A", "B"], [None, None], False, "not_named"),
    (["A", None], ["A", None], False, "no_change")])
def test_status(had, now, pending, want):
    assert L.status(rec(had, pending), now) == want


def day_dir(tmp_path, *rows):
    d = tmp_path / "muse"
    d.mkdir(exist_ok=True)
    (d / "goalies-2026-12-19.jsonl").write_bytes(jl(*rows))
    return d


def test_the_newest_row_at_or_before_now_wins(tmp_path):
    d = day_dir(tmp_path, status_row("2026-12-19T20:00:00Z", "A", "B"), status_row("2026-12-19T23:00:00Z", "Z", "B"))
    assert L.named_now(d, KEY, NOW) == ["A", "B"]
    assert L.named_now(tmp_path / "none", KEY, NOW) == [None, None]


def save(tmp_path, r, name="26DEC19NYRTOR"):
    fp = tmp_path / "draws" / "nhl" / f"{name}.inputs.json"
    fp.parent.mkdir(parents=True, exist_ok=True)
    fp.write_text(json.dumps(r))
    return fp


def test_a_started_game_is_never_read_and_an_old_record_is_removed(tmp_path):
    started = save(tmp_path, rec([None, None], tip="2026-12-19T22:00:00+00:00"))
    old = save(tmp_path, rec([None, None], tip="2026-12-10T00:00:00+00:00"), "26DEC09NYRTOR")
    assert L.records(str(tmp_path / "draws"), NOW, str(day_dir(tmp_path, status_row()))) == []
    assert started.exists() and not old.exists()


def test_switch_off_and_nothing_moved_start_no_process(tmp_path, monkeypatch, capsys):
    def never(*a, **k):
        raise AssertionError("a process was started")
    save(tmp_path, rec(["A", "B"], tip="2099-01-01T00:00:00+00:00"))
    args = ["--draws-root", str(tmp_path / "draws"), "--muse-dir", str(day_dir(tmp_path, status_row()))]
    monkeypatch.delenv(L.SWITCH, raising=False)
    assert L.main(args, runner=never) == 0 and "nothing read" in capsys.readouterr().out
    monkeypatch.setenv(L.SWITCH, "on")
    monkeypatch.setattr(L, "datetime", type("D", (datetime,), {"now": classmethod(lambda cls, tz=None: NOW)}))
    assert L.main(args, runner=never) == 0 and "nothing_moved" in capsys.readouterr().out


def test_save_late_off_writes_and_removes_nothing(tmp_path, monkeypatch):
    monkeypatch.delenv(L.SWITCH, raising=False)
    fp = tmp_path / "g.inputs.json"
    fp.write_text("{}")
    NhlBoxSource().save_late(tmp_path / "g.npz", None)
    assert fp.read_text() == "{}" and list(tmp_path.iterdir()) == [fp]
    monkeypatch.setenv(L.SWITCH, "on")
    NhlBoxSource().save_late(tmp_path / "g.npz", type("D", (), {"game_id": "nhl:x"})())
    assert not fp.exists()                      # no inputs for this build: the older file goes


# ---- the alarm -------------------------------------------------------------------------------------------------------------------
def fetch(url):
    return {"gameWeek": [{"date": "2026-12-19", "games": [{"startTimeUTC": "2026-12-19T18:00:00Z"}, {"startTimeUTC": "2026-12-20T00:00:00Z"}]}]}


def test_alarm_when_a_game_started_with_no_file_from_that_day(tmp_path):
    lines = L.alarm(NOW, live_root=tmp_path, fetch=fetch)
    assert any(x.startswith("nhl goalies: 1 game(s)") for x in lines)
    (tmp_path / "nhl").mkdir()
    (tmp_path / "nhl" / "goalies-2026-12-19.jsonl").write_bytes(jl(status_row("2026-12-19T15:00:00Z")))
    assert not any(x.startswith("nhl") for x in L.alarm(NOW, live_root=tmp_path, fetch=fetch))


def test_alarm_says_an_unreadable_schedule_and_stays_quiet(tmp_path, capsys):
    def broken(url):
        raise OSError("down")
    assert not any(x.startswith("nhl") for x in L.alarm(NOW, live_root=tmp_path, fetch=broken))
    assert "schedule unreadable" in capsys.readouterr().out


# ---- the poller: off as shipped; on, it cannot loop, pile up or commit an empty change --------------------------------------------
def poller_on():
    spec = importlib.util.spec_from_file_location("poller_on", ROOT / "12_EXPLORATORY" / "nhl_goalie_187" / "poller_on.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_turned_on_the_chain_has_one_runner_and_two_revivals():
    y = yaml.safe_load(poller_on().turn_on(FLOW.read_text()))
    on = y.get("on") or y[True]
    assert [c["cron"] for c in on["schedule"]] == ["7 8 * * *", "7 14 * * *"]
    assert y["permissions"] == {"contents": "write", "actions": "write"} and y["env"]["SCHEDULE_POLL"] == "10"
    assert y["concurrency"] == {"group": "muse-live-refresh", "cancel-in-progress": False}
    assert y["jobs"]["refresh"]["timeout-minutes"] == 360


def loop_script():
    steps = yaml.safe_load(FLOW.read_text())["jobs"]["refresh"]["steps"]
    return next(s["run"] for s in steps if str(s.get("name", "")).startswith("Keep looking"))


STUB_VENDOR = '''import os, pathlib, sys
if "--verify" in sys.argv: sys.exit(0)
live = pathlib.Path("qualitative_data/archive_vendor/snapshots/live")
n = pathlib.Path(os.environ["N"]); i = int(n.read_text()) + 1; n.write_text(str(i))
(live / "HEARTBEAT.json").write_text('{"fetched_at_utc": "2099-01-01T00:00:%02dZ"}' % i)
if i == 2: (live / "goalies.jsonl").write_text("new\\n")
sys.exit(int(os.environ.get("RC", "0")))
'''


def run_loop(tmp_path, rc="0", alarm_exit=0, poll="10"):
    def git(*a, cwd):
        return subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True, text=True).stdout
    origin, work, bin_ = tmp_path / "origin.git", tmp_path / "work", tmp_path / "bin"
    bin_.mkdir()
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True)
    subprocess.run(["git", "clone", "-q", str(origin), str(work)], check=True, capture_output=True)
    live = work / "qualitative_data/archive_vendor/snapshots/live"
    live.mkdir(parents=True)
    (live / "HEARTBEAT.json").write_text('{"fetched_at_utc": "2099-01-01T00:00:00Z"}')
    (work / "scripts").mkdir()
    (work / "scripts" / "muse_snapshot_vendor.py").write_text(STUB_VENDOR)
    (work / "scripts" / "run_nhl_late_reprice.py").write_text(f"raise SystemExit({alarm_exit})\n")
    for k, v in (("user.name", "t"), ("user.email", "t@t")):
        git("config", k, v, cwd=work)
    git("add", "scripts", "qualitative_data", cwd=work)
    git("commit", "-q", "-m", "base", cwd=work)
    git("push", "-q", "origin", "HEAD:main", cwd=work)
    (bin_ / "gh").write_text(f'#!/bin/sh\necho "$@" >> "{tmp_path}/dispatched"\n')
    (bin_ / "gh").chmod(0o755)
    (tmp_path / "n").write_text("0")
    env = {"PATH": f"{bin_}:{os.path.dirname(sys.executable)}:/usr/bin:/bin", "HOME": str(tmp_path), "INPUT_POLL": poll, "GITHUB_EVENT_NAME": "workflow_dispatch",
           "SCHEDULE_POLL": "0", "LIVE_DIR": "qualitative_data/archive_vendor/snapshots/live", "FAMILIES": "", "DISPATCH_TOKEN": "x", "N": str(tmp_path / "n"), "RC": rc}
    r = subprocess.run(["bash", "-e", "-c", "sleep(){ SECONDS=$((SECONDS+$1)); }\n" + loop_script()], cwd=work, env=env, capture_output=True,
                       text=True, timeout=300)
    log = git("log", "--format=%s", "--name-only", "main", cwd=origin)
    dispatched = (tmp_path / "dispatched").read_text().splitlines() if (tmp_path / "dispatched").exists() else []
    return r, log, int((tmp_path / "n").read_text()), dispatched


def test_loop_ends_dispatches_once_and_commits_only_new_news(tmp_path):
    r, log, looks, dispatched = run_loop(tmp_path)
    assert r.returncode == 0, r.stderr
    assert looks == 33 and len(dispatched) == 1                  # 5.5 h of 10-minute looks, then one successor
    assert log.count("Muse live: poll") == 1 and "goalies.jsonl" in log          # 33 heartbeat changes, one commit


def test_loop_goes_red_after_handing_on(tmp_path):
    r, _log, _looks, dispatched = run_loop(tmp_path, alarm_exit=4)
    assert r.returncode == 1 and len(dispatched) == 1


def test_loop_off_does_nothing(tmp_path):
    r, log, looks, dispatched = run_loop(tmp_path, poll="0")
    assert r.returncode == 0 and "poller off" in r.stdout and looks == 0 and dispatched == [] and "poll " not in log
