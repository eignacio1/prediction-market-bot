"""W157.3: E1 restated from demo records. No network: a fake demo venue and a fake (different) production quote."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import e1_restated_read as e1  # noqa: E402

T0 = datetime(2026, 12, 8, 12, 0, 0, tzinfo=timezone.utc).timestamp()


def iso(dt):
    return datetime.fromtimestamp(T0 + dt, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def vorder(oid, dt, tk, status, fill=0, taker=0):
    return {"order_id": oid, "created_time": iso(dt), "ticker": tk, "status": status, "fill_count_fp": f"{fill:.2f}",
            "taker_fill_count_fp": f"{taker:.2f}", "initial_count_fp": "10.00"}


def vfill(oid, dt, tk, taker, n=10, yes=0.55):
    return {"order_id": oid, "created_time": iso(dt), "ticker": tk, "is_taker": taker, "count_fp": f"{n:.2f}", "yes_price_dollars": str(yes)}


def log_row(oid, dt, tk, placement="rest_touch", leaf=None):
    r = {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(dt), "ticker": tk, "side": "yes", "price_yes": 0.56, "arm": "RIDE",
         "sport": "nfl", "placement": placement}
    if leaf:
        r.update(leaf_id=e1.elt.LEAF_ID, taker_book_yes_bid=0.50, taker_book_yes_ask=0.56, far_touch_paid=0.56)
    return r


class Venue:
    """orders / fills pages (2 per page to force the cursor), markets list, demo books, production quotes."""
    def __init__(self, orders, fills, books, markets):
        self.orders, self.fills, self.books, self.markets, self.calls = orders, fills, books, markets, []

    def __call__(self, path, params=None, authenticated=True):
        self.calls.append((path, authenticated))
        params = params or {}
        for p, key, rows in (("/portfolio/orders", "orders", self.orders), ("/portfolio/fills", "fills", self.fills)):
            if path == p:
                i = int(params.get("cursor") or 0)
                nxt = i + 2
                return True, {key: rows[i:nxt], "cursor": str(nxt) if nxt < len(rows) else ""}
        if path == "/markets":
            return True, {"markets": [{"ticker": t} for t in self.markets], "cursor": ""}
        if path.endswith("/orderbook"):
            tk = path.split("/")[2]
            return True, {"orderbook_fp": self.books[tk]} if tk in self.books else (False, "404")
        return False, "?"


def prod(path, params=None, authenticated=False):
    q = {"/markets/KXNFLSPREAD-A": {"yes_bid_dollars": "0.50", "yes_ask_dollars": "0.56"},
         "/markets/KXNFLSPREAD-B": {"yes_bid_dollars": "0.40", "yes_ask_dollars": "0.46"}}.get(path)
    return (True, {"market": q}) if q else (False, "404")


def build(tmp_path, books):
    log = tmp_path / "orders.jsonl"
    log.write_text("\n".join(json.dumps(r) for r in [log_row("o1", 0, "KXNFLSPREAD-A", "earned_leaf_taker", True),
                                                     log_row("o2", 5, "KXNBAGAME-X"), log_row("o3", 9, "KXNBAGAME-X")]) + "\n")
    orders = [vorder("o1", 0, "KXNFLSPREAD-A", "canceled"), vorder("o2", 5, "KXNBAGAME-X", "executed", 10, 10),
              vorder("o3", 9, "KXNBAGAME-X", "canceled"), vorder("p1", 12, "KXNBAGAME-X", "resting")]
    fills = [vfill("o2", 6, "KXNBAGAME-X", True), vfill("o2", 7, "KXNBAGAME-X", False, 4)]
    return log, Venue(orders, fills, books, ["KXNFLSPREAD-A", "KXNFLSPREAD-B"])


def test_counts_and_taker_share(tmp_path):
    log, demo = build(tmp_path, {})
    res = e1.run(log, demo, prod, "", 60, clock=lambda: 0.0, now=datetime(2026, 12, 9, tzinfo=timezone.utc))
    rows = {(r[0], r[1]): dict(zip(e1.PER_COLS, r)) for r in res["per_day_family"]}
    ml = rows[("2026-12-08", "moneyline")]
    assert (ml["placed"], ml["filled"], ml["cancelled"], ml["resting"]) == (3, 1, 1, 1)
    assert (ml["fill_rows"], ml["taker_rows"], ml["contracts"], ml["taker_contracts"], ml["local_placed"]) == (2, 1, 14, 10, 2)
    assert rows[("2026-12-08", "spread")]["cancelled"] == 1 and rows[("2026-12-08", "spread")]["local_placed"] == 1
    assert res["venue"]["orders"]["complete"] and res["venue"]["fills"]["complete"]
    assert res["venue"]["orders"]["pages"] == 2


def test_every_get_is_authenticated_demo_except_the_named_production_getter(tmp_path):
    log, demo = build(tmp_path, {})
    e1.run(log, demo, prod, "", 60, clock=lambda: 0.0)
    assert demo.calls and all(a for _p, a in demo.calls)


def test_no_size_at_taker_price_answers_cannot_fill(tmp_path):
    # A: YES pays 56c needs NO bids >= 44 (has 30); NO pays 50c needs YES bids >= 50 (has 40). B: YES pays 46 needs NO >= 54 (20); NO pays 60 needs YES >= 40 (30).
    books = {"KXNFLSPREAD-A": {"yes_dollars": [["0.40", "40"]], "no_dollars": [["0.30", "25"]]},
             "KXNFLSPREAD-B": {"yes_dollars": [["0.30", "9"]], "no_dollars": [["0.20", "5"]]}}
    log, demo = build(tmp_path, books)
    res = e1.run(log, demo, prod, "", 60, clock=lambda: 0.0)
    sup = res["earned_leaf"]["nfl_spread_superset_now"]
    assert sup["with_production_quote"] == 2 and sup.get("any_taker_has_size", 0) == 0
    assert "cannot fill now" in e1.answer(res)
    assert res["earned_leaf"]["demo_book_now_for_its_tickers"][0]["through_size_now"] == 0


def test_size_through_the_limit_is_counted(tmp_path):
    # NO bid at 45c >= 44c: a YES buy at 56c meets a YES ask at 55c. Book B: YES bid 60c >= 100-54(no pays)=46 -> a NO buy at 60c meets it.
    books = {"KXNFLSPREAD-A": {"yes_dollars": [["0.50", "40"]], "no_dollars": [["0.45", "7"], ["0.30", "9"]]},
             "KXNFLSPREAD-B": {"yes_dollars": [["0.20", "5"]], "no_dollars": [["0.20", "5"]]}}
    log, demo = build(tmp_path, books)
    res = e1.run(log, demo, prod, "", 60, clock=lambda: 0.0)
    sup = res["earned_leaf"]["nfl_spread_superset_now"]
    assert sup["any_taker_has_size"] == 1 and sup["examples"][0]["yes_through"] == 7
    assert "can fill on those tickers only" in e1.answer(res)


def test_through_size_geometry():
    yes, no = [(50, 10.0), (48, 5.0)], [(45, 7.0), (30, 9.0)]
    assert e1.through_size("yes", 56, yes, no) == 7.0      # NO bids >= 44
    assert e1.through_size("yes", 55, yes, no) == 7.0      # >= 45
    assert e1.through_size("yes", 54, yes, no) == 0.0      # >= 46
    assert e1.through_size("no", 52, yes, no) == 15.0      # YES bids >= 48: both levels
    assert e1.through_size("no", 51, yes, no) == 10.0 and e1.through_size("no", 50, yes, no) == 10.0
    assert e1.through_size("no", 49, yes, no) == 0.0


def test_render_and_json_round_trip(tmp_path):
    log, demo = build(tmp_path, {})
    res = e1.run(log, demo, prod, "", 60, clock=lambda: 0.0)
    text = e1.render(res)
    assert "UNMEASURED" in text and len(text) < 55_000
    f = tmp_path / "result.md"
    f.write_text("header\n```\n" + text + "\n```\n")
    assert e1.from_result(f)["schema"] == e1.SCHEMA
