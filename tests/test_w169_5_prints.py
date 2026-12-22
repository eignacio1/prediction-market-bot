"""W169.5 -- the per-ticker prints pull, its coverage manifest, and the backfill reading it."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "scripts", ROOT / "12_EXPLORATORY" / "exec_backfill", ROOT / "src"):
    sys.path.insert(0, str(p))

import archive_dense_capture as adc   # noqa: E402
import data as dd                     # noqa: E402
import net_read as nr                 # noqa: E402

T0 = 1794330000                       # 2026-11-10
NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
CUT = 1793318400                      # 2026-10-30
TK = "KXNHLGAME-26NOV10AAABBB-AAA"    # not a PRINT_SERIES: only the manifest can cover it


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def trade(tk, ts, yes, n=50, tid=None):
    return {"ticker": tk, "trade_id": tid or "%s-%d" % (tk, ts), "created_time": iso(ts), "yes_price_dollars": "%.4f" % (yes / 100),
            "no_price_dollars": "%.4f" % ((100 - yes) / 100), "count_fp": str(n), "taker_side": "no", "extra": 1}


class Api:
    def __init__(self, trades, fail=()):
        self.trades, self.fail, self.calls = trades, set(fail), []

    def __call__(self, path, params):
        if path == "/historical/cutoff":
            return {"trades_created_ts": iso(CUT)}
        self.calls.append((path, params["ticker"]))
        if params["ticker"] in self.fail:
            raise OSError("boom")
        old = path.startswith("/historical")
        rows = [t for t in self.trades if t["ticker"] == params["ticker"] and (adc._epoch(t["created_time"]) < CUT) == old
                and params.get("min_ts", 0) <= adc._epoch(t["created_time"]) <= params["max_ts"]]
        i = int(params.get("cursor") or 0)
        return {"trades": rows[i:i + 1], "cursor": str(i + 1) if i + 1 < len(rows) else ""}


def test_want_from_reads_ledgers_and_orders_not_skips(tmp_path):
    led, st = tmp_path / "a.jsonl", tmp_path / "o.jsonl"
    led.write_text(json.dumps({"market_ticker": TK, "ts_utc": iso(T0 + 100)}) + "\n" + json.dumps({"market_ticker": TK, "ts_utc": iso(T0)}) + "\n")
    st.write_text(json.dumps({"event": "arm_skip", "ticker": "SKIP", "ts": iso(T0)}) + "\n" + json.dumps({"event": "arm_order", "ticker": "K2", "ts": iso(T0)}) + "\n")
    assert adc.want_from([led, tmp_path / "missing"], [st]) == {TK: [T0, T0 + 100], "K2": [T0, T0]}


def test_history_pull_pages_covers_resumes_and_leaves_failures_unknown(tmp_path):
    api = Api([trade(TK, T0 + 5, 39), trade(TK, T0 + 9, 38), trade(TK, T0 + 4000, 38)], fail={"BAD"})
    want = {TK: [T0, T0 + 60], "BAD": [T0, T0], "EMPTY": [T0, T0]}
    r = adc.run_history(api, NOW, tmp_path, want)
    assert (r["pulled"], r["failed"], r["prints"], r["left"]) == (2, 1, 2, 0)    # two pages, the print after the window left out
    cov = dd.load_coverage(tmp_path / "TRADE_PRINTS")
    assert set(cov) == {TK, "EMPTY"} and cov[TK] == [(T0 - 60.0, T0 + 420.0)]
    api.calls.clear()
    want[TK] = [T0 + 0.9, T0 + 60.9]                                             # fractional times still count as covered
    assert adc.run_history(api, NOW, tmp_path, want)["already"] == 2
    assert {t for _, t in api.calls} == {"BAD"}


def test_history_pull_uses_historical_before_the_cutoff(tmp_path):
    api = Api([trade("OLD", CUT - 950, 40)])
    assert adc.run_history(api, NOW, tmp_path, {"OLD": [CUT - 1000, CUT - 900]})["prints"] == 1
    assert [p for p, _ in api.calls] == ["/historical/trades"]


def test_time_budget_leaves_the_rest_uncovered(tmp_path):
    r = adc.run_history(Api([]), NOW, tmp_path, {TK: [T0, T0]}, max_seconds=-1)
    assert r["left"] == 1 and r["pulled"] == 0 and not (tmp_path / "TRADE_PRINTS" / "_covered.jsonl").exists()


def test_covered_history_decides_sure_maybe_no_and_never_marks_the_feed_alive(tmp_path):
    adc.run_history(Api([trade(TK, T0 + 5, 39)]), NOW, tmp_path, {TK: [T0, T0]})
    tape = tmp_path / "TRADE_PRINTS"
    prints, alive = dd.load_prints(tape, {TK}, [iso(T0)[:10]])
    cov = dd.load_coverage(tape)
    assert len(prints[TK]) == 1 and alive == set()
    assert dd.covered(TK, T0, 60, alive, adc.PRINT_SERIES, cov)
    assert not dd.covered(TK, T0 + 400, 60, alive, adc.PRINT_SERIES, cov)         # past the pulled span
    assert not dd.covered("OTHER", T0, 60, alive, adc.PRINT_SERIES, cov)
    row = {"market_ticker": TK, "ts_utc": iso(T0), "yes_bid": 0.40, "yes_ask": 0.43, "y": 1.0}
    cv = dd.covered(TK, T0, 60, alive, adc.PRINT_SERIES, cov)
    assert nr.backfill_row(row, "RIDE", "yes", prints[TK], cv)["rest_state"] == "sure"
    assert nr.backfill_row(row, "RIDE", "yes", [], cv)["rest_state"] == "no"
    assert nr.backfill_row(row, "RIDE", "yes")["rest_state"] == "unknown_tape"


def test_a_trade_in_both_tapes_counts_once(tmp_path):
    t = trade(TK, T0 + 5, 39, tid="x")
    (tmp_path / "history").mkdir()
    for p in (tmp_path / "2026-11-10.jsonl", tmp_path / "history" / "2026-11-10.jsonl"):
        p.write_text(json.dumps(t) + "\n")
    assert len(dd.load_prints(tmp_path, {TK}, ["2026-11-10"])[0][TK]) == 1


def test_net_per_placement_pairs_resting_with_taking():
    def rec(g, state, take, rest, touch):
        return ("RIDE", "NHL ML", "l", g, "PRE", None, {"taker_net": take, "taker_state": "yes", "rest_net": rest, "rest_state": state, "touch_net": touch})
    recs = [rec("g1", "sure", 0.10, 0.20, 0.20), rec("g2", "maybe", 0.10, None, 0.20), rec("g3", "no", -0.10, None, None),
            rec("g4", "unknown_tape", 0.10, None, None)]
    p = nr._placement(recs)
    assert (p["decided"], p["unknown"], p["games"]) == (3, 1, 3)
    assert p["taker"][0] == round(0.10 / 3, 4) and p["rest_sure"][0] == round(0.20 / 3, 4) and p["rest_maybe"][0] == round(0.40 / 3, 4)
    assert p["diff_sure"][1] is None                                              # under 15 games: no interval
