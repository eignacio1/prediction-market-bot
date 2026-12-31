"""W188.3: the weekly football rebuild refuses broken input, keeps undated changes out and says when it is stale."""
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "12_EXPLORATORY" / "nfl_weekly_188"), str(ROOT / "scripts")]
pytest.importorskip("pandas")
import nfl_store_staleness as S  # noqa: E402
import rebuild as R  # noqa: E402

TEAMS = [f"T{i:02d}" for i in range(32)]
NOW = datetime(2027, 1, 9, tzinfo=timezone.utc)


def games():
    return [{"season": "2026", "week": "18", "home_team": TEAMS[i], "away_team": TEAMS[i + 16], "home_score": ""} for i in range(16)]


def doc(off=0.0, drop=0, as_of="2027-01-08T00:00:00Z"):
    state = {"as_of_utc": as_of, "off": {t: off for t in TEAMS}, "def": {t: 0.0 for t in TEAMS}}
    g = [{"home": TEAMS[i], "away": TEAMS[i + 16], "home_qb_name": "a", "away_qb_name": "b"} for i in range(16 - drop)]
    return {"built_utc": "2027-01-08T23:30:00Z", "weeks": [{"season": 2026, "week": 18, "state": state, "games": g}]}


@pytest.fixture(autouse=True)
def plain_codes(monkeypatch):
    monkeypatch.setattr(R, "PQ_code", lambda: (lambda t: t))


def test_a_good_build_is_promoted():
    assert R.checks(doc(0.5), doc(), games(), [{"x": 1}]) == []


@pytest.mark.parametrize("new,who,say", [
    (doc(drop=2), [{"x": 1}], "not in the file"),           # half a slate
    (doc(off=R.MAX_STEP + 1), [{"x": 1}], "moved more than"),  # a rating jump
    (doc(), [], "who-is-out list is empty"),
])
def test_three_broken_builds_are_refused(new, who, say):
    assert any(say in x for x in R.checks(new, doc(), games(), who))


def test_a_source_that_is_missing_is_refused(tmp_path):
    assert any("missing or empty source" in x for x in R.source_problems(tmp_path))


def test_an_undated_change_stays_out_and_no_page_text_is_kept():
    needs = [{"id": "N2026-18-AAA", "game_date": "2027-01-10"}, {"id": "N2026-18-BBB", "game_date": "2027-01-10"},
             {"id": "N2026-18-CCC", "game_date": "2027-01-10"}]
    replies = [{"id": "N2026-18-AAA", "verdict": "CONFIRMED", "first_date": "2027-01-06", "quote": "words", "page_url": "u"},
               {"id": "N2026-18-BBB", "verdict": "CONFIRMED", "first_date": ""},
               {"id": "N2026-18-CCC", "verdict": "CONFIRMED", "first_date": "2027-01-11"}]   # published after the game
    needs = [{**{k: "x" for k in R.NEED_COLS}, **n} for n in needs]
    add, left = R.flow(needs, [], replies)
    assert [r["id"] for r in add] == ["N2026-18-AAA"]
    assert [r["id"] for r in left] == ["N2026-18-BBB", "N2026-18-CCC"]
    assert "quote" not in add[0] and "page_url" not in add[0]


def test_depth_charts_keep_quarterbacks_in_both_layouts():
    new = b"dt,pos_abb,gsis_id\nx,QB,1\nx,WR,2\n"
    old = b"depth_position,gsis_id\nQB,1\nRG,2\n"
    for body in (new, old):
        rows = list(csv.DictReader(R.qb_rows(body).decode().splitlines()))
        assert [r["gsis_id"] for r in rows] == ["1"]


def test_the_scan_is_red_on_old_ratings_and_quiet_on_fresh():
    needs = "id,season\nN2026-18-AAA,2026\n"
    assert not S.ratings_line(NOW, json.dumps(doc()), needs).startswith("  RED")
    assert "1 quarterback changes wait" in S.ratings_line(NOW, json.dumps(doc()), needs)
    assert S.ratings_line(datetime(2027, 1, 14, tzinfo=timezone.utc), json.dumps(doc()), "").startswith("  RED")
    assert S.ratings_line(NOW, None, None).startswith("  RED")


def test_the_job_is_off_unless_switched_on():
    text = (ROOT / ".github" / "workflows" / "nfl_ratings_weekly.yml").read_text()
    assert "vars.PM_NFL_WEEKLY_REBUILD == 'on'" in text and 'PYTHONHASHSEED: "0"' in text
