#!/usr/bin/env python3
"""W167.1 replay (box key engine_orders_replay_read): re-route logged board challenger rows and count what the engine
order stream would have placed. COUNTS ONLY: reads the challenger ledger and the order logs, never a settlement or any
outcome field.

Each priced row is re-routed with hours-to-tip = draws.inputs_stamp.tip_utc - row ts (the fixed horizon), on the price the
runner routed (engine_route_basis). Gates applied are engine_arm_orders.offline_gate, decision time = row ts, every family
enabled. NOT replayed (they need the venue at order time): demo host, kill switch, listing, cash, demo book / mid gap.

  PYTHONPATH=src:. python3 scripts/engine_orders_replay.py [--ledger-dir DIR] [--since 2026-12-14]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.decision_trees import engine_arm_orders as eao  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm  # noqa: E402
from prediction_market_bot.decision_trees import ride  # noqa: E402
from prediction_market_bot.decision_trees.router import Evidence, route, route_record  # noqa: E402
from prediction_market_bot.decision_trees.shadow_route import tier_for_hours  # noqa: E402
from prediction_market_bot.io_jsonl import iter_ledger_lines, ledger_files  # noqa: E402
from prediction_market_bot.pregame_shadow.bands import band_for_horizon  # noqa: E402

PRICE_BY_BASIS = {"anchored": "anchored_p", "raw_engine": "engine_p", "prop_shape": "prop_shape_p"}


def reroute(row: dict, ev: Evidence):
    """(engine route record with the fixed horizon, None) or (None, why)."""
    key = PRICE_BY_BASIS.get(row.get("engine_route_basis"))
    p = row.get(key) if key else None
    if p is None:
        return None, "unpriced"
    tip, ts = eao.tip_of(row), eao.parse_ts(row.get("ts"))
    if tip is None or ts is None:
        return None, "no_tip_time"
    if row.get("yes_bid") is None or row.get("yes_ask") is None:
        return None, "no_two_sided_book"
    h = (tip - ts).total_seconds() / 3600.0
    band = band_for_horizon(h) if h > 0 else None
    sit = C.situation_from_row({"market_ticker": row["ticker"], "series_ticker": row.get("family"), "event_ticker": row.get("event"),
                                "sport": row.get("sport", ""), "yes_bid": row["yes_bid"], "yes_ask": row["yes_ask"],
                                "market_type": row.get("market_type"), "band": band}, tier_for_hours(h) if h > 0 else None)
    return route_record(route(replace(sit, model_p=p), ev)), None


def replay(rows, others: set) -> dict:
    """others = {(UTC day, ticker)} the other demo streams ordered."""
    ev = Evidence(ride=ride.load(), leaf_map=lm.default_map())
    states: dict = {}
    by = defaultdict(Counter)
    skips, total = Counter(), Counter()
    for row in rows:
        total["rows"] += 1
        sport, fam = row.get("sport"), row.get("family")
        rec, why = reroute(row, ev)
        if rec is None:
            skips[why] += 1
            continue
        total["rerouted"] += 1
        ts = eao.parse_ts(row["ts"])
        day = ts.strftime("%Y-%m-%d")
        st = states.get(day)
        if st is None:
            st = states[day] = eao.State(day, eao.ON)
            st.other_tickers = {t for d, t in others if d == day}
        arm = rec["leaf_arm"] if rec["tree"] != "NO_BET" else "NO_BET"
        c = by[f"{sport}|{fam}|{arm}"]
        c["engine_routes"] += 1
        serving = (row.get("dual") or {}).get("serving")
        if not serving:
            c["no_serving_route"] += 1
        elif (serving.get("tree"), serving.get("side")) != (rec["tree"], rec["side"]):
            c["differs_from_serving"] += 1
        band = band_for_horizon((eao.tip_of(row) - ts).total_seconds() / 3600.0)
        why, f = eao.offline_gate({**row, "band": band}, rec, ts, st)
        if why:
            skips[why] += 1
            continue
        c["would_order"] += 1
        total["would_order"] += 1
        st.add({"event": eao.ORDER_EVENT, "ok": True, "ts": day, "order_key": f["order_key"],
                "event_ticker": row.get("event"), "stake_usd": eao.FLAT_STAKE_USD})
    return {"totals": dict(total), "by_sport_family_arm": {k: dict(v) for k, v in sorted(by.items())},
            "skip_reasons": dict(skips.most_common()),
            "not_replayed": ["demo_host", "kill_switch", "listing", "cash", "demo_book_and_mid_gap"]}


def ledger_rows(ledger_dir: Path, since: str):
    for p in ledger_files(ledger_dir, "BOARD_CHALLENGER.jsonl"):
        for line in iter_ledger_lines(p):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if str(r.get("ts", "")) >= since:
                yield r


def other_orders(since: str) -> set:
    out = set()
    for p in eao.other_stream_logs():
        for e in eao.stream(p):
            if e.get("event") == eao.ORDER_EVENT and e.get("ok") and str(e.get("ts", "")) >= since:
                out.add((str(e["ts"])[:10], e.get("ticker")))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger-dir", default=str(ROOT / "exp_output" / "BOARD_CHALLENGER"))
    ap.add_argument("--since", default="2026-12-14")
    a = ap.parse_args(argv)
    res = replay(ledger_rows(Path(a.ledger_dir), a.since), other_orders(a.since))
    res.update(since=a.since, ledger_present=bool(ledger_files(Path(a.ledger_dir), "BOARD_CHALLENGER.jsonl")))
    print(json.dumps(res, sort_keys=True, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
