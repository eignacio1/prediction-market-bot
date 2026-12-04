"""W139.1 / GG-2033: vendored NBA tip times as the tips.json fallback while ESPN 403s the box. Offline; no network, no ESPN host."""
import importlib
import json
import sys
import urllib.error
from datetime import datetime, timezone
from pathlib import Path

import pytest

from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
RUN = importlib.import_module("run_nba_engine_props_shadow")

T = lambda s: datetime.fromisoformat(s).replace(tzinfo=timezone.utc)   # noqa: E731
DOC = {"snapshot_utc": "2026-12-04T00:49:00Z",
       "games": [["2026-12-04", "ATL", "PHI", "2026-12-05T00:00Z"], ["2026-12-04", "DAL", "SA", "2026-12-05T02:30Z"],
                 ["2026-12-06", "GS", "NY", "2026-12-07T00:30Z"]],
       "amendments": []}


def test_point_in_time_base_snapshot():
    assert NS.tips_for(T("2026-12-04T00:48:59"), "2026-12-04", "2026-12-06", data=DOC) == {}      # before the file was known
    got = NS.tips_for(T("2026-12-04T00:49:00"), "2026-12-04", "2026-12-06", data=DOC)
    assert got["2026-12-04|ATL|PHI"] == "2026-12-05T00:00Z"
    assert "2026-12-04|DAL|SAS" in got and "2026-12-06|GSW|NYK" in got        # ESPN abbreviations -> Kalshi codes, sorted
    assert set(NS.tips_for(T("2026-12-05T00:00:00"), "2026-12-04", "2026-12-04", data=DOC)) == {"2026-12-04|ATL|PHI", "2026-12-04|DAL|SAS"}


def test_amendment_applies_only_from_known_at():
    d = {**DOC, "amendments": [{"date_et": "2026-12-04", "home": "ATL", "away": "PHI", "tip_utc": "2026-12-05T01:00Z",
                                "known_at": "2026-12-04T18:00:00Z"}]}
    before = NS.tips_for(T("2026-12-04T17:59:59"), "2026-12-04", "2026-12-06", data=d)
    after = NS.tips_for(T("2026-12-04T18:00:00"), "2026-12-04", "2026-12-06", data=d)
    assert before["2026-12-04|ATL|PHI"] == "2026-12-05T00:00Z" and after["2026-12-04|ATL|PHI"] == "2026-12-05T01:00Z"


def test_amendment_moving_the_et_day_drops_the_old_key():
    d = {**DOC, "amendments": [{"old_date_et": "2026-12-04", "date_et": "2026-12-05", "home": "ATL", "away": "PHI",
                                "tip_utc": "2026-12-06T00:00Z", "known_at": "2026-12-04T10:00:00Z"}]}
    got = NS.tips_for(T("2026-12-04T12:00:00"), "2026-12-04", "2026-12-06", data=d)
    assert "2026-12-04|ATL|PHI" not in got and got["2026-12-05|ATL|PHI"] == "2026-12-06T00:00Z"


def test_missing_file_is_empty_not_an_error(tmp_path):
    assert NS.tips_for(T("2026-12-04T12:00:00"), "2026-12-04", "2026-12-06", path=tmp_path / "nope.json") == {}
    assert NS.coverage(tmp_path / "nope.json") == {"present": False}


def test_vendored_file_is_sound():
    d = NS.load()
    assert d["snapshot_utc"] and d["source"].startswith("https://github.com/sportsdataverse/") and "espn.com" not in d["source"]
    keys = set()
    for date_et, home, away, tip in d["games"]:
        k = NS.game_key(date_et, home, away)            # raises on an unmapped team
        assert k not in keys, f"duplicate game key {k}"
        keys.add(k)
        assert NS.et_date_of(NS._utc(tip)) == date_et    # the ET day is the one the Kalshi event ticker carries
    assert 1200 <= len(d["games"]) <= 1230
    cov = NS.coverage()
    assert cov["first"] <= "2026-10-31" and cov["last"] >= "2027-04-10"


@pytest.fixture(autouse=True)
def _offline_schedule_refresh(monkeypatch):
    """W140.2: refresh() also checks upstream for schedule changes; these tests are offline, so that check sees an error."""
    monkeypatch.setattr(NS, "fetch_upstream", lambda lm=None, timeout=0: (None, lm, "error: offline"))


def _no_sleep(monkeypatch):
    monkeypatch.setattr(RUN.time, "sleep", lambda *_: (_ for _ in ()).throw(AssertionError("slept on a block")))


def test_get_does_not_retry_a_403(monkeypatch):
    _no_sleep(monkeypatch)
    calls = []

    def boom(url, timeout=0):
        calls.append(url)
        raise urllib.error.HTTPError(url, 403, "Forbidden", {}, None)
    monkeypatch.setattr(RUN.urllib.request, "urlopen", boom)
    assert RUN._get("https://example.invalid/x") is None and len(calls) == 1


def test_refresh_blocked_stops_after_one_call_and_uses_static(monkeypatch, tmp_path):
    _no_sleep(monkeypatch)
    calls = []
    monkeypatch.setattr(RUN, "_get", lambda url: calls.append(url))     # returns None: ESPN says no
    monkeypatch.setattr(NS, "DEFAULT_PATH", tmp_path / "sched.json")
    (tmp_path / "sched.json").write_text(json.dumps(DOC))
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "box.json").write_text(json.dumps({"1": {"date": "2026-12-01"}}))
    RUN.refresh(raw / "box.json", raw / "tips.json", T("2026-12-04T12:00:00"))      # ET today = 2026-12-04
    assert len(calls) == 1                                                          # no 45-call rescan against a block
    assert json.loads((raw / "box.json").read_text()) == {"1": {"date": "2026-12-01"}}   # stored box scores kept, not wiped
    tips = RUN.load_tips(raw / "tips.json")
    k = ("2026-12-04", frozenset(("ATL", "PHI")))
    assert tips[k] == T("2026-12-05T00:00:00") and k in tips.static and len(tips) == 3
    fc = F.NBAEngineProps({}, {}, tips)
    t, src = fc.kickoff_for_event("KXNBAPTS-26DEC04PHIATL")
    assert t == T("2026-12-05T00:00:00") and src == "static_schedule_snapshot"


def test_refresh_espn_wins_and_static_only_fills_gaps(monkeypatch, tmp_path):
    monkeypatch.setattr(RUN.time, "sleep", lambda *_: None)
    ev = {"id": "9", "date": "2026-12-05T00:15Z", "status": {"type": {"completed": False}},
          "competitions": [{"competitors": [{"team": {"abbreviation": "ATL"}}, {"team": {"abbreviation": "PHI"}}]}]}
    monkeypatch.setattr(RUN, "SEASON_START", datetime(2026, 12, 4).date())

    def get(url):
        return {"events": [ev]} if url.endswith("20261204") else {"events": []}
    monkeypatch.setattr(RUN, "_get", get)
    monkeypatch.setattr(NS, "DEFAULT_PATH", tmp_path / "sched.json")
    (tmp_path / "sched.json").write_text(json.dumps(DOC))
    RUN.refresh(tmp_path / "box.json", tmp_path / "tips.json", T("2026-12-04T12:00:00"))
    tips = RUN.load_tips(tmp_path / "tips.json")
    assert tips[("2026-12-04", frozenset(("ATL", "PHI")))] == T("2026-12-05T00:15:00")          # ESPN's later value, not the static one
    assert ("2026-12-04", frozenset(("ATL", "PHI"))) not in tips.static
    assert ("2026-12-04", frozenset(("DAL", "SAS"))) in tips.static                              # the game ESPN did not list
    fc = F.NBAEngineProps({}, {}, tips)
    assert fc.kickoff_for_event("KXNBAPTS-26DEC04PHIATL")[1] == "espn_scoreboard_start_time"


def test_refresh_writes_are_atomic(monkeypatch, tmp_path):
    """GG-2035: box.json / tips.json are written tmp + replace, never truncated in place (three crons share them)."""
    wrote = []
    real = RUN.atomic_write_text
    monkeypatch.setattr(RUN, "atomic_write_text", lambda p, t: (wrote.append(Path(p).name), real(p, t)))
    monkeypatch.setattr(RUN, "_get", lambda url: None)
    monkeypatch.setattr(NS, "DEFAULT_PATH", tmp_path / "sched.json")
    (tmp_path / "sched.json").write_text(json.dumps(DOC))
    RUN.refresh(tmp_path / "box.json", tmp_path / "tips.json", T("2026-12-04T12:00:00"))
    assert sorted(wrote) == ["box.json", "tips.json", "tips_static.json"]
    assert not list(tmp_path.glob(".*.tmp"))


def test_one_failing_challenger_does_not_silence_the_rest(monkeypatch, tmp_path, capsys):
    """GG-2035: C2 raising used to end the run before S and PAM5; now each runs and the failure is loud (exit 1)."""
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "box.json").write_text("{}")
    (raw / "tips.json").write_text("{}")
    seen = []

    def fake_run_once(**kw):
        seen.append(kw["ledger_dir"].name)
        if kw["ledger_dir"].name == "PREGAME_SHADOW_EXP047_C2":
            raise RuntimeError("boom in C2")
        return {"written": {}, "skipped": {}}

    class Ad:
        list_series_markets_raw = staticmethod(lambda *a, **k: [])
    monkeypatch.setattr(RUN, "run_once", fake_run_once)
    monkeypatch.setattr(RUN, "make_adapter", lambda: Ad())
    monkeypatch.setattr(RUN, "_props_supply", lambda g, p: None)
    monkeypatch.setenv("PM_PROPS_C2", "on")
    monkeypatch.setenv("PM_PROPS_SHRUNK", "on")
    monkeypatch.setenv("PM_PROPS_PAM5", "on")
    rc = RUN.main(["--no-refresh", "--raw", str(raw), "--ledger-dir", str(tmp_path / "PREGAME_SHADOW_EXP047"),
                   "--now", "2026-12-04T12:00:00"])
    out = capsys.readouterr().out
    assert rc == 1 and "CHALLENGER_FAILED C2" in out and "boom in C2" in out
    assert "PREGAME_SHADOW_EXP047_S" in seen and "PREGAME_SHADOW_EXP047_PAM5" in seen and seen[0] == "PREGAME_SHADOW_EXP047"
