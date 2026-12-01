"""W134.3: D6 layer 7 reads the complete fill join, not per-order GETs. No network: a fake venue serves paged fills.

Regression for the 18 -> 17 drop (NBA_TEAM_TOTAL|T2 lost layer 7 between the 11-26 and 11-29 reads): the per-order lookup answered
"unretrievable" for the cell's orders, the join still resolves them."""
import json
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import d6_read  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.decision_trees import coverage  # noqa: E402

E = fj.EPOCH
T0 = E + timedelta(hours=10)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Venue:
    def __init__(self, fills, page=2):
        self.fills, self.page, self.paths = fills, page, []

    def get(self, path, params=None, authenticated=False):
        self.paths.append(path)
        if path != "/portfolio/fills":
            return False, {"error": "order lookups are unavailable"}   # the per-order path every old read depended on
        i = int((params or {}).get("cursor") or 0)
        nxt = str(i + self.page) if i + self.page < len(self.fills) else None
        return True, {"fills": self.fills[i:i + self.page], "cursor": nxt}


def _cell():
    base = coverage.d6_layers(orders=[], fills_for=None)
    return next(c for c in base if c["n_layers"] >= 1)


def _log(tmp_path, cell, oids):
    rows = [{"event": "arm_order", "ok": True, "order_id": o, "ts": iso(T0 + timedelta(minutes=i)), "market_type": cell["market_type"],
             "band": cell["band"], "side": "yes", "ticker": "KXNBAGAME-26NOV20AAABBB-AAA", "entry_price": 0.5, "price_yes": 0.5,
             "stake_usd": 10.0, "arm": "RIDE", "sport": "nba", "size_for": {"arm": "RIDE"}} for i, o in enumerate(oids)]
    p = tmp_path / "orders.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return p, rows


def test_join_gives_layer7_when_per_order_gets_fail(tmp_path):
    cell = _cell()
    p, rows = _log(tmp_path, cell, ["a", "b"])
    # the venue's oldest fill is before our orders: an order with no fill row is a MEASURED no-fill
    fills = [{"order_id": "other", "created_time": iso(T0 - timedelta(days=3)), "yes_price_dollars": "0.5", "no_price_dollars": "0.5",
              "count_fp": "1", "is_taker": False}]
    v = Venue(fills)
    fills_for, info = d6_read.join_fills_for(p, v.get)
    assert info["source"] == "fill_join" and info["orders_joined"] == 2 and info["fills_complete"]
    assert fills_for("a", None) is not None and fills_for("a", None)["fills"] == 0.0
    assert set(v.paths) == {"/portfolio/fills"}                 # no per-order GET, no market GET
    cells = coverage.d6_layers(orders=rows, fills_for=fills_for)
    got = next(c for c in cells if (c["market_type"], c["band"]) == (cell["market_type"], cell["band"]))
    assert got["layers"][6] and got["layers"][5]
    # the old path on the same venue: every GET fails -> layer 7 absent (the drop)
    old = coverage.d6_layers(orders=rows, fills_for=lambda oid, tk: {"status": "unretrievable"})
    assert not next(c for c in old if (c["market_type"], c["band"]) == (cell["market_type"], cell["band"]))["layers"][6]


def test_join_never_guesses_a_no_fill_for_an_order_before_the_horizon(tmp_path):
    cell = _cell()
    p, rows = _log(tmp_path, cell, ["old"])
    fills = [{"order_id": "other", "created_time": iso(T0 + timedelta(days=1)), "yes_price_dollars": "0.5", "no_price_dollars": "0.5",
              "count_fp": "1", "is_taker": False}]    # venue's oldest fill is AFTER our order: unresolvable, not unfilled
    fills_for, info = d6_read.join_fills_for(p, Venue(fills).get)
    assert info["unresolved"] == 1 and fills_for("old", None) is None
    got = next(c for c in coverage.d6_layers(orders=rows, fills_for=fills_for)
               if (c["market_type"], c["band"]) == (cell["market_type"], cell["band"]))
    assert not got["layers"][6]


def test_filled_order_counts(tmp_path):
    cell = _cell()
    p, rows = _log(tmp_path, cell, ["f"])
    fills = [{"order_id": "f", "created_time": iso(T0 + timedelta(minutes=5)), "yes_price_dollars": "0.5", "no_price_dollars": "0.5",
              "count_fp": "20", "is_taker": False}]
    fills_for, _ = d6_read.join_fills_for(p, Venue(fills).get)
    assert fills_for("f", None)["fills"] == 20.0
