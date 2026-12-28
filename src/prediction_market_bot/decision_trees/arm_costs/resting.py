"""W184.3: when resting a bid beats paying the ask. Shadow only, no order, Kelly 0; off unless ``PM_RESTING_ARM=on``.

The number is the worth of an ORDER at the worst place in line (filled only when a print goes through the price, unfilled = 0),
from ``12_EXPLORATORY/resting_184`` (NBA 2025-26, seen data). One setting passed: a NO bid one cent inside, 240 minutes before
tip, left until 30 minutes before, on points and threes unders.

When it doesn't apply: any band but T2, a spread under 2c, overs, other sports and game lines (their rows are borrowed and never
answer), more than the size that trades through the price, and any live order.

Rebuild the lessons:  python3.11 -m prediction_market_bot.decision_trees.arm_costs.resting <RESULT.json>"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Mapping, Optional

from prediction_market_bot.decision_trees.arm_costs.choice_cost import price_range
from prediction_market_bot.decision_trees.one_machine import LESSONS, check_lesson, lesson, load_lessons

SWITCH = "PM_RESTING_ARM"
NAME = "rest_worth"
BAND = "T2"
PLACE_MINUTES, CANCEL_MINUTES = 240, 30
STEP, MIN_SPREAD = 0.01, 0.02
Z90 = 1.2815515655


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def rest_answer(sport: str, market: str, band: str, bid: Optional[float], ask: Optional[float], rows=None) -> Optional[dict]:
    """"Rest at this price" for one market's YES book, or None. Only a kind that passed the judge, and only above zero."""
    if not enabled() or band != BAND or bid is None or ask is None or not 0 < bid < ask < 1 or round(ask - bid, 4) < MIN_SPREAD:
        return None
    rows = load_lessons() if rows is None else rows
    kind = lesson(rows, "execution", f"{NAME}:under", sport, market, band)
    if not kind or not kind.get("passed") or kind["value"] <= 0:
        return None
    near = lesson(rows, "execution", f"{NAME}:under:{price_range((bid + ask) / 2)}", sport, market, band)
    if near and near["value"] <= 0:
        return None
    return {"side": "NO", "price": round(1 - ask + STEP, 4), "place_minutes_before_start": PLACE_MINUTES,
            "cancel_minutes_before_start": CANCEL_MINUTES, "worth_per_order": (near or kind)["value"], "fill": "not_assumed"}


def with_rest(decision: Mapping, sport: str, market: str, band: str, bid, ask, rows=None) -> Mapping:
    """``decision`` itself when there is nothing to add (switch off included), else a copy carrying ``resting``.
    The shared choice format has no rest field, so the arm and its pick are left as they are."""
    a = rest_answer(sport, market, band, bid, ask, rows)
    return decision if a is None else {**decision, "resting": a}


def build_rows(result: Mapping) -> list:
    """Lessons rows from the replay's RESULT.json: judged kinds, their price ranges, and one borrowed row that never answers."""
    def row(name, sport, market, band, t, source, passed):
        w = t["worth_worst"]
        return {"layer": "execution", "name": name, "sport": sport, "market": market, "band": band, "value": w["mean"],
                "se": round((w["hi"] - w["lo"]) / (2 * Z90), 5), "games": w["games"], "through": result["through"], "source": source,
                "passed": passed, "fill": t["fill_worst"], "offer": "inside1", "start": PLACE_MINUTES, "cancel": CANCEL_MINUTES}

    def setting_ok(side):
        chosen = {(c["offer"], c["start"], c["wait"]) for c in result["chosen"] if c["side"] == side}
        return chosen == {("inside1", PLACE_MINUTES, PLACE_MINUTES - CANCEL_MINUTES)}

    out = []
    for side in ("over", "under"):
        if not setting_ok(side):      # no single setting held across the date blocks: nothing to say "rest" with
            continue
        for key, t in sorted({**result["kinds"], **result["ranges"]}.items()):
            stat, s, *rg = key.split(":")
            if s == side:
                out.append(row(":".join([NAME, side, *rg]), "NBA", f"NBA_PLAYER_{stat.upper()}", BAND, t, "nba_props_quotes_2025_26",
                               bool(result["kinds"][f"{stat}:{side}"]["pass"])))
        out.append(row(f"{NAME}:{side}", "*", "*", "*", result["sides"][side], f"borrowed:NBA_player_{side}s;nba_props_quotes_2025_26", False))
    bad = [e for r in out for e in check_lesson(r)]
    if bad:
        raise ValueError(bad)
    return out


if __name__ == "__main__":
    made = build_rows(json.loads(Path(sys.argv[1]).read_text()))  # ledger-read-ok: one small result file
    (LESSONS / "resting.jsonl").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in made))
    print(len(made), "rows")
