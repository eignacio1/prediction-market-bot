"""W140.2 / GG-2040: refresh of the vendored NBA schedule from the GitHub release file. Offline: the download is a fake."""
import importlib
import io
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as NS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
RUN = importlib.import_module("run_nba_engine_props_shadow")

T = lambda s: datetime.fromisoformat(s).replace(tzinfo=timezone.utc)   # noqa: E731
BASE = {"snapshot_utc": "2026-12-04T00:49:00Z", "amendments": [],
        "games": [["2026-12-05", "ATL", "PHI", "2026-12-06T00:00Z"], ["2026-12-05", "DAL", "SA", "2026-12-06T02:30Z"],
                  ["2026-12-06", "GS", "NY", "2026-12-07T00:30Z"], ["2026-12-03", "BOS", "MIA", "2026-12-04T00:00Z"]]}


def parquet(rows) -> bytes:
    b = io.BytesIO()
    pd.DataFrame(rows).to_parquet(b)
    return b.getvalue()


def row(date, home, away, st=2, status="STATUS_SCHEDULED"):
    return {"date": date, "home_abbreviation": home, "away_abbreviation": away, "season_type": st, "status_type_name": status}


SAME = [row("2026-12-06T00:00Z", "ATL", "PHI"), row("2026-12-06T02:30Z", "DAL", "SA"), row("2026-12-07T00:30Z", "GS", "NY"),
        row("2026-12-04T00:00Z", "BOS", "MIA")]


def fake(rows, lm="Fri, 04 Dec 2026 13:00:00 GMT"):
    calls = []

    def f(last_modified=None, timeout=0):
        calls.append(last_modified)
        return parquet(rows), lm, "ok"
    f.calls = calls
    return f


def test_retimed_added_removed_are_recorded_with_known_at(tmp_path):
    rows = [row("2026-12-06T01:00Z", "ATL", "PHI"),                      # tip moved +1 h
            row("2026-12-06T02:30Z", "DAL", "SA"),                       # unchanged
            row("2026-12-08T00:00Z", "LAL", "DEN"),                      # a game the file never had (Cup knockout slot filled in)
            row("2026-12-04T00:00Z", "BOS", "MIA")]                      # GS-NY missing: removed
    p = tmp_path / "am.json"
    r = NS.refresh_amendments(T("2026-12-05T10:00:00"), path=p, fetch=fake(rows), data=BASE)
    assert r["new"] == 3 and r["kinds"] == ["added", "removed", "retimed"]
    am = {a["kind"]: a for a in json.loads(p.read_text())["amendments"]}
    assert all(a["known_at"] == "2026-12-05T10:00:00Z" for a in am.values())
    assert am["retimed"]["old_tip_utc"] == "2026-12-06T00:00Z" and am["retimed"]["tip_utc"] == "2026-12-06T01:00Z"
    ex = NS.load_runtime_amendments(p)
    before, after = T("2026-12-05T09:59:59"), T("2026-12-05T10:00:00")
    b = NS.tips_for(before, "2026-12-05", "2026-12-09", data=BASE, extra=ex)
    a = NS.tips_for(after, "2026-12-05", "2026-12-09", data=BASE, extra=ex)
    assert b["2026-12-05|ATL|PHI"] == "2026-12-06T00:00Z" and "2026-12-06|GSW|NYK" in b and "2026-12-07|DEN|LAL" not in b   # nothing known early
    assert a["2026-12-05|ATL|PHI"] == "2026-12-06T01:00Z" and "2026-12-06|GSW|NYK" not in a and a["2026-12-07|DEN|LAL"] == "2026-12-08T00:00Z"      # 7 pm ET on the 7th


def test_games_before_today_are_never_amended(tmp_path):
    rows = SAME[:3] + [row("2026-12-04T01:30Z", "BOS", "MIA")]            # a past game's tip differs: history is not rewritten
    r = NS.refresh_amendments(T("2026-12-05T10:00:00"), path=tmp_path / "am.json", fetch=fake(rows), data=BASE)
    assert r["new"] == 0


def test_truncated_upstream_records_no_removals(tmp_path):
    big = {**BASE, "games": [["2026-12-%02d" % (6 + i % 20), "ATL", "PHI", "2026-12-07T00:00Z"] for i in range(1)] + BASE["games"]}
    big["games"] += [["2027-01-%02d" % (1 + i % 28), "LAL", "DEN", "2027-01-02T00:00Z"] for i in range(40)]
    r = NS.refresh_amendments(T("2026-12-05T10:00:00"), path=tmp_path / "am.json", fetch=fake(SAME[:1]), data=big)
    assert "removed" not in r.get("kinds", [])


def test_postponed_and_preseason_rows_are_not_games(tmp_path, monkeypatch):
    monkeypatch.setattr(NS, "HEALTHY_SHARE", 0.5)           # a 4-game fixture: one removal is 25 % of it; the real file has 1,226
    rows = SAME[:3] + [row("2026-12-04T00:00Z", "BOS", "MIA"), row("2026-12-09T00:00Z", "CHI", "ORL", status="STATUS_POSTPONED"),
                       row("2026-12-10T00:00Z", "CHI", "ORL", st=1)]
    r = NS.refresh_amendments(T("2026-12-05T10:00:00"), path=tmp_path / "am.json", fetch=fake(rows), data=BASE)
    assert r["new"] == 0
    rows[0] = row("2026-12-06T00:00Z", "ATL", "PHI", status="STATUS_POSTPONED")      # a known game that gets postponed
    r = NS.refresh_amendments(T("2026-12-05T20:00:00"), path=tmp_path / "am2.json", fetch=fake(rows), data=BASE)
    assert r["kinds"] == ["removed"]


def test_checked_at_most_every_six_hours_and_unchanged_file_adds_nothing(tmp_path):
    p, f = tmp_path / "am.json", fake(SAME)
    assert NS.refresh_amendments(T("2026-12-05T10:00:00"), path=p, fetch=f, data=BASE)["new"] == 0
    assert NS.refresh_amendments(T("2026-12-05T15:59:00"), path=p, fetch=f, data=BASE)["reason"] == "interval"
    assert len(f.calls) == 1
    r = NS.refresh_amendments(T("2026-12-05T16:00:00"), path=p, fetch=f, data=BASE)
    assert len(f.calls) == 2 and r["status"] == "unchanged" and f.calls[1] == "Fri, 04 Dec 2026 13:00:00 GMT"   # conditional GET


def test_repeat_change_is_not_recorded_twice(tmp_path):
    rows = [row("2026-12-06T01:00Z", "ATL", "PHI")] + SAME[1:]
    p = tmp_path / "am.json"
    NS.refresh_amendments(T("2026-12-05T10:00:00"), path=p, fetch=fake(rows), data=BASE)
    rows2 = rows + [row("2026-12-09T00:00Z", "CHI", "ORL")]               # different file, same ATL change already known
    r = NS.refresh_amendments(T("2026-12-05T17:00:00"), path=p, fetch=fake(rows2), data=BASE)
    assert r["new"] == 1 and len(NS.load_runtime_amendments(p)) == 2


def test_errors_never_raise_and_are_retried_next_run(tmp_path):
    p = tmp_path / "am.json"
    err = lambda lm=None, timeout=0: (None, lm, "error: HTTP 404")        # noqa: E731
    r = NS.refresh_amendments(T("2026-12-05T10:00:00"), path=p, fetch=err, data=BASE)
    assert r["status"] == "error: HTTP 404" and "checked_at" not in json.loads(p.read_text())
    boom = lambda lm=None, timeout=0: (b"not a parquet file", lm, "ok")   # noqa: E731
    assert NS.refresh_amendments(T("2026-12-05T11:00:00"), path=p, fetch=boom, data=BASE)["reason"].startswith("error")
    assert NS.refresh_amendments(T("2026-12-05T12:00:00"), path=p, fetch=fake(SAME), data=BASE)["checked"] is True


def test_repo_file_is_never_rewritten(tmp_path, monkeypatch):
    vend = tmp_path / "sched.json"
    vend.write_text(json.dumps(BASE))
    monkeypatch.setattr(NS, "DEFAULT_PATH", vend)
    before = vend.read_bytes()
    NS.refresh_amendments(T("2026-12-05T10:00:00"), path=tmp_path / "am.json", fetch=fake([row("2026-12-06T01:00Z", "ATL", "PHI")] + SAME[1:]))
    assert vend.read_bytes() == before


def test_refresh_uses_runtime_amendment_from_its_known_at(monkeypatch, tmp_path):
    monkeypatch.setattr(RUN.time, "sleep", lambda *_: None)
    monkeypatch.setattr(RUN, "_get", lambda url: None)                       # ESPN blocked
    monkeypatch.setattr(NS, "DEFAULT_PATH", tmp_path / "sched.json")
    (tmp_path / "sched.json").write_text(json.dumps(BASE))
    monkeypatch.setattr(NS, "fetch_upstream", fake([row("2026-12-06T01:00Z", "ATL", "PHI")] + SAME[1:]))
    RUN.refresh(tmp_path / "box.json", tmp_path / "tips.json", T("2026-12-05T10:00:00"))
    tips = RUN.load_tips(tmp_path / "tips.json")
    assert tips[("2026-12-05", frozenset(("ATL", "PHI")))] == T("2026-12-06T01:00:00")
    assert (tmp_path / "schedule_amendments.json").exists()
