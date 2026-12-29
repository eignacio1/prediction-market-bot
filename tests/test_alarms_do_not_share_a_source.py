"""W184.1 (GG-2194): an alarm must not judge a job from the job's own inputs alone.
Applies when: an arm is added to silent_arms, a second source changes, or a schedule loader changes. Doesn't: prove the second source is
right, or cover alarms outside silent_arms (those are listed in 12_EXPLORATORY/second_copy_184/RESULT_W184_1.md). Reads repo files only."""
import json
import shutil
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from prediction_market_bot.pregame_shadow import silent_arms as sa

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 12, 28, 20, tzinfo=timezone.utc)      # NBA, NFL and NHL all in season
INSTALL_DIRS = ["exp_output/COMBO_SHADOW", "exp_output/COMBO_RFQ_DEMO", "data/shadow/nhl_inplay", "data/shadow/nfl_inplay",
                "exp_output/PREGAME_SHADOW_EXP047_C1"]


def _repo(tmp_path, second=True) -> Path:
    """A server with none of the runners' schedule stores: only what the alarm has of its own."""
    for d in INSTALL_DIRS:
        (tmp_path / d).mkdir(parents=True)
    if second:
        for rel in sa.SECOND_SOURCES.values():
            (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / rel, tmp_path / rel)
    return tmp_path


def test_every_arm_has_its_own_eyes_or_is_named_blind(tmp_path, monkeypatch):
    def gone(*a, **k):
        raise FileNotFoundError("runner store")
    for name in ("_mlb_starts", "_nfl_starts", "_nhl_starts", "_nba_games", "_nba_engine_starts"):
        monkeypatch.setattr(sa, name, gone)
    arms = sa.load_inputs(_repo(tmp_path), now=NOW)
    assert {i.spec.key for i in arms} == set(sa.SPECS)
    recent = lambda i: any(NOW - timedelta(days=7) <= t <= NOW for t in (i.game_starts or []))  # noqa: E731
    unsighted = {i.spec.key for i in arms if not recent(i)} - {"nfl_v3_challenger"}             # judged only while its switch is on
    assert unsighted == set(sa.BLIND), "a new alarm shares its source with the job it watches: give it a second source or name it in BLIND"


def test_second_sources_are_committed_files_no_runner_writes():
    for rel in sa.SECOND_SOURCES.values():
        assert (ROOT / rel).is_file(), rel
        assert rel.startswith(("data/reference/", "data/schedules/")), rel
    scheduled = "".join(p.read_text() for p in (ROOT / "deploy").glob("*cron*") if p.is_file())
    assert "vendor_nba_schedule" not in scheduled


def _broken_december_store():
    """GG-2194 as it was: the scoreboard store held games through the 12-24 ET slate and nothing after."""
    return [{"season_type": 2, "start_time_utc": f"2026-12-{d:02d}T00:00:00Z"} for d in (20, 21, 22, 23, 24, 25)]


@pytest.mark.parametrize("second,status", [(False, "idle"), (True, "silent")])
def test_december_broken_nba_schedule_replayed(tmp_path, monkeypatch, second, status):
    now = datetime(2026, 12, 27, 6, tzinfo=timezone.utc)
    repo = _repo(tmp_path, second)
    monkeypatch.setattr(sa, "_nba_games", lambda r: _broken_december_store())
    led = repo / "exp_output" / "PREGAME_SHADOW"
    led.mkdir(parents=True)
    (led / "NBA_NBA_SPREAD_T3.jsonl").write_text(json.dumps({"ts_utc": "2026-12-24T23:30:00Z"}) + "\n")
    got = {a.spec.key: sa.evaluate_arm(a, now) for a in sa.load_inputs(repo, now=now)}["nba_shadow"]
    # False = the alarm as it was (asks the patient); True = the alarm fires on its own, without a sibling arm to lean on
    assert got["status"] == status, got["text"]


def test_a_day_the_store_has_keeps_the_stores_times(tmp_path):
    repo = _repo(tmp_path)
    second = sa._second_starts(repo, "NFL")
    moved = [t + timedelta(hours=3) for t in second if t.astimezone(sa._ET).date().isoformat() == "2026-12-20"]
    got = sa._with_second(repo, "NFL", lambda: moved)
    day = [t for t in got if t.astimezone(sa._ET).date().isoformat() == "2026-12-20"]
    assert moved and day == sorted(moved) and len(got) == len(second)


def test_an_unreadable_second_source_changes_nothing(tmp_path):
    repo = _repo(tmp_path, second=False)
    (repo / "data" / "reference").mkdir(parents=True)
    (repo / sa.SECOND_SOURCES["NHL"]).write_text("{torn")
    t = [datetime(2026, 12, 9, 18, tzinfo=timezone.utc)]
    assert sa._with_second(repo, "NHL", lambda: t) == t
    with pytest.raises(RuntimeError):
        sa._with_second(repo, "NHL", lambda: (_ for _ in ()).throw(RuntimeError("store")))
