"""W147.3 (GG-2058): the archive closing line for the earned leaf. Spec: quant/closing_line.py docstring."""
import gzip
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

import pytest

from prediction_market_bot.quant import closing_line as cl
from prediction_market_bot.quant import earned_leaf as el
from prediction_market_bot.quant import leaf_map_forward as lmf
from prediction_market_bot.quant import retro_route as rr

FMT = "%Y-%m-%dT%H:%M:%SZ"
START = datetime(2026, 12, 6, 18, 0, tzinfo=timezone.utc)


def _pair(g, k, start, y, mids=(0.14, 0.12)):
    """Two shadow rows of one ticker; the second (ts = start - 30 min, YES mid 0.12, ask 0.13, bid 0.11) is the leaf row: favoured NO."""
    ev = "KXNFLSPREAD-%s" % g
    tk = "%s-T%d" % (ev, k)
    return [{"sport": "NFL", "market_type": "NFL_SPREAD", "band": "T3", "market_ticker": tk, "run_id": "r%d" % j, "event_ticker": ev,
             "mid": m, "yes_bid": round(m - 0.01, 4), "yes_ask": round(m + 0.01, 4), "y": float(y),
             "ts_utc": (start - timedelta(minutes=50 - 20 * j)).strftime(FMT), "start_time_utc": start.strftime(FMT),
             "horizon_hours_to_start": (50 - 20 * j) / 60.0, "book_yes_bid_size": 100.0, "book_yes_ask_size": 50.0}
            for j, m in enumerate(mids)]


def _leaf(rows):
    out = rr.dedupe([r for r in rows if lmf.is_forward(r)])
    rr.add_moves(out)
    return el.leaf_rows(out)


def _q(tk, ts, bid, ask, series="KXNFLSPREAD"):
    return {"run_ts": ts, "series_ticker": series, "ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "status": "active",
            "yes_bid": "%.4f" % bid, "yes_ask": "%.4f" % ask, "close_time": "2026-12-09T01:15:00Z"}


def _ts(start, minutes_before):
    return (start - timedelta(minutes=minutes_before)).strftime(FMT)


# ------------------------------------------------------------------ the line and the quote
def test_ticker_of_reads_the_ticker_key_only():
    line = json.dumps(_q("KXNFLSPREAD-X-T0", "2026-12-06T17:00:00Z", .1, .2))
    assert cl.ticker_of(line) == "KXNFLSPREAD-X-T0"
    assert cl.ticker_of('{"series_ticker":"A","event_ticker":"B"}') is None


def test_quote_mid_needs_an_uncrossed_two_sided_quote():
    assert cl.quote_mid({"yes_bid": "0.0900", "yes_ask": "0.1300"}) == pytest.approx(0.11)
    for bad in ({"yes_bid": "0.0000", "yes_ask": "0.0500"}, {"yes_bid": "0.3", "yes_ask": "0.2"}, {"yes_bid": "0.5", "yes_ask": "1.0"},
                {"yes_bid": None, "yes_ask": "0.5"}, {"yes_ask": "0.5"}, {"yes_bid": "x", "yes_ask": "0.5"}):
        assert cl.quote_mid(bad) is None


# ------------------------------------------------------------------ the stream
def _archive(tmp_path, lines_by_day, gz_days=()):
    d = tmp_path / "archive"
    d.mkdir(exist_ok=True)
    for day, recs in lines_by_day.items():
        body = "".join(json.dumps(r) + "\n" for r in recs)
        if day in gz_days:
            with gzip.open(str(d / ("prices_%s.jsonl.gz" % day)), "wt") as fh:
                fh.write(body)
        else:
            (d / ("prices_%s.jsonl" % day)).write_text(body)
    return d


def test_scan_keeps_the_last_pre_kickoff_mid_of_only_the_leaf_tickers_across_plain_and_gz_days(tmp_path):
    tk, other = "KXNFLSPREAD-A-T0", "KXNFLSPREAD-B-T0"
    s = START.strftime(FMT)
    d = _archive(tmp_path, {"2026-12-05": [_q(tk, "2026-12-05T20:00:00Z", .20, .22), _q(other, "2026-12-05T20:00:00Z", .5, .6)]},
                 gz_days=("2026-12-05",))
    (d / "prices_2026-12-06.jsonl").write_text("".join(json.dumps(r) + "\n" for r in [
        _q(tk, _ts(START, 60), .10, .12),
        _q(tk, _ts(START, 20), .08, .10),            # the close: 20 min out, mid 0.09
        _q(tk, s, .50, .60),                         # at kickoff: not pre-game
        _q(tk, _ts(START, -10), .70, .80),           # after kickoff (a live market)
        _q(tk, _ts(START, 10), .40, .30),            # crossed: unusable
        _q(tk, _ts(START, 8), 0.0, .30),             # one-sided: unusable
        _q(other, _ts(START, 3), .9, .95)]) + "not json\n")          # another game's ticker and a junk line: prefiltered away
    stats = {}
    got = cl.scan_closes(sorted(str(p) for p in d.iterdir()), {tk: s}, stats)
    assert got == {tk: (_ts(START, 20), pytest.approx(0.09))}
    assert stats["unusable_quote"] == 2 and "bad_json" not in stats
    assert {f["day"]: f["leaf_ticker_lines"] for f in stats["files"]} == {"2026-12-05": 1, "2026-12-06": 6}


def test_scan_reads_a_gz_day_as_a_stream_and_leaves_no_decompressed_file(tmp_path):
    tk = "KXNFLSPREAD-A-T0"
    d = _archive(tmp_path, {"2026-12-06": [_q(tk, _ts(START, 20), .08, .10)]}, gz_days=("2026-12-06",))
    before = sorted(os.listdir(d))
    got = cl.scan_closes([str(d / "prices_2026-12-06.jsonl")], {tk: START.strftime(FMT)})
    assert got[tk][0] == _ts(START, 20) and sorted(os.listdir(d)) == before == ["prices_2026-12-06.jsonl.gz"]


def test_archive_days_lists_plain_and_gz_in_range_and_names_the_missing(tmp_path):
    d = _archive(tmp_path, {"2026-12-04": [], "2026-12-05": [], "2026-12-07": [], "2026-12-20": []}, gz_days=("2026-12-05",))
    paths, missing = cl.archive_days(d, "2026-12-04", "2026-12-07")
    assert [os.path.basename(p) for p in paths] == ["prices_2026-12-04.jsonl", "prices_2026-12-05.jsonl", "prices_2026-12-07.jsonl"]
    assert missing == ["2026-12-06"]


# ------------------------------------------------------------------ the measure
def _games(n, wins=lambda i: True):
    rows = []
    for i in range(n):
        rows += _pair("G%03d" % i, 0, START + timedelta(hours=20 * i), 0 if wins(i) else 1)
    return rows


def test_clv_for_a_favoured_no_uses_the_no_side_of_the_close_and_the_taker_price():
    leaf = _leaf(_games(1))
    r = leaf[0]
    assert el.ride_side(r) == "NO" and el.entry_price(r) == pytest.approx(0.89)             # NO bought at 1 - yes_bid(0.11)
    tk, st = r["market_ticker"], r["start_time_utc"]
    closes = {tk: (_ts(START, 15), 0.08)}                                                  # YES mid fell to 8c: NO side mid 92c
    items, cov = cl.clv_archive_rows(leaf, closes)
    assert len(items) == 1 and cov["share"] == 1.0
    assert items[0]["clv_ask"] == pytest.approx(0.92 - 0.89) and items[0]["clv_mid"] == pytest.approx(0.92 - 0.88)
    assert items[0]["min_before_kickoff"] == pytest.approx(15.0) and items[0]["min_after_row"] == pytest.approx(15.0)
    assert st == START.strftime(FMT)


def test_a_close_not_after_the_row_or_a_ticker_with_none_scores_nothing_and_is_counted():
    leaf = _leaf(_games(3))
    row_ts = leaf[0]["ts_utc"]
    closes = {leaf[0]["market_ticker"]: (row_ts, 0.08),                                    # same instant: not strictly after
              leaf[1]["market_ticker"]: (_ts(START + timedelta(hours=20), 10), 0.08)}      # a real later mid
    items, cov = cl.clv_archive_rows(leaf, closes)
    assert len(items) == 1 and cov["rows"] == 3
    assert cov["rows_no_archive_mid_after_row"] == 1 and cov["rows_ticker_not_in_archive_window"] == 1


def test_low_coverage_reports_no_clv_and_names_the_threshold():
    leaf = _leaf(_games(10))
    closes = {leaf[0]["market_ticker"]: (_ts(START, 10), 0.08)}                             # 1 of 10 rows
    out = cl.measure(leaf, closes)
    assert out["status"].startswith("LOW COVERAGE") and "all" not in out and out["coverage"]["share"] == 0.1
    assert out["low_coverage_threshold"] == 0.5 and cl.is_low(out["coverage"])
    assert cl.is_low({"share": None})


def test_adequate_coverage_reports_all_baseline_and_post_and_the_freshness_cuts(monkeypatch):
    monkeypatch.setattr(cl, "FRESH_MINUTES", (15, 30))      # the leaf row is 30 min before kickoff, so a close can be at most 30 min out
    first = el.LOOK_CUT - timedelta(days=3)
    rows = []
    for i in range(6):
        rows += _pair("B%03d" % i, 0, first + timedelta(hours=10 * i), 0)                    # baseline games (before the look's read time)
    for i in range(6):
        rows += _pair("P%03d" % i, 0, el.LOOK_CUT + timedelta(days=2, hours=20 * i), 0)      # post-look games
    leaf = _leaf(rows)
    closes = {r["market_ticker"]: (_ts(parse(r["start_time_utc"]), 5 if i % 2 else 25), 0.08) for i, r in enumerate(leaf)}
    out = cl.measure(leaf, closes)
    assert out["status"] == "reported" and out["all"]["ask"]["games"] == 12
    assert out["baseline_games"]["ask"]["games"] == 6 and out["post_look_games"]["ask"]["games"] == 6
    assert out["sensitivity_close_within_minutes_of_kickoff"]["15"]["ask"]["games"] == 6
    assert out["sensitivity_close_within_minutes_of_kickoff"]["30"]["ask"]["games"] == 12
    assert out["all"]["ask"]["mean"] == pytest.approx(0.92 - 0.89, abs=1e-3)


def parse(s):
    return datetime.strptime(s, FMT).replace(tzinfo=timezone.utc)


def test_the_frozen_measure_is_recomputed_beside_and_still_reads_not_measurable():
    leaf = _leaf(_games(4))
    shadow_closing = {r["market_ticker"]: (r["ts_utc"], r["mid"]) for r in leaf}           # every leaf row is its ticker's last row
    b = cl.preregistered_beside(leaf, shadow_closing)
    assert b["rows_scored"] == 0 and b["leaf_rows_without_later_row"] == 4 and b["reading"] == "not measurable (GG-2058)"


def test_kickoff_cross_check_is_in_minutes_and_none_without_a_horizon():
    r = _leaf(_games(1))[0]
    assert cl.kickoff_agreement(r) == pytest.approx(0.0, abs=1e-6)
    assert cl.kickoff_agreement({**r, "horizon_hours_to_start": 1.0}) == pytest.approx(-30.0)   # 30 min of row-to-kickoff vs 60 claimed
    assert cl.kickoff_agreement({**r, "horizon_hours_to_start": None}) is None


# ------------------------------------------------------------------ the script and its allowlist
def _run(tmp_path, rows, archive):
    d = tmp_path / "shadow" / "settled"
    d.mkdir(parents=True)
    (d / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return subprocess.run([sys.executable, "scripts/closing_line_read.py", "--shadow", str(tmp_path / "shadow"), "--archive", str(archive)],
                          capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "src"})


def test_read_script_end_to_end_reports_coverage_first_and_writes_nothing(tmp_path):
    first = lmf.FREEZE + timedelta(days=3)
    rows = []
    for i in range(8):
        rows += _pair("E%03d" % i, 0, first + timedelta(hours=26 * i), 0)
    leaf = _leaf(rows)
    by_day = {}
    for i, r in enumerate(leaf):
        st = parse(r["start_time_utc"])
        by_day.setdefault(st.strftime("%Y-%m-%d"), []).append(_q(r["market_ticker"], _ts(st, 12), .07, .09))
    archive = _archive(tmp_path, by_day, gz_days=tuple(sorted(by_day))[:2])
    before = (sorted(os.listdir(archive)), sorted(os.listdir(tmp_path / "shadow" if (tmp_path / "shadow").exists() else tmp_path)))
    r = _run(tmp_path, rows, archive)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert len(r.stdout) < 30000 and out["leaf"] == el.TEST_ID
    assert out["clv_archive"]["status"] == "reported" and out["clv_archive"]["coverage"]["share"] == 1.0
    assert out["clv_archive"]["all"]["ask"]["mean"] == pytest.approx(0.92 - 0.89, abs=1e-3)
    assert out["clv_preregistered_beside"]["reading"] == "not measurable (GG-2058)"
    assert out["archive"]["days_read"] >= 1 and out["kickoff"]["rows_differ_over_10min"] == 0
    assert out["peak_rss_mb"] > 0 and out["peak_rss_within_bound"] is True
    assert sorted(os.listdir(archive)) == before[0]


def test_read_script_with_an_empty_archive_says_low_coverage_not_a_number(tmp_path):
    rows = _games(5)
    rows = [dict(r, start_time_utc=(lmf.FREEZE + timedelta(days=4)).strftime(FMT), ts_utc=(lmf.FREEZE + timedelta(days=4, minutes=-30 + 20 * (int(r["run_id"][1:]) - 1))).strftime(FMT)) for r in rows]
    archive = tmp_path / "archive"
    archive.mkdir()
    r = _run(tmp_path, rows, archive)
    assert r.returncode == 0, r.stderr
    out = json.loads(r.stdout)
    assert out["clv_archive"]["status"].startswith("LOW COVERAGE") and out["archive"]["days_read"] == 0 and out["archive"]["days_missing"]


def test_box_task_is_allowlisted_and_the_script_only_reads():
    sys.path.insert(0, "scripts")
    import box_tasks
    assert box_tasks.TASKS["closing_line_read"].endswith("scripts/closing_line_read.py")
    src = open("scripts/closing_line_read.py").read() + open("src/prediction_market_bot/quant/closing_line.py").read()
    for banned in ("open(", "write_text", ".write(", "os.remove", "unlink", "gzip.open", "subprocess"):
        assert banned not in src, banned


# ------------------------------------------------------------------ the throughput row (distance table)
CAL = """# PROOF CALENDAR

*Generated by `scripts/proof_calendar.py` from the box read of 2026-12-01T00:00:00Z. Never edited by hand.*

| Hypothesis | What it tests | Rows to date | 14-day accrual | Judged n | Second look (n, left, date) | Projected look (80% interval) | Pre-registered modal outcome | Note |
|---|---|---|---|---|---|---|---|---|
| NFL_A | NFL SPREAD T1 vs market | 1 rows / 1 judged | 28 in 14 active days | 60 | n=150 (78 left): 2026-12-14 [2026-12-06, 2026-12-25] | 2026-12-01 [2026-12-01, > 2029-01-01] | KEEP | x |
| NFL_B | NFL SPREAD T2 vs market | 1 rows / 1 judged | 28 in 14 active days | 60 | n=150 (87 left): 2027-03-09 [2026-12-23, 2027-09-29] | 2026-12-20 [2026-12-19, 2026-12-21] | KEEP | x |
| NFL_C | NFL TOTAL T1 vs market | 1 rows / 1 judged | closed | closed | closed | CLOSED (RULED_OUT) | verdict | x |
| NBA_A | NBA SPREAD T1 vs market | 1 rows / 1 judged | 9 in 14 active days | 150 | none pre-registered | no accrual in the trailing 14d (0 units) | SHADOW | x |
| NHL_A | NHL SPREAD T1 vs market | 1 rows / 1 judged | 9 in 14 active days | 2500 | none pre-registered | 2028-04-04 [2028-02-21, > 2029-01-01] | n/a | x |
| EXP-041 | NFL pooled, 12 cells | 347 game-days | 347 in 14 active days | 500 games | none pre-registered | 2027-01-12 (dated, pre-registered) | n/a | x |
"""


def test_parse_calendar_dates_the_next_look_strictly_after_the_read_day_and_drops_closed_tests():
    sys.path.insert(0, "scripts")
    import distance_to_optimum as d
    cal = d.parse_calendar(CAL)
    assert cal["read"] == "2026-12-01T00:00:00Z"
    t = {x["id"]: x for x in cal["tests"]}
    assert t["NFL_A"]["next_look"] == "2026-12-14" and t["NFL_B"]["next_look"] == "2026-12-20"   # 12-01 is the read day: that look was reached
    assert t["NFL_C"]["open"] is False and t["NFL_C"]["next_look"] is None
    assert t["NBA_A"]["next_look"] is None and t["NHL_A"]["next_look"] == "2028-04-04" and t["EXP-041"]["sport"] == "FROZEN_EXP"
    assert d.parse_calendar("no header here") is None


def test_throughput_counts_looks_per_week_inside_the_window_per_sport():
    sys.path.insert(0, "scripts")
    import distance_to_optimum as d
    by = d.throughput_by_sport(d.parse_calendar(CAL))
    assert by["NFL"] == {"open_tests": 2, "dated_next_look": 2, "looks_in_window": 2, "next_look": "2026-12-14", "undated": 0, "looks_per_week": 0.25}
    assert by["NHL"]["looks_in_window"] == 0 and by["NHL"]["next_look"] == "2028-04-04" and by["NBA"]["undated"] == 1
    assert by["FROZEN_EXP"]["looks_in_window"] == 1


def test_throughput_row_is_stale_flagged_names_each_test_and_is_na_without_the_calendar(tmp_path):
    sys.path.insert(0, "scripts")
    import distance_to_optimum as d
    now = datetime(2026, 12, 5, 6, 0, tzinfo=timezone.utc)
    assert d.throughput(tmp_path, now)[0]["status"] != "OK"
    (tmp_path / "04_EXECUTION").mkdir()
    (tmp_path / "04_EXECUTION" / "PROOF_CALENDAR.md").write_text(CAL)
    m = d.throughput(tmp_path, now)[0]
    assert m["id"] == "THRU" and m["status"] == "OK" and not m["value"].startswith("STALE")        # read 12-01, now 12-05: 4 days
    assert "NFL 0.25/wk (2 of 2 open tests look within 8 wk; next 2026-12-14" in m["value"]
    assert {x["id"] for x in m["detail"]["tests"]} >= {"NFL_A", "NFL_B", "NHL_A"} if "detail" in m else True
    late = d.throughput(tmp_path, datetime(2026, 12, 20, tzinfo=timezone.utc))[0]
    assert late["value"].startswith("STALE (source ran 2026-12-01T00:00:00Z")
    assert "(before today: re-read)" in late["value"]
