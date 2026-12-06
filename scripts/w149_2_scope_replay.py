"""W149.2: replay one NFL slate of arm-order rows through arm_orders.act under each PM_NFL_PER_LEAF_SCOPE setting; print placed / skipped by reason.
No network, no order: the client, book and caps are the W148.1 fixture's fakes. Usage: python3 scripts/w149_2_scope_replay.py [--json]"""
from __future__ import annotations

import json
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import pytest  # noqa: E402
import w148_1_replay as fx  # noqa: E402
from prediction_market_bot.decision_trees import arm_orders as ao  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

AFTER = fx.NOW
BEFORE = datetime(2026, 12, 8, 9, 0, 0, tzinfo=timezone.utc)
CASES = [  # (label, switches, now)
    ("unset, taker off", {}, AFTER),
    ("unset, taker on", {elt.SWITCH_ENV: "on"}, AFTER),
    ("earned_leaf, taker off", {ao.SCOPE_ENV: "earned_leaf"}, AFTER),
    ("earned_leaf, taker on", {ao.SCOPE_ENV: "earned_leaf", elt.SWITCH_ENV: "on"}, AFTER),
    ("lift_all, taker off", {ao.SCOPE_ENV: "lift_all"}, AFTER),
    ("lift_all, taker on", {ao.SCOPE_ENV: "lift_all", elt.SWITCH_ENV: "on"}, AFTER),
    ("earned_leaf, taker on, BEFORE cutoff", {ao.SCOPE_ENV: "earned_leaf", elt.SWITCH_ENV: "on"}, BEFORE),
    ("lift_all, taker on, BEFORE cutoff", {ao.SCOPE_ENV: "lift_all", elt.SWITCH_ENV: "on"}, BEFORE),
]


def run(switches: dict, now: datetime) -> dict:
    mp = pytest.MonkeyPatch()
    try:
        out = fx.replay(ao, mp, {"ARM_ORDERS": "on", **switches}, Path(tempfile.mkdtemp()) / "r", now=now)
    finally:
        mp.undo()
    nfl = [r for r in out["results"] if r.get("sport") == "NFL" and str(r.get("row_id", "")).startswith("n")]
    c: Counter = Counter()
    for r in nfl:
        c["placed" if r.get("event") == "arm_order" and r.get("ok") else "skip:" + str(r.get("reason"))] += 1
    taker = [r["row_id"] for r in nfl if r.get("placement") == elt.PLACEMENT]
    return {"nfl_rows": len(nfl), "counts": dict(c), "taker_orders": taker,
            "placed_rows": [r["row_id"] for r in nfl if r.get("event") == "arm_order"],
            "refusal_fields": sum(1 for r in nfl if r.get("nfl_per_leaf_scope_refused"))}


if __name__ == "__main__":
    res = {label: run(sw, now) for label, sw, now in CASES}
    if "--json" in sys.argv:
        print(json.dumps(res, indent=1, sort_keys=True))
    else:
        for label, r in res.items():
            print(f"{label}: placed {r['counts'].get('placed', 0)}/{r['nfl_rows']}  taker {len(r['taker_orders'])}  rows {r['placed_rows']}  "
                  f"skips { {k[5:]: v for k, v in r['counts'].items() if k.startswith('skip:')} }  refusal_field {r['refusal_fields']}")
