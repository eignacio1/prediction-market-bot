"""W182.5: the nightly parlay log. No network: the fetch is a fake."""
from __future__ import annotations

import gzip
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import parlay_log_install as I  # noqa: E402
import run_parlay_log as R  # noqa: E402

PY = "KXNFLPASSYDS-26DEC20KCBUF-KCPMAHOMES15-250"
REC = "KXNFLRECYDS-26DEC20KCBUF-KCTKELCE87-60"
OPP = "KXNFLRECYDS-26DEC20KCBUF-BUFSDIGGS14-60"
NOW = 1_766_300_400


def ticket(legs, q=None, kind="trade", **kw):
    t = {"ticker": "KXMVE-T" + str(len(legs)) + legs[0][0][-3:] + legs[-1][0][-3:], "kind": kind, "ts": NOW, "legs": legs,
         "q": {a: [0.48, 0.52, 0] for a, _ in legs} if q is None else q}
    return {**t, **kw}


def test_statuses_and_pairs():
    cache: dict = {}
    r = R.row_of(ticket([[PY, "yes"], [REC, "yes"]], paid=0.34), cache)
    assert r["status"] == "priced" and r["indep"] == 0.25 and r["ours"] > 0.27 and r["taker"] is None
    assert r["pairs"] == {"0-1": "accepted:nfl|PASSYDS|RECYDS|mates"} and r["fee"] == round(0.07 * 0.34 * 0.66, 4) and r["fee_verified"] is False
    assert R.row_of(ticket([[REC, "yes"], [OPP, "yes"]]), cache)["status"] == "refused"
    r = R.row_of(ticket([[PY, "yes"], [REC, "yes"]], q={}), cache)
    assert r["status"] == "no_quote" and r["pairs"]["0-1"].startswith("accepted")       # the pair status needs no quote
    r = R.row_of(ticket([[PY, "yes"], ["KXBTCD-26DEC20-T100000", "yes"]]), cache)
    assert r["status"] == "status_only" and r["ours"] is None and r["pairs"]["0-1"] == "unnamed"
    wide = {PY: [0.30, 0.55, 0], REC: [0.48, 0.52, 0]}
    assert R.row_of(ticket([[PY, "yes"], [REC, "yes"]], q=wide), cache)["status"] == "no_quote"
    other = "KXNFLPASSYDS-26DEC21DALNYG-DALDPRESCOTT4-250"
    r = R.row_of(ticket([[PY, "yes"], [other, "no"]]), cache)
    assert r["status"] == "priced" and r["cross_game_independent"] is True and r["indep"] == 0.25 and abs(r["ours"] - 0.25) < 0.002


class Fake:
    def __init__(self):
        self.calls = []

    def __call__(self, path, **q):
        self.calls.append((path, q))
        legs = [{"market_ticker": PY, "side": "yes"}, {"market_ticker": REC, "side": "yes"}]
        if path == "/markets/trades":
            return {"trades": [{"ticker": "KXMVE-A", "created_time": "2025-12-21T05:00:00.5Z", "yes_price_dollars": "0.34",
                                "taker_side": "yes", "count_fp": "3"}, {"ticker": "KXNFLGAME-X", "yes_price_dollars": "0.5"}]}
        if path == "/markets" and q.get("status") == "open":
            return {"markets": [{"ticker": "KXMVE-B", "yes_ask_dollars": "0.40", "mve_selected_legs": legs},
                                {"ticker": "KXMVE-C", "yes_ask_dollars": "0", "mve_selected_legs": legs}], "cursor": ""}
        if path == "/markets":
            return {"markets": [{"ticker": "KXMVE-A", "mve_selected_legs": legs}]}
        return {"markets": [{"market_ticker": t, "candlesticks": [{"end_period_ts": q["end_ts"] - 60, "yes_bid": {"close_dollars": "0.48"},
                                                                   "yes_ask": {"close_dollars": "0.52"}}]} for t in q["market_tickers"].split(",")]}


def test_gather_logs_trades_and_asks_and_counts_the_rest():
    got = R.gather(Fake(), NOW - 7200, NOW)
    kinds = {t["ticker"]: t["kind"] for t in got["tickets"]}
    assert kinds == {"KXMVE-A": "trade", "KXMVE-B": "ask"} and got["counts"]["no_trade_no_ask"] == 1
    a = next(t for t in got["tickets"] if t["ticker"] == "KXMVE-A")
    assert a["paid"] == 0.34 and a["taker"] == "yes" and a["q"][PY] == [0.48, 0.52, 60] and a["trades"] == 2


def test_call_budget_stops_and_says_so():
    def none_left(path, **q):
        raise R.OutOfCalls
    assert R.gather(none_left, NOW - 3600, NOW)["counts"] == {"stopped_at_call_budget": 1}


def test_replay_writes_rows_under_the_byte_cap_with_no_network(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "Calls", None)                                  # any live read would fail
    inp = tmp_path / "in.json.gz"
    inp.write_bytes(gzip.compress(json.dumps({"tickets": [ticket([[PY, "yes"], [REC, "yes"]], paid=0.3)], "now": NOW, "counts": {}}).encode()))
    assert R.main(["--inputs", str(inp), "--out", str(tmp_path)]) == 0
    day = datetime.fromtimestamp(NOW, timezone.utc).strftime("%Y%m%d")
    assert len(gzip.decompress((tmp_path / f"night-{day}.jsonl.gz").read_bytes()).splitlines()) == 1
    assert not (tmp_path / "state.json").exists()
    summary: dict = {}
    R.write(tmp_path / "x.gz", [{"t": f"T{i}", "pad": i * 7919 % 104729} for i in range(3000)], summary, cap=4000)
    assert summary["bytes"] <= 4000 and summary["rows_written"] + summary["rows_dropped_for_size"] == 3000 and summary["rows_dropped_for_size"] > 0


def test_install_refuses_on_red_memory_and_the_line_has_a_registry_entry(tmp_path, capsys):
    now = datetime(2026, 12, 26, tzinfo=timezone.utc)
    log = tmp_path / "mem.log"
    log.write_text("".join(f"{(now - timedelta(minutes=i)).strftime('%Y-%m-%dT%H:%M:%SZ')} {100 if i == 5 else 400}\n" for i in range(1300)))
    wrote = []
    assert I.main(["install"], now=now, sample_log=log, write=wrote.append) == 0
    assert "REFUSED: memory gate" in capsys.readouterr().out and not wrote
    assert I.base.wanted_lines(I.TARGET, (ROOT / "deploy" / "cron.parlay_log").read_text(), I.base.aci._rr().load())


def test_links_switch_off_leaves_rows_byte_identical_and_on_adds_only_the_decision(monkeypatch):
    t = ticket([[PY, "yes"], [REC, "yes"]], paid=0.20, taker="yes")
    monkeypatch.delenv(R.LINKS_SWITCH, raising=False)
    off = R.row_of(t, {})
    for value in ("", "off", "0"):
        monkeypatch.setenv(R.LINKS_SWITCH, value)
        assert json.dumps(R.row_of(t, {})) == json.dumps(off)
    monkeypatch.setenv(R.LINKS_SWITCH, "on")
    on = R.row_of(t, {})
    assert on.pop("decision") == "buy" and on == off


def test_verdict_pays_the_fee_and_only_trades_a_priced_ticket():
    priced = {"status": "priced", "ours": 0.30}
    assert R.P.verdict(priced, 0.27) == "buy" and R.P.verdict(priced, 0.33) == "sell" and R.P.verdict(priced, 0.29) == "pass"
    assert R.P.verdict({"status": "unproven", "ours": 0.9}, 0.2) == "pass" and R.P.verdict(priced, None) == "pass"
    assert R.yes_price({"paid": 0.7, "taker": "no"}) == 0.3 and R.yes_price({"paid": 0.7, "taker": "no", "ask": 0.4}) == 0.4


def test_settle_writes_ticket_and_leg_results_beside_the_night_and_asks_once(tmp_path):
    rows = [R.row_of(ticket([[PY, "yes"], [REC, "no"]], paid=0.3), {}), R.row_of(ticket([[REC, "yes"], [OPP, "yes"]], paid=0.2), {})]
    R.write(tmp_path / "night-20261220.jsonl.gz", rows, {})
    before = (tmp_path / "night-20261220.jsonl.gz").read_bytes()
    known = {rows[0]["t"]: "no", PY: "yes", REC: "yes"}                      # the second ticket has no result yet

    def get(path, **q):
        return {"markets": [{"ticker": t, "result": known.get(t, "")} for t in q["tickers"].split(",")]}

    assert R.settle(get, tmp_path) == {"settled": 1, "not_settled_yet": 1}
    assert R.read_rows(tmp_path / "settled-20261220.jsonl.gz") == [{"t": rows[0]["t"], "result": "no", "legs": ["yes", "yes"]}]
    known[rows[1]["t"]] = "yes"
    assert R.settle(get, tmp_path) == {"settled": 1, "not_settled_yet": 0}
    assert R.settle(get, tmp_path) == {} and (tmp_path / "night-20261220.jsonl.gz").read_bytes() == before

    def none_left(path, **q):
        raise R.OutOfCalls
    (tmp_path / "settled-20261220.jsonl.gz").unlink()
    assert R.settle(none_left, tmp_path) == {"stopped_at_call_budget": 1}
