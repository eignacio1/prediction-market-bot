"""W153.1: the pre-GG-2060 ``pending_cancels`` (W131.2 version), verbatim, as the equality reference. Not a test."""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from prediction_market_bot.c5_execution.demo_fill_policy import CANCEL_DONE_EVENTS, SWEEP_MAX_TRANSIENT


def pending_cancels_reference(p: Path) -> dict[str, dict]:
    if not p.exists():
        return {}
    sched: dict[str, dict] = {}
    done: set[str] = set()
    transient: Counter = Counter()
    with p.open() as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            ev = r.get("event")
            if ev == "cancel_scheduled":
                sched[r["order_id"]] = r
            elif ev == "cancel_failed" and r.get("venue_transient"):
                transient[r.get("order_id")] += 1
                if transient[r.get("order_id")] >= SWEEP_MAX_TRANSIENT:
                    done.add(r.get("order_id"))
            elif ev in CANCEL_DONE_EVENTS:
                done.add(r.get("order_id"))
    return {oid: r for oid, r in sched.items() if oid not in done}
