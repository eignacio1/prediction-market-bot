"""W81.1-B: the ADR-0072 (c) markout collector. Pure-function tests; no network."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import demo_fill_markout_collector as col  # noqa: E402

T0 = datetime(2026, 10, 21, 1, 0, tzinfo=timezone.utc)


def candle(t, bid, ask):
    return {"end_period_ts": int(t.timestamp()), "yes_bid": {"close_dollars": str(bid)}, "yes_ask": {"close_dollars": str(ask)}}


def test_parse_ts_accepts_five_digit_fraction_and_z():
    assert col.parse_ts("2026-10-20T11:25:03.12345Z") == datetime(2026, 10, 20, 11, 25, 3, 123450, tzinfo=timezone.utc)
    assert col.parse_ts("") is None


def test_held_side_mid_yes_and_no_and_one_sided_is_none():
    c = col.Candles([candle(T0, 0.40, 0.50)])
    assert abs(col.held_side_mid(c, T0.timestamp(), "YES") - 0.45) < 1e-9
    assert abs(col.held_side_mid(c, T0.timestamp(), "NO") - 0.55) < 1e-9
    assert col.held_side_mid(col.Candles([candle(T0, 0.0, 0.50)]), T0.timestamp(), "YES") is None  # no bid: not a quote
    assert col.held_side_mid(c, T0.timestamp() + 3600, "YES") is None  # stale


def test_markouts_for_is_mid_minus_fill_price():
    cs = col.Candles([candle(T0 + timedelta(minutes=m), 0.50, 0.60) for m in (1, 5, 30)])
    m = col.markouts_for(cs, T0, "YES", 0.52)
    assert m == {"h1": 0.03, "h5": 0.03, "h30": 0.03}


def test_group_fills_vwap_and_first_time():
    fs = [{"order_id": "a", "created_time": "2026-10-21T01:00:05Z", "side": "yes", "yes_price_dollars": "0.40", "count_fp": "1"},
          {"order_id": "a", "created_time": "2026-10-21T01:00:01Z", "side": "yes", "yes_price_dollars": "0.60", "count_fp": "3"}]
    g = col.group_fills(fs)["a"]
    assert g["side"] == "YES" and abs(g["price"] - 0.55) < 1e-9 and g["fill_ts"] == datetime(2026, 10, 21, 1, 0, 1, tzinfo=timezone.utc)


def test_collect_skips_pre_epoch_immature_done_and_failed_fetch():
    now = T0 + timedelta(hours=2)
    epoch = T0
    orders = {k: {"ticker": "KXNFLGAME-26OCT21AAABBB-AAA", "arm": "treatment", "order_ts": None} for k in "abcde"}
    fl = lambda mins: {"fill_ts": T0 + timedelta(minutes=mins), "side": "YES", "price": 0.5}  # noqa: E731
    fills = {"a": fl(-10), "b": fl(5), "c": fl(100), "d": fl(10), "e": fl(20)}  # a pre-epoch; c not matured
    cs = col.Candles([candle(T0 + timedelta(minutes=m), 0.5, 0.6) for m in range(0, 60)])
    rows = col.collect(orders, fills, epoch, now, {"d"}, lambda tk, a, b: cs, 50)
    assert [r["order_id"] for r in rows] == ["b", "e"] and rows[0]["h30"] == 0.05 and rows[0]["sport"] == "NFL" and rows[0]["book"] == "shadow"
    assert col.collect(orders, fills, epoch, now, set(), lambda *a: None, 50) == []  # transient failure: retry later
    assert len(col.collect(orders, fills, epoch, now, set(), lambda *a: cs, 1)) == 1  # cap respected


# ---- W145.5 (GG-2014): memory peak cut, rows unchanged -------------------------------------------------------------------

def _raw_fill(oid, t, side="yes", n=1):
    return {"fill_id": "f" + oid, "trade_id": "t" + oid, "order_id": oid, "ticker": "KXNBAGAME-26NOV10AAABBB-1", "side": side, "action": "buy",
            "count": n, "count_fp": f"{n}.00", "yes_price": 40, "no_price": 60, "yes_price_dollars": "0.40", "no_price_dollars": "0.60",
            "is_taker": False, "created_time": t.isoformat().replace("+00:00", "Z"), "ts": int(t.timestamp())}


class _PagedClient:
    def __init__(self, fills, page=2):
        self.fills, self.page = fills, page

    def _get(self, path, params=None, authenticated=False):
        lo = int((params or {}).get("cursor") or 0)
        nxt = lo + self.page
        return True, {"fills": self.fills[lo:nxt], "cursor": str(nxt) if nxt < len(self.fills) else ""}


def test_slim_fill_keeps_only_what_group_fills_reads():
    f = _raw_fill("a", T0)
    s = col.slim_fill(f)
    assert set(s) <= set(col.SLIM_KEYS) and "ticker" not in s and "fill_id" not in s
    assert col.group_fills([s]) == col.group_fills([f])


def test_paginate_fills_default_is_full_dicts_and_skip_slims_and_drops_done(monkeypatch):
    monkeypatch.setattr(col.time, "sleep", lambda s: None)
    fills = [_raw_fill(o, T0 + timedelta(minutes=i)) for i, o in enumerate("abcde")] + [{"order_id": None, "created_time": T0.isoformat()}]
    full, ok = col.paginate_fills(_PagedClient(fills), 0)
    assert ok and full == fills  # arm_orders_read.py still gets every field of every fill
    stats: dict = {}
    slim, ok = col.paginate_fills(_PagedClient(fills), 0, skip={"b", "d"}, stats=stats)
    assert ok and [f["order_id"] for f in slim] == ["a", "c", "e"] and stats["fills_seen"] == 6
    assert all(set(f) <= set(col.SLIM_KEYS) for f in slim)
    assert col.paginate_fills(_PagedClient(fills), 0, skip=set())[0] == [col.slim_fill(f) for f in fills if f["order_id"]]


def test_slim_path_gives_the_same_rows_as_the_full_path(tmp_path):
    now = T0 + timedelta(hours=2)
    cs = col.Candles([candle(T0 + timedelta(minutes=m), 0.5, 0.6) for m in range(0, 60)])
    fills = [_raw_fill(o, T0 + timedelta(minutes=i + 1), side=("yes" if i % 2 else "no"), n=1 + i) for i, o in enumerate("abcdefg")]
    fills += [_raw_fill("a", T0 + timedelta(minutes=9), n=3)]  # a second fill of one order: VWAP and first time must survive slimming
    orders = {o: {"ticker": "KXNFLGAME-26OCT21AAABBB-AAA", "arm": "treatment", "order_ts": None} for o in "abcdef"}  # g: not a shadow order
    done = {"c"}
    old = col.collect(orders, col.group_fills(fills), T0, now, done, lambda tk, a, b: cs, 50)
    slim, _ = col.paginate_fills(_PagedClient(list(fills), page=3), 0, skip=done)
    grouped = col.group_fills(slim)
    log = tmp_path / "log.jsonl"
    log.write_text("\n".join(
        [json.dumps({"event": "shadow_order", "ok": True, "order_id": o, "ticker": v["ticker"], "arm": v["arm"]}) for o, v in orders.items()]
        + [json.dumps({"event": "shadow_order", "ok": True, "order_id": "a", "ticker": "KXNFLGAME-26OCT21AAABBB-AAA", "arm": "control"}),  # duplicate id: last wins
           json.dumps({"event": "shadow_order", "ok": False, "order_id": "zz", "ticker": "x"}), "not json shadow_order", json.dumps({"event": "other"})]) + "\n")
    st: dict = {}
    kept = col.load_orders(log, wanted=set(grouped), stats=st)
    assert set(kept) == {"a", "b", "d", "e", "f"} and st["shadow_events"] == 7  # c is done, g is no shadow order, zz is not ok
    assert kept["a"]["arm"] == "control"  # last wins, as in the default path
    kept["a"]["arm"] = "treatment"  # `old` was built from the fixture orders; compare rows on the same order metadata
    assert col.collect(kept, grouped, T0, now, done, lambda tk, a, b: cs, 50) == old
    full = col.load_orders(log)
    assert set(full) == set(orders) and full["a"]["arm"] == "control"  # default path: every ok shadow order
