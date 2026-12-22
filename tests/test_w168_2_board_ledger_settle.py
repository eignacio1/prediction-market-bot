"""W168.2: settlement copies of the board challenger ledger, the H-POOLED-1 seal, and the forward score's population."""
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


S = _load("board_ledger_settle", "scripts/board_ledger_settle.py")
F = _load("board_forward_score", "12_EXPLORATORY/board_forward/forward_score.py")
NOW = datetime(2026, 12, 22, tzinfo=timezone.utc)


def _row(ticker, *, tip, ts, sport="nba", kind="total", bid=0.48, ask=0.52, p=0.55):
    series, event = ticker.split("-")[:2]
    return {"schema": "board_challenger.v2", "ts": ts, "sport": sport, "ticker": ticker, "game_key": f"{sport}:{event}", "family": series,
            "leg": {"kind": kind}, "draws": {"inputs_stamp": {"tip_utc": tip}}, "yes_bid": bid, "yes_ask": ask, "anchored_p": p, "engine_p": p,
            "anchor_on": [ticker], "row_source": "board", "orders": False, "kelly_fraction": 0}


class _Cache:
    calls = capped = 0

    def __init__(self, results):
        self.results, self.asked = results, []

    def get(self, ticker):
        self.asked.append(ticker)
        r = self.results.get(ticker)
        return {"status": "active", "result": ""} if r is None else {"status": "finalized", "result": r}


TOTAL = "KXNBATOTAL-26DEC15BOSNYK-220"
OPEN = "KXNBATOTAL-26DEC15LALGSW-230"
SEALED = "KXNBASPREAD-26DEC15BOSNYK-BOS4"
OLD_SPREAD = "KXNBASPREAD-26DEC01BOSNYK-BOS4"


def _ledger(tmp_path, rows):
    p = tmp_path / "BOARD_CHALLENGER.jsonl"
    p.write_text("".join(json.dumps(r) + "\n" for r in rows) + json.dumps({"ticker": "x", "ts": "t", "error": "boom"}) + "\n")
    return p


def _rows():
    tip, ts = "2026-12-16T00:00:00Z", "2026-12-15T20:00:00Z"
    return [_row(TOTAL, tip=tip, ts=ts), _row(OPEN, tip=tip, ts=ts), _row(SEALED, tip=tip, ts=ts, kind="spread"),
            _row(OLD_SPREAD, tip="2026-12-02T00:00:00Z", ts="2026-12-01T20:00:00Z", kind="spread")]


def test_settled_copy_is_appended_once_and_the_ledger_is_untouched(tmp_path):
    led = _ledger(tmp_path, _rows())
    before = led.read_bytes()
    cache = _Cache({TOTAL: "yes", OLD_SPREAD: "no", SEALED: "yes"})
    first = S.run(led, cache, now=NOW)
    assert (first["newly_settled"], first["unsettled"], first["sealed"]) == (2, 1, 1)
    second = S.run(led, cache, now=NOW)
    assert (second["newly_settled"], second["already_settled"]) == (0, 2)
    assert led.read_bytes() == before
    copies = {r["ticker"]: r for r in S.rows_of(S.settled_path(led))}
    assert set(copies) == {TOTAL, OLD_SPREAD}                  # the open market is not guessed
    assert copies[TOTAL]["outcome"] == 1 and copies[OLD_SPREAD]["outcome"] == 0
    logged = _rows()[0]
    assert {k: copies[TOTAL][k] for k in logged} == logged
    assert set(copies[TOTAL]) - set(logged) == set(S.C.SETTLEMENT_FIELDS)


def test_sealed_rows_are_never_requested(tmp_path):
    cache = _Cache({SEALED: "yes"})
    S.run(_ledger(tmp_path, _rows()), cache, now=NOW)
    assert SEALED not in cache.asked
    combo = {"row_source": "combo", "ticker": "KXMVE-1", "legs": [{"ticker": TOTAL, "side": "yes"}, {"ticker": SEALED, "side": "no"}], "draws": {}}
    assert S.is_sealed(combo)
    assert S.ticker_sealed("KXNHLSPREAD-26DEC13BOSNYR-BOS1", None)          # no start time: the evening of 12-13 counts
    assert not S.ticker_sealed("KXNHLSPREAD-26DEC12BOSNYR-BOS1", None)
    assert not S.ticker_sealed("KXNHLTOTAL-26DEC20BOSNYR-6", None)


def test_counts_add_up_and_print_no_outcome(tmp_path, capsys):
    led = _ledger(tmp_path, _rows())
    S.run(led, _Cache({TOTAL: "yes", OLD_SPREAD: "no"}), now=NOW)
    S.main(["--ledger", str(led), "--counts"])
    out = capsys.readouterr().out
    assert "outcome" not in out
    assert json.loads(out)["total"] == {"logged": 4, "settled": 2, "unsettled": 1, "sealed": 1}


def test_forward_score_drops_frozen_population_even_if_a_copy_carries_it(tmp_path):
    led = _ledger(tmp_path, _rows())
    S.run(led, _Cache({TOTAL: "yes", OLD_SPREAD: "no"}), now=NOW)
    S.C.append_jsonl(S.settled_path(led))({**_rows()[2], "outcome": 1})          # a sealed row that reached the settled file some other way
    rows, drop = F.select(led)
    assert set(rows) == {TOTAL, OLD_SPREAD} and drop["sealed"] == 1
    res = F.score(led)
    assert {(r["family"], r["legs"]) for r in res["table"]} == {("KXNBATOTAL", 1), ("KXNBASPREAD", 1)}
    assert "DESCRIPTIVE" in F.render(res)


def test_forward_score_takes_the_latest_row_before_the_start(tmp_path):
    tip = "2026-12-16T00:00:00Z"
    rows = [_row(TOTAL, tip=tip, ts=t, p=p) for t, p in (("2026-12-15T10:00:00Z", 0.3), ("2026-12-15T23:00:00Z", 0.6), ("2026-12-16T01:00:00Z", 0.99))]
    led = _ledger(tmp_path, rows)
    S.run(led, _Cache({TOTAL: "yes"}), now=NOW)
    got, drop = F.select(led)
    assert got[TOTAL]["anchored_p"] == 0.6 and drop["logged_after_start"] == 1
