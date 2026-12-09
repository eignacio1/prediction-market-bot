"""W155.1 (GG-2073): demo liquidity read and the fill_cause venue fix. No network: a fake demo venue and a fake production venue."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import demo_liquidity_read as dl  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_cause as fc  # noqa: E402

D = datetime(2026, 12, 1, 18, 0, 0, tzinfo=timezone.utc).timestamp()
PROD_BOOK = {"yes_bid": 0.50, "yes_ask": 0.56, "own_touch_size": 30.0}   # production touch at submit


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def order(oid, dt, tk="KXA-T1", side="yes", py=0.50):
    return {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(D + dt), "arm": "FADE", "sport": "nba", "ticker": tk, "side": side,
            "entry_price": py if side == "yes" else 1 - py, "price_yes": py, "stake_usd": 10.0, "book_at_submit": PROD_BOOK}


def fill(oid, dt, tk="KXA-T1", taker=True, yes=0.46, n="20.00"):
    return {"order_id": oid, "created_time": iso(D + dt), "ticker": tk, "is_taker": taker, "yes_price_dollars": str(yes),
            "no_price_dollars": str(round(1 - yes, 4)), "count_fp": n}


def trade(dt, yes, n="20"):
    return {"created_time": iso(D + dt), "yes_price_dollars": str(yes), "no_price_dollars": str(round(1 - yes, 4)), "count_fp": n, "taker_side": "yes"}


def mk(tk, open_dt):
    return {"ticker": tk, "open_time": iso(D + open_dt), "close_time": iso(D + 3600)}


class Demo:
    def __init__(self, fills, tape, listing, books):
        self.fills, self.tape, self.listing, self.books, self.calls = fills, tape, listing, books, []

    def __call__(self, path, params=None, authenticated=True):
        self.calls.append((path, authenticated))
        if path == "/portfolio/fills":
            return True, {"fills": self.fills, "cursor": None}
        if path == "/markets/trades":
            return True, {"trades": self.tape.get(params["ticker"], [])}
        if path == "/markets":
            return True, {"markets": self.listing["open" if params.get("status") == "open" else "closed"], "cursor": None}
        if path.endswith("/orderbook"):
            b = self.books.get(path.split("/")[2])
            return (True, b) if b is not None else (False, {"error": "HTTP 404"})
        return False, {"error": "404"}


class Prod:
    def __init__(self, touch):
        self.touch, self.calls = touch, []

    def __call__(self, path, params=None, authenticated=False):
        self.calls.append((path, authenticated))
        tk = path.rsplit("/", 1)[-1]
        if tk in self.touch:
            b, a = self.touch[tk]
            return True, {"market": {"yes_bid_dollars": str(b), "yes_ask_dollars": str(a)}}
        return False, {"error": "404"}


def book(yes, no):
    return {"orderbook_fp": {"yes_dollars": [[str(p / 100), str(s)] for p, s in yes], "no_dollars": [[str(p / 100), str(s)] for p, s in no]}}


def write(tmp_path, rows):
    p = tmp_path / "o.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return p


def go(tmp_path, orders, fills, tape, listing, books, touch, **kw):
    demo, prod = Demo(fills, tape, listing, books), Prod(touch)
    res = dl.run(write(tmp_path, orders), demo, prod, "2026-12-01", "2026-12-01", "2026-12-01", "2026-12-01", seconds=60, **kw)
    return res, demo, prod


def test_crossing_price_improvement_and_distance_to_production_ask(tmp_path):
    orders = [order("a", 0), order("b", 5, tk="KXA-T2")]
    fills = [fill("a", 0.3, yes=0.46), fill("b", 5.4, tk="KXA-T2", taker=False, yes=0.50)]
    res, _, _ = go(tmp_path, orders, fills, {}, {"open": [], "closed": []}, {}, {})
    r = res["crossing"]["2026-12-01"]
    assert (r["orders"], r["at_prod_bid"], r["fills"], r["taker"], r["improved"]) == (2, 2, 2, 1, 1)
    assert sorted(r["impr_c"]) == [0, 4] and sorted(r["ask_minus_fill_c"]) == [6, 10]   # production ask 56 minus fill 46 / 50
    assert r["taker_bands"]["21-50"] == 1


def test_snapshot_cells_and_crossable_now(tmp_path):
    ever = [order("a", 0, tk="KXA-OLDT")]                       # we traded OLDT only
    listing = {"open": [mk("KXA-OLDT", -90000), mk("KXA-OLDN", -90000), mk("KXA-NEWN", 200000)], "closed": []}
    thin = book([(40, 3)], [(52, 2)])                           # demo yes bid 40, yes ask 48 -> at or below production's bid 50
    deep = book([(50, 90), (49, 80)], [(44, 70), (43, 60)])     # demo yes bid 50, yes ask 56 -> never below production's bid 50
    books = {"KXA-OLDT": thin, "KXA-OLDN": deep, "KXA-NEWN": deep}
    touch = {k: (0.50, 0.56) for k in books}
    res, demo, prod = go(tmp_path, ever, [], {}, listing, books, touch)
    s = res["snapshot"]
    assert s["traded_old"]["two_sided"] == 1 and s["traded_old"]["crossable_yes_now"] == 1
    assert s["never_old"]["crossable_yes_now"] == 0 and s["never_old"]["depth_yes3_med"] == 170.0
    assert s["never_new"]["listed"] == 1 and s["never_new"]["bid_size_med"] == 90.0
    assert all(auth is True for _, auth in demo.calls) and all(auth is False for _, auth in prod.calls)
    assert any(p.endswith("/orderbook") for p, _ in demo.calls) and all(p.startswith("/markets/") for p, _ in prod.calls)


def test_snapshot_failed_book_and_empty_side_are_counted(tmp_path):
    listing = {"open": [mk("KXA-X", -9), mk("KXA-Y", -9)], "closed": []}
    res, _, _ = go(tmp_path, [order("a", 0)], [], {}, listing, {"KXA-Y": book([(40, 3)], [])}, {})
    c = res["snapshot"]["never_new"] if res["snapshot"]["never_new"]["listed"] else res["snapshot"]["never_old"]
    assert c["books_read"] == 1 and c["one_sided_or_empty"] == 1 and res["demo_stats"]["book_failed"] == 1


def test_tape_our_share_and_untraded_group_use_demo_tape_only(tmp_path):
    orders = [order("a", 0), order("b", 5, tk="KXA-T2")]
    fills = [fill("a", 0.3, n="20.00"), fill("b", 5.4, tk="KXA-T2", n="10.00")]
    tape = {"KXA-T1": [trade(0.3, 0.46, "20")],                              # all prints are ours
            "KXA-T2": [trade(5.4, 0.50, "10"), trade(9, 0.52, "30")],       # a quarter of the contracts are ours
            "KXA-N1": [trade(7, 0.97, "5"), trade(8, 0.50, "5")]}           # never traded: one extreme-price print
    listing = {"open": [], "closed": [mk("KXA-T1", 0), mk("KXA-N1", 0)]}
    res, demo, _ = go(tmp_path, orders, fills, tape, listing, {}, {})
    t, n = res["tape_traded"], res["tape_never"]
    assert t["our_taker_share"]["n"] == 2 and t["our_taker_share"]["ge_0_9"] == 1 and abs(t["our_taker_share"]["median"] - 0.625) < 0.01
    assert n["tickers"] == 1 and n["days"]["2026-12-01"]["prints"] == 2 and n["days"]["2026-12-01"]["extreme_share"] == 0.5
    assert n["our_taker_share"] is None
    assert all(auth is True for _, auth in demo.calls)


def test_failed_tape_is_counted_not_guessed_and_budget_zero_skips(tmp_path):
    class Dead(Demo):
        def __call__(self, path, params=None, authenticated=True):
            return (False, {"error": "HTTP 404"}) if path == "/markets/trades" else super().__call__(path, params, authenticated)
    demo = Dead([fill("a", 0.3)], {}, {"open": [], "closed": []}, {})
    res = dl.run(write(tmp_path, [order("a", 0)]), demo, Prod({}), "2026-12-01", "2026-12-01", "2026-12-01", "2026-12-01", seconds=60)
    assert res["tape_traded"]["failed"] == 1 and res["demo_stats"]["failed"] >= 1
    res0 = dl.run(write(tmp_path, [order("a", 0)]), Demo([], {}, {"open": [], "closed": []}, {}), Prod({}), "2026-12-01", "2026-12-01",
                  "2026-12-01", "2026-12-01", seconds=0)
    assert res0["demo_stats"].get("skipped_budget", 0) >= 1


def test_render_bounded_and_labels(tmp_path):
    res, _, _ = go(tmp_path, [order("a", 0)], [fill("a", 0.3)], {"KXA-T1": [trade(0.3, 0.46)]}, {"open": [], "closed": []}, {}, {})
    out = dl.render(res)
    assert len(out) <= dl.MAX_OUT and "COUNTERFACTUAL" in out and "CROSSING" in out and "SNAPSHOT" in out and "TAPE" in out


def test_joins_no_settlement_outcome_or_pnl_field():
    src = Path(dl.__file__).read_text()
    body = src.split('"""', 2)[2]
    for word in ("/portfolio/settlements", "settled", "market_result", "revenue", "pnl", "markout", "outcome", "result"):
        assert word not in body, word


# ---- fill_cause venue fix (GG-2073)

def test_fill_cause_reads_the_demo_tape_authenticated():
    seen = []

    def get(path, params=None, authenticated=False):
        seen.append(authenticated)
        return True, {"trades": []}
    stats = {"trade_calls": 0, "trade_failed": 0}
    assert fc.fetch_trades(get, "T", 0, 10, stats) == [] and seen == [True] and fc.TAPE_VENUE == "demo"


def test_fill_cause_source_never_requests_the_unauthenticated_getter():
    code = [ln for ln in Path(fc.__file__).read_text().splitlines() if not ln.lstrip().startswith("#")]
    assert not any("authenticated=False" in ln and "authenticated=True" not in ln for ln in code)
