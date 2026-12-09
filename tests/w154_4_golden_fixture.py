"""W154.4: a deterministic fixture for scripts/closing_line_read.py, shared by the golden generator and the byte-identical test.
build(tmp_path) writes shadow/settled + archive under tmp_path and returns (shadow_dir, archive_dir). No clock, no randomness."""
import gzip
import json
from datetime import datetime, timedelta, timezone

FMT = "%Y-%m-%dT%H:%M:%SZ"
FREEZE = datetime(2026, 11, 12, 0, 25, 0, tzinfo=timezone.utc)


def _pair(g, start, y):
    ev = "KXNFLSPREAD-%s" % g
    tk = ev + "-T0"
    return [{"sport": "NFL", "market_type": "NFL_SPREAD", "band": "T3", "market_ticker": tk, "run_id": "r%d" % j, "event_ticker": ev,
             "mid": m, "yes_bid": round(m - 0.01, 4), "yes_ask": round(m + 0.01, 4), "y": float(y),
             "ts_utc": (start - timedelta(minutes=50 - 20 * j)).strftime(FMT), "start_time_utc": start.strftime(FMT),
             "horizon_hours_to_start": (50 - 20 * j) / 60.0, "book_yes_bid_size": 100.0, "book_yes_ask_size": 50.0}
            for j, m in enumerate((0.14, 0.12))]


def build(tmp_path):
    first = FREEZE + timedelta(days=3)
    rows = []
    for i in range(8):
        rows += _pair("E%03d" % i, first + timedelta(hours=26 * i), 0)
    by_day = {}
    for r in rows:
        if r["run_id"] != "r1":
            continue
        st = datetime.strptime(r["start_time_utc"], FMT).replace(tzinfo=timezone.utc)
        q = {"run_ts": (st - timedelta(minutes=12)).strftime(FMT), "series_ticker": "KXNFLSPREAD", "ticker": r["market_ticker"],
             "event_ticker": r["event_ticker"], "status": "active", "yes_bid": "0.0700", "yes_ask": "0.0900", "close_time": "2026-12-09T01:15:00Z"}
        by_day.setdefault(st.strftime("%Y-%m-%d"), []).append(q)
    shadow = tmp_path / "shadow"
    (shadow / "settled").mkdir(parents=True)
    (shadow / "settled" / "NFL_NFL_SPREAD_T3.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    arch = tmp_path / "archive"
    arch.mkdir()
    for k, (day, recs) in enumerate(sorted(by_day.items())):
        body = "".join(json.dumps(r) + "\n" for r in recs)
        if k < 2:
            with gzip.open(str(arch / ("prices_%s.jsonl.gz" % day)), "wt") as fh:
                fh.write(body)
        else:
            (arch / ("prices_%s.jsonl" % day)).write_text(body)
    return shadow, arch
