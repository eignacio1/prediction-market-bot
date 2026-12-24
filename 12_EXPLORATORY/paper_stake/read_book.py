#!/usr/bin/env python3
"""W177.4 reader key: one night's paper book beside the flat one, from the arm-order log. Read only.

    PYTHONPATH=src python3 12_EXPLORATORY/paper_stake/read_book.py --day 2026-12-26 [--log <orders.jsonl>]

A day is the UTC date of the row's log time. One line per (ticker, side): the last row for it. Flat is $1 on every routed
contract; paper is the row's ``paper_stake_usd`` after the game and night limits, applied here in one pass (the row itself
carries the size before limits).
"""
import argparse
import json
from collections import Counter

from prediction_market_bot.c4_risk_engine import paper_stake as ps
from prediction_market_bot.decision_trees import arm_orders as ao


def night_bets(entries, day: str) -> list:
    last = {}
    for e in entries:
        if not str(e.get("ts", "")).startswith(day) or "paper_stake_usd" not in e or not e.get("paper_side") or e.get("paper_price_yes") is None:
            continue
        last[(e.get("ticker"), e["paper_side"])] = {
            "ticker": e.get("ticker"), "side": e["paper_side"], "price_yes": e["paper_price_yes"],
            "stake_usd": e["paper_stake_usd"], "why": e.get("paper_stake_why"), "step": e.get("paper_evidence_step")}
    return list(last.values())


def book(bets: list) -> dict:
    cut = ps.apply_limits(bets)
    return {"contracts": len(bets), "flat_usd": float(len(bets)), "paper_before_limits_usd": round(sum(b["stake_usd"] for b in bets), 2),
            "paper_usd": round(sum(b["stake_usd"] for b in cut), 2), "steps": dict(Counter(b["step"] for b in bets)),
            "cut_by": dict(Counter(x for b in cut for x in b.get("limits", []))),
            "lines": sorted((b for b in cut if b["stake_usd"] > 0), key=lambda b: -b["stake_usd"])}


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--day", required=True)
    a.add_argument("--log", default=None)
    a.add_argument("--top", type=int, default=20)
    ns = a.parse_args()
    with open(ns.log or ao.order_log_path(), encoding="utf-8") as fh:
        def rows():
            for line in fh:
                if "paper_stake_usd" in line:
                    try:
                        yield json.loads(line)
                    except ValueError:
                        continue
        out = book(night_bets(rows(), ns.day))
    print(f"{ns.day}: {out['contracts']} contracts | flat ${out['flat_usd']:.2f} | paper ${out['paper_usd']:.2f} "
          f"(before limits ${out['paper_before_limits_usd']:.2f}) | steps {out['steps']} | cut by {out['cut_by']}")
    for b in out["lines"][: ns.top]:
        print(f"  ${b['stake_usd']:.2f} {b['side']:<3} {b['ticker']}  {b['why']}")


if __name__ == "__main__":
    main()
