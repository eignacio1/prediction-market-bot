#!/usr/bin/env python3
"""W175.4: the resting DEMO bid on cheap anytime scorers, and its real-market twin. Every 5 minutes: cancel what is due (and any
order of ours a restart left unlogged), decide the contracts of the open NHL goal and NFL touchdown markets, post at most one
$1 YES bid each 6 h before the start, then score the settled ones against the real exchange's public trades.

Switch PM_SCORER_REST (default OFF): off places nothing and still cancels whatever rests. --dry logs a would-order per contract.
--cancel-all cancels every order of this stream. --read summarises the logs (counts, no venue call). DEMO host only.

  PYTHONPATH=src:. python3 scripts/run_scorer_rest_orders.py --dry --markets saved.json --log /tmp/x/orders.jsonl
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.decision_trees import scorer_rest_orders as sr  # noqa: E402


def read_summary(log: Path) -> dict:
    rows = sr.read_log(log)
    twins = sr.read_log(sr.twin_log_path(log))
    return {"source": str(log), "events": dict(Counter(str(r.get("event")) for r in rows)),
            "skip_reasons": dict(Counter(str(r.get("reason")) for r in rows if r.get("event") == sr.SKIP_EVENT).most_common()),
            "accepted_orders": sum(r.get("event") == sr.ORDER_EVENT and bool(r.get("ok")) for r in rows),
            "open_orders": len(sr.open_orders(rows)),
            "twin": {"scored": len(twins), "best_filled": sum(bool(t.get("best_filled")) for t in twins),
                     "worst_filled": sum(bool(t.get("worst_filled")) for t in twins)}}  # no net here: read at the pre-registered look


def main(argv=None, client=None, public=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true", help="log would-orders, place none")
    ap.add_argument("--read", action="store_true", help="summarise the logs and exit")
    ap.add_argument("--cancel-all", action="store_true", help="cancel every order of this stream and exit")
    ap.add_argument("--markets", help="decide this saved JSON list of markets instead of reading the open ones")
    ap.add_argument("--save-markets", help="write the open markets (and their start times) read this run")
    ap.add_argument("--log", default=None, help="order log path (default logs/scorer_rest/orders.jsonl)")
    ap.add_argument("--now", help="ISO UTC override (testing only)")
    a = ap.parse_args(argv)
    log = Path(a.log) if a.log else sr.order_log_path()
    if a.read:
        print(json.dumps(read_summary(log), indent=1, sort_keys=True))
        return 0
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    mode = sr.DRY if a.dry else (sr.ON if sr.switch_on() else sr.OFF)
    summ = {"mode": mode, "now": sr.iso(now)}
    rows = sr.read_log(log)
    why = None
    if client is None:
        import arm_orders_read as aor
        client, why = aor.demo_client()
    if client is None:
        summ["no_demo_client"] = why
    elif not a.dry:  # cancels run whatever the switch says
        halted = sr.ksw.halt_reason(band_name=sr.KILL_BAND)  # a halt takes every resting bid off, not only new posts
        summ["cancelled"] = len(sr.cancel_pass(client, log, rows, now, "cancel_all" if a.cancel_all else
                                               "kill_switch_halted" if halted else
                                               ("switch_off" if mode == sr.OFF else None)))
    if a.cancel_all or (mode == sr.OFF and not a.markets):
        summ["note"] = f"{sr.SWITCH_ENV} is off or --cancel-all: nothing placed"
    elif mode == sr.ON and client is None:
        summ["note"] = "no demo client: nothing placed"
    public = public or sr.PublicClient()
    if not a.cancel_all and (mode == sr.DRY or (mode == sr.ON and client is not None)):
        if a.markets:
            saved = json.loads(Path(a.markets).read_text())  # ledger-read-ok: a saved open-market list for --markets, not a ledger
            markets, starts = saved["markets"], saved["starts"]
        else:
            markets, starts = sr.open_markets(public), sr.starts(public, now)
        if a.save_markets:
            Path(a.save_markets).write_text(json.dumps({"saved": sr.iso(now), "markets": markets, "starts": starts}))
        outc, skips = Counter(), Counter()
        for m in markets:
            res = sr.act(m, starts.get(sr.event_key(m["event_ticker"])), client, now, log, rows, mode)
            if res is None:
                outc["already_decided"] += 1
                continue
            outc[res["event"]] += 1
            if res["event"] == sr.SKIP_EVENT:
                skips[res["reason"]] += 1
        summ.update(contracts=len(markets), outcomes=dict(outc), skip_reasons=dict(skips.most_common()),
                    every_contract_accounted=sum(outc.values()) == len(markets))
    if not a.dry and not a.cancel_all:  # read-only public trades; runs with the switch off so placed bids still get scored
        summ["twin"] = sr.twin_pass(public, log, now)
    print(json.dumps(summ, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
