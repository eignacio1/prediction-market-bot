"""W185.4 (GG-2208): a Kalshi 429 loses no series, an outage is counted and alarmed. Fake http; no network."""
import json
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "scripts"), str(ROOT / "src")]

import run_board_challenger as B  # noqa: E402
import run_board_engines as R  # noqa: E402


def _series(url):
    return urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["series_ticker"][0]


def _err(code, after=None):
    return urllib.error.HTTPError("u", code, "x", {"Retry-After": after} if after else {}, None)


@pytest.mark.parametrize("sport", ["nba", "nfl", "nhl"])
def test_a_429_loses_no_series(sport):
    calls, slept, stats = {}, [], {}

    def http(url):
        s = _series(url)
        calls[s] = calls.get(s, 0) + 1
        if calls[s] == 1:
            raise _err(429, "3")
        if calls[s] == 2:
            raise _err(503)
        return {"markets": [], "cursor": ""}

    assert B.fetch_board_markets(sport, set(), http, stats, slept.append) == []
    n = len(B.board_series(sport))
    assert stats == {"asked": n, "got": n, "lost": {}}
    assert slept[:2] == [3.0, 2.0]                                       # Retry-After honoured, then the schedule


def test_an_outage_is_counted_and_the_waiting_is_bounded():
    calls, slept, stats = [], [], {}

    def http(url):
        calls.append(url)
        raise TimeoutError()

    B.fetch_board_markets("nba", set(), http, stats, slept.append)
    n = len(B.board_series("nba"))
    assert stats["asked"] == n and stats["got"] == 0 and len(stats["lost"]) == n
    assert sum(slept) <= B.RETRY_BUDGET_S + B.RETRY_WAITS_S[-1] and len(calls) <= n + len(B.RETRY_WAITS_S) * (1 + B.RETRY_BUDGET_S / sum(B.RETRY_WAITS_S))


def test_a_404_is_not_asked_again():
    calls, stats = [], {}

    def http(url):
        calls.append(url)
        raise _err(404)

    B.fetch_board_markets("nhl", set(), http, stats, lambda s: pytest.fail("waited on a 404"))
    assert len(calls) == len(B.board_series("nhl")) == stats["asked"] and set(stats["lost"].values()) == {"404"}


def test_the_runner_alarms_on_a_lost_series(tmp_path, capsys):
    from test_w168_1_board_engines import FakeRunner

    made = {"event": "BOARD_DRAWS_PRODUCE", "written": 2, "games": 2, "slate_dates": ["26DEC29"], "skipped": {}}
    priced = {"event": "BOARD_CHALLENGER_RUN", "rows": 40, "series": {"asked": 9, "got": 8, "lost": {"KXNBAPTS": "429"}}}
    fake = FakeRunner({("nba", "quotes"): (0, None), ("nba", "produce"): (0, made), ("nba", "challenge"): (0, priced)})
    log = tmp_path / "RUNS.jsonl"
    R.main(["--sports", "nba", "--log", str(log), "--draws-root", str(tmp_path / "d"), "--ledger", str(tmp_path / "l.jsonl")], runner=fake)
    assert "ALARM BOARD_SERIES_LOST sport=nba got 8 of 9" in capsys.readouterr().out
    rec = [json.loads(x) for x in log.read_text().splitlines() if '"challenge"' in x][0]
    assert (rec["series_asked"], rec["series_got"], rec["series_lost"]) == (9, 8, {"KXNBAPTS": "429"})


def test_a_pass_whose_rows_are_all_errors_is_failed(tmp_path):
    from test_w168_1_board_engines import FakeRunner

    made = {"event": "BOARD_DRAWS_PRODUCE", "written": 2, "games": 2, "slate_dates": ["26DEC29"], "skipped": {}}
    for errors, want in ((40, "failed:all_rows_errored"), (39, "ok")):
        priced = {"event": "BOARD_CHALLENGER_RUN", "rows": 40, "errors": errors}
        fake = FakeRunner({("nba", "quotes"): (0, None), ("nba", "produce"): (0, made), ("nba", "challenge"): (0, priced)})
        log = tmp_path / f"RUNS{errors}.jsonl"
        R.main(["--sports", "nba", "--log", str(log), "--draws-root", str(tmp_path / "d"), "--ledger", str(tmp_path / "l.jsonl")], runner=fake)
        assert [json.loads(x) for x in log.read_text().splitlines() if '"challenge"' in x][0]["status"] == want
