"""W133.2: fill-cause read. No network: a fake venue serves fills, settlements and public trades."""
import json
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fill_cause_read as fcr  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402
from test_w131_3_fill_join import NOW, T0, Venue, iso  # noqa: E402


def row(oid, side="yes", arm="FADE", dt=0, py=0.50, book=None, tk="KXNBAGAME-26NOV20AAABBB-AAA"):
    r = {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(T0 + timedelta(minutes=dt)), "arm": arm, "sport": "nba",
         "ticker": tk, "side": side, "entry_price": py if side == "yes" else 1 - py, "price_yes": py, "stake_usd": 10.0}
    if book is not None:
        r["book_at_submit"] = book
    return r


BOOK = {"yes_bid": 0.50, "yes_ask": 0.54, "own_touch_size": 30.0, "spread": 0.04}


def test_touch_offsets_both_sides():
    o = {"side": "yes", "entry_price": 0.50, "book_at_submit": BOOK}
    assert fc.touch_of(o)["offset_ticks"] == 0
    o["entry_price"] = 0.52  # inside the spread
    assert fc.touch_of(o)["offset_ticks"] == -2
    o["entry_price"] = 0.48  # behind the touch
    assert fc.touch_of(o)["offset_ticks"] == 2
    n = {"side": "no", "entry_price": 0.46, "book_at_submit": BOOK}  # no bid = 1 - 0.54 = 0.46
    t = fc.touch_of(n)
    assert t["offset_ticks"] == 0 and abs(t["bid"] - 0.46) < 1e-9
    assert fc.touch_of({"side": "yes", "entry_price": 0.5}) is None
    assert fc.touch_of({"side": "yes", "entry_price": 0.5, "book_at_submit": {"yes_bid": 0.5}}) is None


def test_trade_through_counts_and_sides():
    o = {"side": "yes", "entry_price": 0.50}
    t0 = T0.timestamp()
    tr = [{"created_time": iso(T0 + timedelta(seconds=5)), "yes_price_dollars": "0.49"},
          {"created_time": iso(T0 + timedelta(seconds=6)), "yes_price_dollars": "0.50"},
          {"created_time": iso(T0 + timedelta(seconds=7)), "yes_price_dollars": "0.51"},
          {"created_time": iso(T0 + timedelta(seconds=300)), "yes_price_dollars": "0.40"}]
    assert fc.trade_through(tr, o, t0, t0 + 60) == (1, 1)
    n = {"side": "no", "entry_price": 0.30}
    tn = [{"created_time": iso(T0 + timedelta(seconds=5)), "no_price": 29}, {"created_time": iso(T0 + timedelta(seconds=5)), "no_price": 30}]
    assert fc.trade_through(tn, n, t0, t0 + 60) == (1, 1)


def test_cause_order():
    behind = {"offset_ticks": 1}
    at = {"offset_ticks": 0}
    assert fc.cause_of({}, behind, (0, 0), (9, 9)) == "placement"
    assert fc.cause_of({}, at, (1, 0), (0, 0)) == "through"
    assert fc.cause_of({}, at, (0, 2), (0, 0)) == "queue"
    assert fc.cause_of({}, at, (0, 0), (0, 1)) == "lifetime"
    assert fc.cause_of({}, at, (0, 0), (0, 0)) == "market"


def test_hazards_flat_and_empty():
    assert fc.hazards([], 0) == [None, None, None]
    h = fc.hazards([5.0, 45.0], 4)
    assert h[0] == round(1 / (4 * 20), 5) and h[1] == 0.0 and h[2] == round(1 / (3 * 20), 5)


class TradeVenue(Venue):
    def __init__(self, fills, trades):
        super().__init__(fills, [], {})
        self.trades = trades

    def get(self, path, params=None, authenticated=False):
        if path == "/markets/trades":
            return True, {"trades": self.trades.get(params["ticker"], [])}
        if path == "/portfolio/settlements":
            return True, {"settlements": [], "cursor": None}
        return super().get(path, params, authenticated)


def test_end_to_end_causes(tmp_path):
    log = tmp_path / "orders.jsonl"
    pol = tmp_path / "pol.jsonl"
    behind = {**BOOK, "yes_bid": 0.55, "yes_ask": 0.59}  # limit 0.50 is 5 ticks behind the touch
    rows = [row("f1", dt=0, book=BOOK, tk="T-FILL"), row("pl", dt=1, book=behind, tk="T-PL"),
            row("qu", dt=2, book=BOOK, tk="T-QU"), row("lt", dt=3, book=BOOK, tk="T-LT"), row("mk", dt=4, book=BOOK, tk="T-MK"),
            row("nb", dt=5, tk="T-NB")]
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    cancel = [{"event": "cancel_ok", "order_id": i, "ts": iso(T0 + timedelta(minutes=m, seconds=60))}
              for i, m in (("pl", 1), ("qu", 2), ("lt", 3), ("mk", 4), ("nb", 5))]
    pol.write_text("\n".join(json.dumps(r) for r in cancel) + "\n")
    fills = [{"order_id": "f1", "created_time": iso(T0 + timedelta(seconds=30)), "yes_price_dollars": "0.50", "count_fp": "20.00",
              "is_taker": False, "ticker": "T-FILL"}]
    tm = lambda m, s, p: {"created_time": iso(T0 + timedelta(minutes=m, seconds=s)), "yes_price_dollars": p}
    trades = {"T-QU": [tm(2, 20, "0.50")], "T-LT": [tm(3, 90, "0.49")], "T-MK": []}
    v = TradeVenue(fills, trades)
    res = fc.run(log, pol, v.get, sample=10, now=NOW)
    b = {x["arm"] + x["side"]: x for x in res["books"]}["FADEyes"]
    assert b["placed"] == 6 and b["filled"] == 1 and b["no_book"] == 1
    assert b["offset_ticks"]["behind"] == 1 and b["offset_ticks"]["at_touch"] == 4
    assert b["fill_latency_s"]["median"] == 30.0
    assert b["unfilled_rest_s_median"] == 60.0
    c = b["cause_sample"]
    assert (c["placement"], c["queue"], c["lifetime"], c["market"], c["through"]) == (1, 1, 1, 2, 0)  # 'nb' has no book: no_book, trades say market
    assert res["sports"]["NBA"]["filled"] == 1
    # flow counterfactual: T-QU printed at 0.50 (k0 yes), T-LT's 0.49 print is after the life; spread 4 ticks leaves room for k1..3
    f = b["flow_by_offset"]
    assert f["0"]["with_print"] == 1 and f["1"]["eligible"] == f["0"]["eligible"] - 0 and f["3"]["eligible"] >= 1
    assert b["by_placement"]["None"] == {"resolved": 6, "filled": 1}
    out = fcr.render({**res, "orders": res["orders"]}, 5)
    assert "TOP 5 BOOKS" in out and "NBA/" in out


def test_no_client_no_trades_still_counts_placement(tmp_path):
    log = tmp_path / "o.jsonl"
    behind = {**BOOK, "yes_bid": 0.55, "yes_ask": 0.59}
    log.write_text(json.dumps(row("pl", book=behind)) + "\n")
    v = TradeVenue([], {})
    res = fc.run(log, tmp_path / "none.jsonl", v.get, sample=0, now=NOW)
    assert res["books"][0]["cause_sample"]["n"] == 0  # sample 0: nothing asked of the venue


def test_prints_at_or_below_raised_limit():
    o = {"side": "yes", "entry_price": 0.50}
    t0 = T0.timestamp()
    tr = [{"created_time": iso(T0 + timedelta(seconds=5)), "yes_price_dollars": "0.52"}]
    assert fc.prints_at_or_below(tr, o, t0, t0 + 60, 1) == 0
    assert fc.prints_at_or_below(tr, o, t0, t0 + 60, 2) == 1
