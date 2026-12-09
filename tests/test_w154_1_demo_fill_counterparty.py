"""W154.1: demo fill counterparty read. No network: fake demo and production venues with DIFFERENT tapes."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import demo_fill_counterparty_read as dfc  # noqa: E402

D = datetime(2026, 12, 1, 18, 0, 0, tzinfo=timezone.utc).timestamp()
BOOK = {"yes_bid": 0.50, "yes_ask": 0.54, "own_touch_size": 30.0}


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def order(oid, dt, side="yes", py=0.50, tk="T-A"):
    return {"event": "arm_order", "ok": True, "order_id": oid, "ts": iso(D + dt), "arm": "FADE", "sport": "nba", "ticker": tk, "side": side,
            "entry_price": py if side == "yes" else 1 - py, "price_yes": py, "stake_usd": 10.0, "book_at_submit": BOOK}


def fill(oid, dt, tk="T-A", side="yes", taker=False, yes=0.50):
    return {"order_id": oid, "created_time": iso(D + dt), "ticker": tk, "side": side, "action": "buy", "is_taker": taker,
            "yes_price_dollars": str(yes), "no_price_dollars": str(round(1 - yes, 4)), "count_fp": "20.00"}


def trade(dt, yes, taker_side="no", n="20"):
    return {"created_time": iso(D + dt), "yes_price_dollars": str(yes), "no_price_dollars": str(round(1 - yes, 4)), "count_fp": n,
            "taker_side": taker_side}


class Demo:
    def __init__(self, fills, tape):
        self.fills, self.tape, self.calls = fills, tape, []

    def __call__(self, path, params=None, authenticated=True):
        self.calls.append((path, authenticated))
        if path == "/portfolio/fills":
            i = int((params or {}).get("cursor") or 0)
            nxt = str(i + 2) if i + 2 < len(self.fills) else None
            return True, {"fills": self.fills[i:i + 2], "cursor": nxt}
        if path == "/markets/trades":
            return True, {"trades": self.tape.get(params["ticker"], [])}
        return False, {"error": "404"}


class Prod:
    def __init__(self, tape, known=("T-A",)):
        self.tape, self.known, self.calls = tape, known, []

    def __call__(self, path, params=None, authenticated=False):
        self.calls.append((path, authenticated))
        if path == "/markets/trades":
            return True, {"trades": self.tape.get(params["ticker"], [])}
        tk = path.rsplit("/", 1)[-1]
        return (True, {"market": {}}) if tk in self.known else (False, {"error": "404"})


def write(tmp_path, rows):
    p = tmp_path / "o.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return p


def go(tmp_path, orders, fills, demo_tape, prod_tape=None, **kw):
    demo, prod = Demo(fills, demo_tape), Prod(prod_tape or {})
    res = dfc.run(write(tmp_path, orders), demo, prod, "2026-12-01", "2026-12-01", seconds=60, **kw)
    return res, demo, prod


def test_taker_share_fast_fills_and_other_account(tmp_path):
    orders = [order("a", 0), order("b", 10, tk="T-B"), order("c", 20, tk="T-C")]
    fills = [fill("a", 0.4), fill("b", 10.5, tk="T-B", taker=True), fill("zz", 11, tk="T-B", side="no")]
    res, _, _ = go(tmp_path, orders, fills, {})
    r = res["fills"]["2026-12-01"]
    assert (r["orders"], r["fills"], r["taker"], r["maker"], r["fast"]) == (3, 2, 1, 1, 2)
    assert r["other_on_our_tickers"] == 1
    assert res["fills_pull"]["n_other_total"] == 1 and res["fills_pull"]["complete"] is True


def test_self_cross_by_opposite_order_within_two_seconds(tmp_path):
    # a: YES buy at 50c fills at +0.4 s; x: our NO buy at 50c (own 50 + 50 >= 100 crosses) submitted +1 s -> own cross
    orders = [order("a", 0), order("x", 1, side="no", py=0.50), order("far", 30, side="no", py=0.50)]
    fills = [fill("a", 0.4)]
    res, _, _ = go(tmp_path, orders, fills, {"T-A": []})
    w = res["window"]["2026-12-01"]
    assert w["self_cross_submit"] == 1 and res["patterns"]["own_cross"] == 1
    # a non-crossing opposite order (NO at 40c: 50 + 40 < 100) is not a self-cross
    orders2 = [order("a", 0), order("x", 1, side="no", py=0.60)]  # NO own price = 0.40
    res2, _, _ = go(tmp_path, orders2, fills, {"T-A": []})
    assert res2["window"]["2026-12-01"]["self_cross_submit"] == 0 and res2["patterns"]["no_print_at_price"] == 1


def test_paired_own_fill_is_own_cross(tmp_path):
    orders = [order("a", 0), order("x", -30, side="no", py=0.50)]  # x rested earlier, not submitted within 2 s
    fills = [fill("a", 0.4), fill("x", 0.5, side="no")]
    res, _, _ = go(tmp_path, orders, fills, {"T-A": []})
    w = res["window"]["2026-12-01"]
    assert w["paired_own_fill"] == 2 and w["self_live_cross"] == 2 and res["patterns"]["own_cross"] == 2


def test_external_print_and_taker_side_consistency(tmp_path):
    orders = [order("a", 0), order("b", 10, tk="T-B")]
    fills = [fill("a", 0.4), fill("b", 10.5, tk="T-B", taker=True)]
    tape = {"T-A": [trade(0.5, 0.50, taker_side="no")],       # maker buy YES: counterparty took the NO side -> consistent
            "T-B": [trade(10.5, 0.50, taker_side="no")]}      # we were taker buying YES: taker_side should be yes -> inconsistent
    res, _, _ = go(tmp_path, orders, fills, tape)
    w = res["window"]["2026-12-01"]
    assert w["print_at_price"] == 2 and w["taker_ok"] == 1 and w["taker_bad"] == 1
    assert res["patterns"]["external_print"] == 2


def test_demo_and_production_are_never_mixed(tmp_path):
    orders = [order("a", 0)]
    demo_tape = {"T-A": []}                                   # demo: no prints at all
    prod_tape = {"T-A": [trade(5, 0.47)]}                     # production: a print in the same minute, 3c under our touch
    res, demo, prod = go(tmp_path, orders, [], demo_tape, prod_tape, flow_per_day=5, prod_per_day=5)
    f = res["flow"]["2026-12-01"]
    assert f["prints"] == 0 and f["orders_with_print"] == 0          # flow reads the DEMO tape, not production's
    p = res["prod"]["2026-12-01"]
    assert p["ticker_on_prod"] == 1 and p["print_in_minute"] == 1 and p["gap_median_c"] == 3
    assert all(auth is True for _, auth in demo.calls)               # every demo call is authenticated (demo base URL)
    assert all(auth is False for _, auth in prod.calls)              # every production call is unauthenticated (production)


def test_getters_pick_the_host_by_the_authenticated_flag(monkeypatch):
    seen = []

    class Client:
        def _get(self, path, params=None, authenticated=False):
            seen.append(authenticated)
            return True, {}

    class AOR:
        @staticmethod
        def demo_client():
            return Client(), ""
    monkeypatch.setitem(sys.modules, "arm_orders_read", AOR)
    dget, pget, why = dfc.make_getters()
    dget("/markets/trades", {}, authenticated=False)   # even a caller passing False reaches the demo host
    pget("/markets/trades", {}, authenticated=True)    # even a caller passing True reaches production
    assert seen == [True, False] and why == ""


def test_flow_share_per_day_and_through_counts(tmp_path):
    orders = [order("a", 0), order("b", 100, tk="T-B"), order("c", 200, tk="T-C")]
    tape = {"T-A": [trade(10, 0.50)], "T-B": [trade(110, 0.49)], "T-C": [trade(500, 0.40)]}  # C's print is after its 60 s life
    res, _, _ = go(tmp_path, orders, [fill("a", 10)], tape, flow_per_day=10)
    f = res["flow"]["2026-12-01"]
    assert f["orders"] == 3 and f["orders_with_print"] == 2 and f["filled"] == 1 and f["filled_with_print"] == 1


def test_failed_tape_is_counted_not_guessed(tmp_path):
    class Dead(Demo):
        def __call__(self, path, params=None, authenticated=True):
            if path == "/markets/trades":
                return False, {"error": "HTTP 404"}
            return super().__call__(path, params, authenticated)
    demo = Dead([fill("a", 0.4)], {})
    res = dfc.run(write(tmp_path, [order("a", 0)]), demo, Prod({}), "2026-12-01", "2026-12-01", seconds=60)
    assert res["window"]["2026-12-01"]["no_tape"] == 1 and res["patterns"]["no_tape"] == 1
    assert res["demo_stats"]["failed"] >= 1


def test_budget_zero_skips_and_says_so(tmp_path):
    demo, prod = Demo([fill("a", 0.4)], {"T-A": []}), Prod({})
    res = dfc.run(write(tmp_path, [order("a", 0)]), demo, prod, "2026-12-01", "2026-12-01", seconds=0)
    assert res["demo_stats"].get("skipped_budget", 0) >= 1 or res["window"]["2026-12-01"]["no_tape"] == 1


def test_render_is_bounded_and_labels_production(tmp_path):
    res, _, _ = go(tmp_path, [order("a", 0)], [fill("a", 0.4)], {"T-A": [trade(0.5, 0.5)]})
    out = dfc.render(res)
    assert len(out) <= dfc.MAX_OUT and "COUNTERFACTUAL" in out and "FLOW" in out and "WINDOW" in out


def test_joins_no_settlement_outcome_or_pnl_field():
    src = Path(dfc.__file__).read_text()
    body = src.split('"""', 2)[2]  # after the docstring, which names what it never does
    for word in ("/portfolio/settlements", "settled", "market_result", "revenue", "pnl", "markout", "won", "outcome"):
        assert word not in body, word
