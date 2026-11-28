"""W131.3 / B-136: the complete fill join. No network: a fake venue serves paged fills / settlements."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fill_join_read as fjr  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402

E = fj.EPOCH
T0 = E + timedelta(hours=10)
NOW = T0 + timedelta(days=2)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def order(oid, tk="KXNBAGAME-26NOV20AAABBB-AAA", side="yes", arm="FADE", sport="nba", dt=0, stake=10.0, py=0.5):
    return {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(T0 + timedelta(minutes=dt)), "arm": arm, "sport": sport,
            "ticker": tk, "side": side, "entry_price": py if side == "yes" else 1 - py, "price_yes": py, "stake_usd": stake}


class Venue:
    def __init__(self, fills, setts, markets=None, page=2):
        self.fills, self.setts, self.markets, self.page, self.gets = fills, setts, markets or {}, page, []

    def get(self, path, params=None, authenticated=False):
        self.gets.append(path)
        if path in ("/portfolio/fills", "/portfolio/settlements"):
            key = path.split("/")[-1]
            data = self.fills if key == "fills" else self.setts
            i = int((params or {}).get("cursor") or 0)
            chunk = data[i:i + self.page]
            nxt = str(i + self.page) if i + self.page < len(data) else None
            return True, {key: chunk, "cursor": nxt}
        tk = path.rsplit("/", 1)[-1]
        return (True, {"market": self.markets[tk]}) if tk in self.markets else (False, {"error": "404"})


def fill(oid, price, n, t, taker=False, no_price=None):
    return {"order_id": oid, "created_time": iso(t), "yes_price_dollars": str(price), "no_price_dollars": str(round(1 - price, 4)),
            "count_fp": str(n), "is_taker": taker, "ticker": "x"}


def test_ordered_contracts_follows_client_rule():
    assert fj.ordered_contracts(order("a", stake=10.0, py=0.5)) == 20
    assert fj.ordered_contracts(order("a", side="no", stake=10.0, py=0.8)) == 50      # own price 0.20
    assert fj.ordered_contracts({"side": "yes"}) is None


def test_load_placed_streams_and_skips_pre_epoch(tmp_path):
    p = tmp_path / "o.jsonl"
    rows = [order("a"), {**order("b"), "ts": iso(E - timedelta(days=1))}, {**order("c"), "ok": False}, {"event": "arm_skip"}]
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    orders, meta = fj.load_placed(p)
    assert [o["order_id"] for o in orders] == ["a"] and meta == {"placed_total": 2, "placed_pre_epoch": 1}
    assert orders[0]["ordered"] == 20 and "stake_usd" in orders[0]


def test_paging_walks_to_the_end_and_tracks_horizon():
    fills = [fill(f"o{i}", 0.5, 1, T0 + timedelta(minutes=i)) for i in range(5)] + [fill("other", 0.5, 1, T0 - timedelta(hours=3))]
    v = Venue(fills, [])
    r = fj.pull_fills(v.get, {"o0", "o4"}, sleep=0)
    assert r["n_total"] == 6 and r["pages"] == 3 and r["complete"] and {f["order_id"] for f in r["fills"]} == {"o0", "o4"}
    assert r["oldest"] == T0 - timedelta(hours=3)          # the horizon counts every fill, not just ours


def test_full_partial_unfilled_and_unresolved_and_pnl_after_fees():
    tk = "KXNBAGAME-26NOV20AAABBB-AAA"
    orders = [
        {**order("full", dt=1), "ordered": 20}, {**order("part", dt=2), "ordered": 20}, {**order("none", dt=3), "ordered": 20},
        {**order("old", dt=-600), "ordered": 20},       # placed before the oldest fill the venue returns -> unresolved
        {**order("nf_no", side="no", dt=4), "ordered": 20}]
    fills = [fill("full", 0.5, 20, T0 + timedelta(minutes=2)), fill("part", 0.5, 5, T0 + timedelta(minutes=3), taker=True),
             fill("zzz", 0.5, 1, T0 - timedelta(minutes=1))]   # someone else's fill sets the horizon at T0-1min
    v = Venue(fills, [{"ticker": tk, "market_result": "yes"}])
    res = fj.run(orders, v.get, NOW)
    by = {r["order_id"]: r for r in res["records"]}
    assert by["full"]["filled"] is True and by["part"]["filled"] is True
    assert by["none"]["filled"] is False and by["old"]["filled"] is None and by["old"]["unresolved"]
    assert res["horizon"]["orders_before_fill_horizon"] == 1
    a = res["all"]
    assert (a["placed"], a["unresolved"], a["filled"], a["filled_full"], a["filled_partial"]) == (5, 1, 2, 1, 1)
    assert a["fill_rate"] == round(2 / 4, 4) and a["fill_rate_n"] == 4          # unresolved is out of the denominator
    assert a["E2_before_fees"] == 0.5 and a["E2_after_fees"] < a["E2_before_fees"]   # YES won at 0.50, fees cost something
    assert a["E3_win_fills"] == 1.0 and a["E3_n_fills"] == 2
    assert a["E3_win_nonfills"] == 0.5 and a["E3_n_nonfills"] == 2          # 'none' (yes) would have won, 'nf_no' would have lost
    book = {(b["side"]): b for b in res["books"]}
    assert set(book) == {"yes", "no"} and book["no"]["filled"] == 0


def test_incomplete_fills_pull_marks_no_fill_orders_unresolved_not_unfilled():
    def get(path, params=None, authenticated=False):
        return False, {"error": "boom"}
    orders = [{**order("a"), "ordered": 20}]
    res = fj.run(orders, get, NOW)
    assert res["horizon"]["fills_complete"] is False and res["all"]["unresolved"] == 1 and res["all"]["fill_rate"] is None


def test_market_fallback_get_for_ticker_without_settlement():
    tk = "KXNBAGAME-26NOV20AAABBB-AAA"
    v = Venue([fill("zzz", 0.5, 1, T0 - timedelta(hours=1))], [], markets={tk: {"result": "no", "status": "finalized"}})
    res = fj.run([{**order("a"), "ordered": 20}], v.get, NOW)
    assert res["records"][0]["won"] is False and res["market_lookups"]["market_gets"] == 1


def test_fills_for_from_answers_without_network_and_none_for_unresolved():
    recs = [{"order_id": "a", "filled": True, "contracts": 3.0}, {"order_id": "b", "filled": False, "contracts": 0.0},
            {"order_id": "c", "filled": None, "contracts": 0.0}]
    ff = fj.fills_for_from(recs)
    assert ff("a", "t")["fills"] == 3.0 and ff("b", "t")["fills"] == 0.0 and ff("c", "t") is None


def test_render_names_oldest_fill_and_unresolved(tmp_path):
    tk = "KXNBAGAME-26NOV20AAABBB-AAA"
    log = tmp_path / "o.jsonl"
    log.write_text(json.dumps(order("a")) + "\n")

    class C:
        _get = Venue([fill("a", 0.5, 20, T0 + timedelta(minutes=1))], [{"ticker": tk, "market_result": "yes"}]).get
    res = fjr.compute(log, C())
    txt = fjr.render(res)
    assert "OLDEST FILL RETURNED" in txt and "unresolvable" in txt and "NBA/moneyline/FADE/yes" in txt
    assert "records" not in res and len(txt.encode()) < 20_000


def test_task_is_registered_and_read_only():
    import box_tasks as bt
    assert bt.TASKS["fill_join_read"].endswith("scripts/fill_join_read.py")
