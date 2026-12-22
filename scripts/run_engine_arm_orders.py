#!/usr/bin/env python3
"""W167.1 (H-ENGINE-ORDERS-1): flat DEMO orders from the engine route of new board challenger rows.

Reads exp_output/BOARD_CHALLENGER rows logged in the last --window-min minutes and calls
decision_trees.engine_arm_orders.act on each. OFF while PM_ENGINE_ORDER_FAMILIES is empty (default). DEMO host only.
--dry logs would-orders and places none. Prints one JSON summary; skip reasons plus orders sum to rows seen.

--readback: counts from the engine order log only (no venue call, no outcome field).

  PM_ENGINE_ORDER_FAMILIES=KXNBASPREAD PYTHONPATH=src:. python3 scripts/run_engine_arm_orders.py --dry
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.decision_trees import engine_arm_orders as eao  # noqa: E402
from prediction_market_bot.io_jsonl import ledger_files, ledger_tail_lines  # noqa: E402

DEFAULT_LEDGER_DIR = ROOT / "exp_output" / "BOARD_CHALLENGER"
TAIL_ROWS = 12000  # three sports x the runner's 4000-row cap per board run


def recent_rows(ledger_dir: Path, now: datetime, window_min: float):
    lo = now - timedelta(minutes=window_min)
    for p in ledger_files(ledger_dir, "BOARD_CHALLENGER.jsonl"):
        for line in ledger_tail_lines(p, TAIL_ROWS):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            t = eao.parse_ts(r.get("ts"))
            if t is not None and lo <= t <= now:
                yield r


def readback(log: Path) -> dict:
    events, reasons, arms = Counter(), Counter(), Counter()
    orders_ok, last = 0, None
    for e in eao.stream(log):
        events[e.get("event")] += 1
        last = e.get("ts") or last
        if e.get("event") == eao.SKIP_EVENT:
            reasons[str(e.get("reason"))] += 1
        else:
            arms[f"{e.get('sport')}|{e.get('family')}|{e.get('arm')}|{e.get('event')}"] += 1
            orders_ok += 1 if e.get("event") == eao.ORDER_EVENT and e.get("ok") else 0
    return {"log": str(log), "exists": log.exists(), "families_enabled": sorted(eao.enabled_families()), "events": dict(events),
            "orders_accepted": orders_ok, "by_sport_family_arm": dict(sorted(arms.items())),
            "skip_reasons": dict(reasons.most_common()), "last_ts": last}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger-dir", default=str(DEFAULT_LEDGER_DIR))
    ap.add_argument("--window-min", type=float, default=30.0)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--readback", action="store_true")
    ap.add_argument("--now", help="ISO UTC override (testing only)")
    ap.add_argument("--log", default=None)
    a = ap.parse_args(argv)
    log = Path(a.log) if a.log else eao.order_log_path()
    if a.readback:
        print(json.dumps(readback(log), sort_keys=True))
        return 0
    now = eao.parse_ts(a.now) or datetime.now(timezone.utc)
    families = eao.enabled_families()
    m = eao.DRY if a.dry else eao.ON
    summ = {"mode": m if families else "off", "now": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "families": sorted(families),
            "rows_seen": 0, "outcomes": {}, "skip_reasons": {}}
    if not families:
        summ["note"] = f"{eao.FAMILIES_ENV} is empty: nothing read, nothing placed"
        print(json.dumps(summ, sort_keys=True))
        return 0
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        summ["note"] = why
        print(json.dumps(summ, sort_keys=True))
        return 0
    if m == eao.ON:
        from prediction_market_bot.c5_execution import demo_fill_policy as pol
        summ["swept_overdue_cancels"] = pol.sweep_overdue(client)
    st = eao.load_state(now, m, log, eao.other_stream_logs())
    outc, skips, seen = Counter(), Counter(), 0
    for r in recent_rows(Path(a.ledger_dir), now, a.window_min):
        seen += 1
        res = eao.act(r, client, st, now, families, log=log)
        outc[res["event"]] += 1
        if res["event"] == eao.SKIP_EVENT:
            skips[str(res["reason"])] += 1
    summ.update(rows_seen=seen, outcomes=dict(outc), skip_reasons=dict(skips.most_common()),
                skips_sum_to_rows=(sum(skips.values()) + outc[eao.ORDER_EVENT] + outc[eao.WOULD_EVENT] == seen))
    print(json.dumps(summ, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
