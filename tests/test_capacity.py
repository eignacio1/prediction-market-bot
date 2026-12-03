"""W121.3: capacity_read (box, read-only) and capacity_ceiling (offline)."""
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


cr, cc = _load("capacity_read"), _load("capacity_ceiling")


def _order(ts, tk, side, arm, bid_sz, ask_sz, h=3.0, entry=0.5, **kw):
    own = bid_sz if side == "yes" else ask_sz
    return {"event": "arm_order", "ok": True, "ts": ts, "ticker": tk, "side": side, "arm": arm, "sport": "NBA",
            "market_type": "SPREAD", "band": "T1", "stake_usd": 5.0, "entry_price": entry, "hours_to_start": h,
            "book_at_submit": {"yes_bid_size": bid_sz, "yes_ask_size": ask_sz, "own_touch_size": own, "spread": 0.02}, **kw}


def test_cross_is_the_opposite_touch():
    assert cr.order_sizes(_order("2026-11-10T00:00:00Z", "A", "yes", "RIDE", 100, 40))["cross"] == 40
    assert cr.order_sizes(_order("2026-11-10T00:00:00Z", "A", "no", "RIDE", 100, 40))["cross"] == 100
    assert cr.order_sizes(_order("2026-11-10T00:00:00Z", "A", "no", "RIDE", 100, 40))["own"] == 40


def test_orders_table_epoch_and_opportunities():
    rows = [_order("2026-11-10T00:00:00Z", "A", "yes", "RIDE", 100, 40),
            _order("2026-11-10T01:00:00Z", "A", "yes", "RIDE", 100, 60),   # same market-day-side: one opportunity
            _order("2026-11-11T01:00:00Z", "B", "yes", "RIDE", 100, 80),
            _order("2026-11-01T01:00:00Z", "C", "yes", "RIDE", 1, 1),      # pre-epoch: dropped
            {"event": "arm_skip", "reason": "demo_book_day_cap", "ts": "2026-11-11T02:00:00Z", "ticker": "D", "arm": "RIDE",
             "sport": "NBA", "market_type": "SPREAD", "band": "T1", "side": "yes"},
            {"event": "arm_skip", "reason": "no_bet", "ts": "2026-11-11T02:00:00Z", "ticker": "E", "arm": "RIDE",
             "sport": "NBA", "market_type": "SPREAD", "band": "T1"}]
    t = cr.orders_table(rows)
    c = t["cells"][0]
    assert c["n_orders"] == 3 and c["cross_touch_contracts"]["median"] == 60
    assert c["opportunities"] == 3 and c["days_sport_logged"] == 2 and c["opportunities_per_day"] == 1.5
    assert c["by_hours_to_start"]["2-6h"]["cross"]["n"] == 3


def test_ladder_depth_within_ticks():
    book = {"yes": [[50, 10], [49, 5]], "no": [[48, 7], [47, 3], [45, 9], [40, 100]]}
    d = cr.ladder_depth(book, "yes")  # buying YES lifts the ask = NO bids, best 48
    assert d == {"within_0": 7, "within_1": 10, "within_2": 10, "within_3": 19}
    assert cr.ladder_depth({"yes": [], "no": []}, "yes") is None


def test_ceiling_math_and_caps():
    cap = {"as_of_utc": "x", "orders": {"cells": [
        {"cell": "NBA|S|T1|FADE", "sport": "NBA", "market_type": "S", "band": "T1", "arm": "FADE", "n_orders": 50,
         "cross_touch_contracts": {"n": 50, "p25": 20, "median": 100, "p75": 200}, "entry_price": {"median": 0.5},
         "opportunities_per_day": 10.0},
        {"cell": "NBA|S|T1|MODEL_FADE", "sport": "NBA", "market_type": "S", "band": "T1", "arm": "MODEL_FADE", "n_orders": 9,
         "cross_touch_contracts": {"n": 9, "p25": 1, "median": 2, "p75": 3}, "entry_price": {"median": 0.5},
         "opportunities_per_day": 1.0}]}}
    r1k = cc.ceiling_rows(cap, 1000)[0]   # wants $10 = 20 contracts, depth 100 -> 20; 10 opps/day
    assert r1k["contracts_per_day"] == 200 and r1k["usd_per_day"] == round(200 * 0.166, 2)
    assert r1k["interval_spans_zero"] is True and r1k["usd_per_day_low"] < 0
    r100k = cc.ceiling_rows(cap, 100000)[0]  # wants 2000 contracts; depth 100; event cap $25 = 50 -> 50
    assert r100k["contracts_per_day"] == 500
    assert cc.ceiling_rows(cap, 1000)[1]["usd_per_day"] is None  # no net estimate for MODEL_FADE
    out = cc.build(cap)
    assert set(out["bankrolls"]) == {"1000", "10000", "100000"}
    assert out["bankrolls"]["1000"]["top10"][0]["cell"] == "NBA|S|T1|FADE"


def test_task_is_allowlisted():
    bt = _load("box_tasks")
    assert bt.TASKS["capacity_read"].endswith("scripts/capacity_read.py")


# ---- W137.6: net per filled contract, fill rate, ceiling from fills -------------------------------------------------
def _rec(oid, arm, sport, tk, won, price=0.4, contracts=10.0, fee=0.01, filled=True, series="KXNBASPREAD"):
    return {"order_id": oid, "arm": arm, "sport": sport, "ticker": tk, "series": series, "filled": filled,
            "contracts": contracts if filled else 0.0, "won": won if filled else None, "price": price, "fee_per_contract": fee,
            "placement": "rest_touch", "hours": 3.0}


def test_game_key_is_shared_across_series():
    assert cr.game_key("KXNBASPREAD-26NOV28LALDEN-LAL5") == cr.game_key("KXNBATOTAL-26NOV28LALDEN-220") == "26NOV28LALDEN"


def test_fills_net_is_contract_weighted_after_fee_and_counts_games():
    recs = [_rec("1", "FADE", "NBA", "S-G1-A", True, contracts=30),           # +1 - .4 - .01 = +.59, 30 contracts
            _rec("2", "FADE", "NBA", "S-G2-A", False, contracts=10),          # -.4 - .01 = -.41, 10 contracts
            _rec("3", "FADE", "NBA", "S-G3-A", None, filled=False)]           # placed, not filled: in the rate, not the net
    b = cr.fills_table(recs)["arm_sport"]["FADE|NBA"]
    assert b["filled"] == 2 and b["placed"] == 3 and b["n_games"] == 2
    assert b["fill_rate"] == round(2 / 3, 4)
    assert b["net"] == round((30 * .59 + 10 * -.41) / 40, 4)
    assert b["contracts"] == 40.0


def test_unknown_fill_status_is_left_out_of_the_rate():
    recs = [_rec("1", "RIDE", "NBA", "S-G1-A", True), {**_rec("2", "RIDE", "NBA", "S-G2-A", None, filled=False), "filled": None}]
    b = cr.fills_table(recs)["arm_sport"]["RIDE|NBA"]
    assert b["fill_status_known"] == 1 and b["fill_rate"] == 1.0


def test_cell_is_not_judged_below_its_preregistered_games():
    recs = [_rec(str(i), "FADE", "NBA", f"S-G{i}-A", i % 2 == 0) for i in range(5)]
    t = cr.fills_table(recs, {str(i): {"market_type": "SPREAD", "band": "T3"} for i in range(5)})
    c = t["cells"]["NBA|SPREAD|T3|FADE"]
    assert c["judged"] is False and c["judged_n_required_games"] == 150 and t["cells_judged"] == 0
    assert c["n_games"] == 5


def test_ceiling_uses_filled_net_and_measured_fill_rate_when_fills_present():
    cell = {"cell": "NBA|S|T1|FADE", "sport": "NBA", "market_type": "S", "band": "T1", "arm": "FADE", "n_orders": 50,
            "cross_touch_contracts": {"n": 50, "p25": 20, "median": 100, "p75": 200}, "entry_price": {"median": 0.5},
            "opportunities_per_day": 10.0}
    cap = {"as_of_utc": "x", "orders": {"cells": [cell]},
           "fills": {"cells_judged": 0, "cells_total": 1, "cells": {},
                     "arm_sport": {"FADE|NBA": {"net": 0.1, "lo": -0.05, "hi": 0.25, "fill_rate": 0.1, "n_fills": 40, "n_games": 12}}}}
    r = cc.ceiling_rows(cap, 1000)[0]      # 20 contracts wanted, 10 opps/day x 0.1 fill rate -> 20 contracts/day
    assert r["contracts_per_day"] == 20 and r["usd_per_day"] == 2.0
    assert r["usd_per_day_low"] == -1.0 and r["usd_per_day_high"] == 5.0 and r["interval_spans_zero"] is True
    assert r["n_fills"] == 40 and r["n_games"] == 12
    assert cc.ceiling_rows({**cap, "fills": {**cap["fills"], "arm_sport": {}}}, 1000)[0]["usd_per_day"] is None


def test_capacity_read_main_no_fills_flag(tmp_path, capsys):
    o = tmp_path / "orders.jsonl"
    o.write_text(json.dumps(_order("2026-11-10T00:00:00Z", "A", "yes", "RIDE", 100, 40)) + "\n")
    assert cr.main(["--orders", str(o), "--depth-glob", str(tmp_path / "none_*.jsonl"), "--no-fills"]) == 0
    assert json.loads(capsys.readouterr().out)["fills"] == {"skipped": True}
