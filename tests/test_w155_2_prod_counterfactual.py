"""W155.2: the production counterfactual fill read. Fixtures only; a fake public API stands in for production, nothing touches a venue."""
import json
import re
import sys
import urllib.error
import urllib.parse
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import board_survey_sports_store as bs  # noqa: E402
import distance_to_optimum as d  # noqa: E402
import prod_counterfactual_fill_read as pc  # noqa: E402

T0 = datetime(2026, 11, 30, 20, 0, 0, tzinfo=timezone.utc)
TK_NBA = "KXNBASPREAD-26NOV30AAABBB-AAA5"
TK_NFL = "KXNFLGAME-26NOV30CCCDDD-CCC"


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def order_row(oid, tk, side="yes", dt=0, py=0.50, arm="FADE", stake=10.0, sport="nba"):
    return {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(T0 + timedelta(seconds=dt)), "arm": arm, "sport": sport, "ticker": tk,
            "side": side, "entry_price": py if side == "yes" else round(1 - py, 4), "price_yes": py, "stake_usd": stake,
            "book_at_submit": {"yes_bid": py, "yes_ask": py + 0.02, "own_touch_size": 30.0, "spread": 0.02}}


def write(tmp, orders, cancels):
    op, pp = tmp / "orders.jsonl", tmp / "policy.jsonl"
    op.write_text("\n".join(json.dumps(o) for o in orders) + "\n")
    pp.write_text("\n".join(json.dumps({"event": "cancel_ok", "order_id": oid, "ts": iso(T0 + timedelta(seconds=s))}) for oid, s in cancels) + "\n")
    return op, pp


class Prod:
    """A fake production public API: markets (exists), trades, candles. Records every URL it is asked."""

    def __init__(self, markets, trades=None, candles=None):
        self.markets, self.trades, self.candles, self.urls = set(markets), trades or {}, candles or {}, []

    def __call__(self, url):
        self.urls.append(url)
        u = urllib.parse.urlparse(url)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        path = u.path.replace("/trade-api/v2", "")
        if path == "/markets/trades":
            return 200, json.dumps({"trades": self.trades.get(q["ticker"], []), "cursor": ""}).encode()
        if path.endswith("/candlesticks"):
            tk = path.split("/")[-2]
            return 200, json.dumps({"candlesticks": self.candles.get(tk, [])}).encode()
        m = re.fullmatch(r"/markets/([^/]+)", path)
        if m and m.group(1) in self.markets:
            return 200, json.dumps({"market": {"ticker": m.group(1)}}).encode()
        raise urllib.error.HTTPError(url, 404, "nf", {}, None)


def prod_of(fake):
    return pc.ProductionPublic(bs.Client(opener=fake, pause=0, sleep=lambda s: None))


def trade(dt, yes, count=5, taker="no"):
    return {"created_time": iso(T0 + timedelta(seconds=dt)), "yes_price_dollars": f"{yes / 100:.2f}", "no_price_dollars": f"{(100 - yes) / 100:.2f}",
            "count_fp": f"{count:.2f}", "taker_side": taker}


def candle(dt, yb, ya):
    return {"end_period_ts": int((T0 + timedelta(seconds=dt)).timestamp()), "yes_bid": {"close_dollars": f"{yb / 100:.2f}"},
            "yes_ask": {"close_dollars": f"{ya / 100:.2f}"}}


def run(tmp, fake, orders, cancels, per_stratum=6):
    op, pp = write(tmp, orders, cancels)
    return pc.run(op, pp, prod_of(fake), "2026-11-30", "2026-11-30", per_stratum, 600.0, thin_store=None)


# ---------------------------------------------------------------- the label and the getter

def test_label_prints_first_and_last_in_every_output(tmp_path):
    fake = Prod({TK_NBA}, {TK_NBA: [trade(10, 49)]}, {TK_NBA: [candle(30, 49, 51), candle(70, 49, 51)]})
    res = run(tmp_path, fake, [order_row("o1", TK_NBA)], [("o1", 60)])
    txt = pc.render(res)
    assert txt.splitlines()[0] == pc.LABEL and txt.splitlines()[-1] == pc.LABEL
    assert "NOT execution evidence (GG-527)" in pc.LABEL and "E1-E3" in pc.LABEL and "H-EXEC-4" in pc.LABEL
    # also when nothing could be read at all
    empty = pc.render(run(tmp_path, Prod(set()), [order_row("o1", TK_NBA)], [("o1", 60)]))
    assert empty.splitlines()[0] == pc.LABEL


def test_only_the_production_public_api_is_called(tmp_path):
    fake = Prod({TK_NBA}, {TK_NBA: [trade(10, 49)]}, {TK_NBA: [candle(70, 49, 51)]})
    run(tmp_path, fake, [order_row("o1", TK_NBA)], [("o1", 60)])
    assert fake.urls and all(u.startswith(bs.API) for u in fake.urls)
    assert not any("demo" in u or "portfolio" in u for u in fake.urls)
    assert pc.ProductionPublic.base == bs.API and "demo" not in bs.API


def test_source_never_reaches_demo_fills_settlements_or_outcomes():
    code = (REPO / "scripts" / "prod_counterfactual_fill_read.py").read_text().split('"""', 2)[2]  # the docstring names what it does NOT read
    for banned in ("/portfolio", "authenticated=True", "KalshiMarketClient", "settle", "market_result", "pnl", "won", "fill_join", "pull_fills"):
        assert banned not in code, banned


# ---------------------------------------------------------------- the fill rules

def _o(side="yes", limit=50, n=20, ts=0.0, end=60.0):
    return {"side": side, "limit": limit, "n": n, "ts": ts, "end": end}


def _p(ts, yes, n=5, taker="no"):
    return {"ts": ts, "yes": yes, "no": 100 - yes, "n": n, "taker": taker}


def test_yes_buyer_rules_a_and_b():
    r = pc.evaluate(_o(), [_p(10, 49, n=30)], [], [])
    assert (r["a_thr"], r["a"], r["b"], r["a_any"]) == (True, True, True, True)
    r = pc.evaluate(_o(), [_p(10, 50, n=5)], [], [])  # at the limit: rule (a) yes, strictly-through no, size 5 < 20 so (b) no
    assert (r["a_thr"], r["a"], r["b"]) == (False, True, False)
    r = pc.evaluate(_o(), [_p(10, 51, n=99)], [], [])  # above our bid: nothing
    assert (r["a_thr"], r["a"], r["b"], r["a_any"]) == (False, False, False, False)
    r = pc.evaluate(_o(), [_p(10, 49, n=5)], [], [])
    assert (r["a"], r["b"]) == (True, False)  # a print through us, smaller than our size


def test_prints_outside_the_rest_do_not_count():
    r = pc.evaluate(_o(ts=100, end=160), [_p(99, 40), _p(161, 40)], [], [])
    assert r["a"] is False and r["a_any"] is False
    assert pc.evaluate(_o(ts=100, end=160), [_p(160, 40)], [], [])["a"] is True  # inclusive end


def test_taker_side_decides_who_hit_whom():
    # a YES buyer is hit by a taker who bought NO (taker_side "no"); a taker who bought YES lifted an ask and cannot have filled our bid
    assert pc.evaluate(_o(), [_p(10, 49, taker="yes")], [], [])["a"] is False
    assert pc.evaluate(_o(), [_p(10, 49, taker="yes")], [], [])["a_any"] is True  # the fill_cause convention, shown for comparison
    assert pc.evaluate(_o(), [_p(10, 49, taker=None)], [], [])["a"] is True       # unknown side: counted, not dropped
    # a NO buyer at 30 cents (yes 70) is hit by a taker who bought YES
    no = _o(side="no", limit=30)
    assert pc.evaluate(no, [{"ts": 5, "yes": 71, "no": 29, "n": 5, "taker": "yes"}], [], [])["a"] is True
    assert pc.evaluate(no, [{"ts": 5, "yes": 71, "no": 29, "n": 5, "taker": "no"}], [], [])["a"] is False
    assert pc.evaluate(no, [{"ts": 5, "yes": 69, "no": 31, "n": 5, "taker": "yes"}], [], [])["a"] is False  # no price 31 > 30: above our bid


def test_failed_read_is_none_not_false():
    r = pc.evaluate(_o(), None, None, [])
    assert r["read_prints"] is False and r["a"] is None and r["markout_why"] == "read_failed"
    assert pc.fill_counts([(_o(), r)])["unread"] == 1 and pc.fill_counts([(_o(), r)])["n"] == 0


# ---------------------------------------------------------------- touch and markout

def test_touch_classes_both_sides():
    def c(dt, yb, ya):
        return {"end": float(dt), "yes_bid": float(yb), "yes_ask": float(ya)}
    assert pc.evaluate(_o(limit=50), [], [c(30, 52, 54)], [])["touch"] == "behind"
    assert pc.evaluate(_o(limit=50), [], [c(30, 50, 52)], [])["touch"] == "at"
    assert pc.evaluate(_o(limit=50), [], [c(30, 47, 50)], [])["touch"] == "crosses"
    assert pc.evaluate(_o(limit=50), [], [c(30, 47, 52)], [])["touch"] == "inside"
    # NO buyer at 46: own bid = 100 - yes_ask
    assert pc.evaluate(_o(side="no", limit=46), [], [c(30, 44, 54)], [])["touch"] == "at"


def test_markout_is_the_candle_at_plus_60s_and_never_filled_in():
    def c(dt, yb, ya):
        return {"end": float(dt), "yes_bid": float(yb), "yes_ask": float(ya)}
    r = pc.evaluate(_o(limit=50), [], [c(30, 50, 52), c(75, 54, 56)], [])  # first candle ending >= 60 s is the 75 s one: mid 55 - 50
    assert r["markout"] == 5.0
    r = pc.evaluate(_o(side="no", limit=45), [], [c(75, 54, 56)], [])      # NO own mid = 100 - 55 = 45, minus 45
    assert r["markout"] == 0.0
    assert pc.evaluate(_o(), [], [c(30, 50, 52)], [])["markout_why"] == "no_candle"            # nothing at or after +60 s
    assert pc.evaluate(_o(), [], [c(400, 50, 52)], [])["markout_why"] == "no_candle"           # 340 s late: not a stand-in
    assert pc.evaluate(_o(), [], [{"end": 70.0, "yes_bid": None, "yes_ask": 52.0}], [])["markout_why"] == "no_quote"
    assert pc.evaluate(_o(), [], [], [])["markout"] is None


# ---------------------------------------------------------------- sample, rest window, recorded books

def test_stratified_sample_is_deterministic_and_capped_per_stratum():
    os_ = [{"id": f"o{i}", "ts": float(i), "day": "2026-11-30", "family": "spread", "arm": "FADE"} for i in range(50)]
    os_ += [{"id": f"x{i}", "ts": float(i), "day": "2026-11-30", "family": "total", "arm": "RIDE"} for i in range(3)]
    a, b = pc.stratified_sample(os_, 6), pc.stratified_sample(list(reversed(os_)), 6)
    assert [o["id"] for o in a] == [o["id"] for o in b]
    assert sum(1 for o in a if o["family"] == "spread") == 6 and sum(1 for o in a if o["family"] == "total") == 3


def test_rest_window_uses_the_logged_cancel_else_the_nominal_life(tmp_path):
    op, pp = write(tmp_path, [order_row("o1", TK_NBA, dt=0), order_row("o2", TK_NBA, dt=100)], [("o1", 75)])
    orders, meta = pc.load_orders(op, pp, T0.timestamp() - 3600, T0.timestamp() + 3600)
    by = {o["id"]: o for o in orders}
    assert by["o1"]["end"] - by["o1"]["ts"] == 75 and by["o1"]["src"] == "logged"
    assert by["o2"]["end"] - by["o2"]["ts"] == pc.NOMINAL_REST_S and by["o2"]["src"] == "nominal"
    assert meta["logged"] == 1 and meta["nominal"] == 1  # counted, never dropped
    assert by["o1"]["n"] == 20 and by["o1"]["family"] == "spread"  # 10 / 0.50


def test_recorded_books_are_read_and_unchanged_rows_repeat_the_last_book(tmp_path):
    store = tmp_path / "thin"
    store.mkdir()
    rows = [{"kind": "orderbook", "ticker": TK_NBA, "retrieved_utc": iso(T0 - timedelta(minutes=10)), "book": {"orderbook": {"yes": [[40, 5], [44, 2]], "no": [[52, 9]]}}},
            {"kind": "unchanged", "ticker": TK_NBA, "retrieved_utc": iso(T0 + timedelta(minutes=5)), "unchanged_of": "h"},
            {"kind": "orderbook", "ticker": "OTHER-1", "retrieved_utc": iso(T0), "book": {"orderbook": {"yes": [[1, 1]]}}}]
    (store / "books_2026-11-30.jsonl").write_text("\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n")
    got = pc.read_recorded_books(store, ["2026-11-30"], {TK_NBA})
    assert set(got) == {TK_NBA} and [(b[1], b[2]) for b in got[TK_NBA]] == [(44, 52), (44, 52)]
    assert pc.best_bids({"orderbook_fp": {"yes_dollars": [["0.41", "3.00"]], "no_dollars": []}}) == (41.0, None)


# ---------------------------------------------------------------- end to end, the match rule, the 50% bar

def test_end_to_end_flags_markout_and_the_match_bar(tmp_path):
    orders = [order_row("n1", TK_NBA, dt=0), order_row("n2", TK_NBA, dt=600, py=0.40), order_row("f1", TK_NFL, sport="nfl")]
    fake = Prod({TK_NBA},  # the NFL ticker is NOT on production
                {TK_NBA: [trade(10, 49, count=25)]},                       # through o1's 50 inside its 60 s rest; o2 (rests 600..660) sees nothing
                {TK_NBA: [candle(30, 49, 51), candle(75, 52, 54), candle(690, 39, 41), candle(750, 41, 43)]})
    res = run(tmp_path, fake, orders, [("n1", 60), ("n2", 660)])
    m = pc.match_by_family(res["rows"])
    assert m["spread"]["matched"] == 2 and m["moneyline"]["absent"] == 1 and m["moneyline"]["matched"] == 0
    ok = pc.counterfactual_families(m)
    assert ok == {"spread": True, "moneyline": False}
    by = {o["id"]: r for o, r in res["rows"]}
    assert by["n1"]["a"] is True and by["n1"]["b"] is True and by["n1"]["markout"] == 3.0  # candle at 75 s: bid 52 ask 54 -> mid 53, minus 50
    assert by["n2"]["a"] is False and by["n2"]["markout"] == 0.0                                   # first candle >= 660 s is the 690 s one: mid 40, minus 40
    txt = pc.render(res)
    assert "moneyline" in txt and "no counterfactual" in txt
    assert "FADE" in txt.split("FILL (")[1] and "moneyline/FADE" not in txt  # the unmatched family gets no fill row
    s = json.loads(re.search(r"^SUMMARY_JSON: (.*)$", txt, re.M).group(1))
    assert s["families"]["spread"]["counterfactual"] is True and s["families"]["moneyline"]["counterfactual"] is False
    assert s["cells"]["spread/FADE"] == {"n": 2, "a_thr": 1, "a": 1, "b": 1, "a_any": 1}


def test_a_family_with_a_failed_ticker_read_is_counted_not_filled_in(tmp_path):
    class Flaky(Prod):
        def __call__(self, url):
            if "/markets/trades" in url:
                raise urllib.error.HTTPError(url, 500, "boom", {}, None)
            return super().__call__(url)
    res = run(tmp_path, Flaky({TK_NBA}, {}, {TK_NBA: [candle(70, 49, 51)]}), [order_row("o1", TK_NBA)], [("o1", 60)])
    r = res["rows"][0][1]
    assert r["read_prints"] is False and r["a"] is None
    assert res["prod_stats"].get("failed", 0) >= 1


def test_output_stays_under_the_bridge_cap_and_keeps_the_label_and_json(tmp_path):
    rows = []
    for i in range(400):
        o = {"id": f"o{i}", "ts": 1.0, "end": 61.0, "day": f"2026-11-{1 + i % 28:02d}", "ticker": "T", "side": "yes", "limit": 50, "n": 1,
             "arm": f"ARM{i % 40}", "sport": "NBA", "family": "spread"}
        rows.append((o, {"read_prints": True, "book_evidence": True, "a": True, "b": False, "a_thr": False, "a_any": True}))
    res = {"read_utc": "2026-12-09T00:00:00Z", "days": ["2026-11-01", "2026-11-28"], "population": 400, "orders_meta": {}, "sampled": 400,
           "per_stratum": 6, "rows": rows, "skipped": {}, "tickers": 1, "books_tickers": 0, "prod_stats": {}, "exists": {}}
    txt = pc.render(res)
    assert len(txt) <= pc.MAX_OUT and txt.splitlines()[0] == pc.LABEL and txt.splitlines()[-1] == pc.LABEL and "SUMMARY_JSON" in txt


# ---------------------------------------------------------------- distance_to_optimum: the labelled section outside E1-E3

CF_RESULT = """# Box task `prod_counterfactual_fill_read` — 20261210T0600Z

- ran: {ran} on root@box:/opt/prediction-market-bot
- exit code: 0

```
{label}
SUMMARY_JSON: {js}
{label}
```
"""


def _summary():
    return {"read_utc": "2026-12-10T06:00:00Z", "from": "2026-11-18", "to": "2026-12-08", "sampled": 300, "orders": 9000,
            "families": {"spread": {"sampled": 100, "matched": 80, "counterfactual": True}, "prop": {"sampled": 50, "matched": 10, "counterfactual": False}},
            "cells": {"spread/FADE": {"n": 60, "a_thr": 5, "a": 30, "b": 12, "a_any": 33}, "spread/RIDE": {"n": 20, "a_thr": 1, "a": 8, "b": 2, "a_any": 8}}}


def test_distance_section_prints_its_label_first_and_is_not_an_e_row(tmp_path):
    out = tmp_path / d.BOX_D6_DIR
    out.mkdir(parents=True)
    now = datetime(2026, 12, 11, tzinfo=timezone.utc)
    (out / "20261210T0600Z_prod_counterfactual_fill_read.md").write_text(
        CF_RESULT.format(ran="2026-12-10T06:01:00Z", label=pc.LABEL, js=json.dumps(_summary())))
    ms = d.counterfactual(tmp_path, now)
    assert [m["id"] for m in ms] == ["CF"] and ms[0]["status"] == "OK" and ms[0]["label"] == d.CF_LABEL
    assert "spread match 80% · a 48% b 18% (n=80)" in ms[0]["value"] and "prop no counterfactual (match 20%, n=50)" in ms[0]["value"]
    assert not {"E1", "E2", "E3"} & {m["id"] for m in ms}
    line = d.render({"generated": "x", "repo": "r", "measures": ms}).splitlines()[1]
    assert line.startswith("  CF  " + d.CF_LABEL) and d.CF_LABEL.startswith("COUNTERFACTUAL")


def test_distance_section_prints_its_label_first_when_there_is_no_result(tmp_path):
    ms = d.counterfactual(tmp_path)
    assert ms[0]["status"] == "UNAVAILABLE" and ms[0]["label"] == d.CF_LABEL
    assert d.render({"generated": "x", "repo": "r", "measures": ms}).splitlines()[1].startswith("  CF  " + d.CF_LABEL)


def test_distance_section_ignores_a_failed_run_and_is_registered_outside_the_e_rows():
    assert d.parse_cf(CF_RESULT.format(ran="2026-12-10T06:01:00Z", label="x", js="{}").replace("exit code: 0", "exit code: 1")) is None
    assert d.parse_cf("- ran: 2026-12-10T06:01:00Z\n- exit code: 0\n\nno json here") is None
    import inspect
    assert "counterfactual" in inspect.getsource(d.compute) and "execution" in inspect.getsource(d.compute)


def test_the_box_task_is_allowlisted_read_only_and_takes_no_arguments():
    import box_tasks
    cmd = box_tasks.TASKS["prod_counterfactual_fill_read"]
    assert cmd.endswith("scripts/prod_counterfactual_fill_read.py") and ">>" not in cmd and "install" not in cmd and ";" not in cmd
