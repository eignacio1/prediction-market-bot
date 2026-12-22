#!/usr/bin/env python3
"""W167.2 (H-PROPS-SHAPE-1): flat DEMO orders on player-prop rungs whose (sport, stat) shape route is ``routed``.

Reads the newest board-challenger player-prop rows (exp_output/BOARD_CHALLENGER/), keeps the latest row per ticker logged in the
last --window-min minutes and calls decision_trees.props_shape_orders.act on each row of an enabled stat. Switch
PM_PROPS_SHAPE_FAMILIES ('nfl:REC,nfl:RECYDS'): empty (default) reads nothing and places nothing. --dry logs would-orders and places
none. --read summarises the order log (counts only, no venue call). DEMO host only.

  PM_PROPS_SHAPE_FAMILIES=nfl:REC PYTHONPATH=src:. python3 scripts/run_props_shape_orders.py --dry
  PYTHONPATH=src:. python3 scripts/run_props_shape_orders.py --read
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

from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.board_draws import challenger as C  # noqa: E402
from prediction_market_bot.decision_trees import props_shape_orders as pso  # noqa: E402

TAIL_ROWS = 20000


def recent_rows(ledger: Path, now: datetime, window_min: float) -> list:
    """The latest player-prop row per ticker logged within the window."""
    try:
        lines = io_jsonl.ledger_tail_lines(ledger, TAIL_ROWS)
    except OSError:
        return []
    out: dict = {}
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if not isinstance(r, dict) or pso.row_stat(r)[0] is None:
            continue
        age = pso.age_hours(r, now)
        if age is None or not 0 <= age * 60 <= window_min:
            continue
        if r["ticker"] not in out or str(out[r["ticker"]]["ts"]) <= str(r["ts"]):
            out[r["ticker"]] = r
    return list(out.values())


def read_log(path: Path) -> dict:
    ev, skips, cells = Counter(), Counter(), Counter()
    orders = 0
    try:
        with io_jsonl.open_jsonl(path) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except ValueError:
                    continue
                ev[str(r.get("event"))] += 1
                if r.get("event") == pso.SKIP_EVENT:
                    skips[str(r.get("reason"))] += 1
                else:
                    cells[f"{r.get('sport')}|{r.get('stat')}|{r.get('shape')}|{r.get('event')}"] += 1
                    orders += bool(r.get("ok"))
    except (OSError, EOFError):
        pass
    return {"source": str(path), "prereg": pso.PREREG, "events": dict(ev), "skip_reasons": dict(skips.most_common()),
            "by_sport_stat_shape": dict(cells), "accepted_orders": orders}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ledger", default=str(ROOT / C.LEDGER))
    ap.add_argument("--window-min", type=float, default=20.0)
    ap.add_argument("--now", help="ISO UTC override (testing only)")
    ap.add_argument("--log", default=None, help="order log path (default logs/props_shape_orders/orders.jsonl)")
    ap.add_argument("--dry", action="store_true", help="log would-orders, place none")
    ap.add_argument("--read", action="store_true", help="summarise the order log and exit")
    a = ap.parse_args(argv)
    log = Path(a.log) if a.log else pso.order_log_path()
    if a.read:
        print(json.dumps(read_log(log), indent=1, sort_keys=True))
        return 0
    now = datetime.fromisoformat(a.now) if a.now else datetime.now(timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    fams = pso.families()
    summ = {"mode": "off" if not fams else ("dry" if a.dry else "on"), "now": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "families": sorted(f"{s}:{t}" for s, t in fams), "rows_seen": 0, "outcomes": {}, "skip_reasons": {}}
    if not fams:
        summ["note"] = f"{pso.SWITCH_ENV} is empty: nothing read, nothing placed"
        print(json.dumps(summ, sort_keys=True))
        return 0
    import arm_orders_read as aor
    client, why = aor.demo_client()
    if client is None:
        summ["note"] = why
        print(json.dumps(summ, sort_keys=True))
        return 0
    if not a.dry:
        from prediction_market_bot.c5_execution import demo_fill_policy as pol
        summ["swept_overdue_cancels"] = pol.sweep_overdue(client)
    excluded = pso.kept_cells()
    outc, skips = Counter(), Counter()
    rows = recent_rows(Path(a.ledger), now, a.window_min)
    placed = pso.read_orders(log)     # read once; act appends what it places
    for r in rows:
        if pso.row_stat(r) not in fams:      # counted, not logged: the board has thousands of rows of other stats
            skips["family_not_enabled"] += 1
            continue
        res = pso.act(r, client, now=now, log=log, fams=fams, excluded=excluded, dry=a.dry, logrows=placed)
        outc[res["event"]] += 1
        if res["event"] == pso.SKIP_EVENT:
            skips[str(res["reason"])] += 1
    summ.update(rows_seen=len(rows), outcomes=dict(outc), skip_reasons=dict(skips.most_common()),
                skips_sum_to_rows=(sum(skips.values()) + outc[pso.ORDER_EVENT] + outc[pso.WOULD_EVENT] == len(rows)))
    print(json.dumps(summ, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
