#!/usr/bin/env python3
"""W172.5: one decision, all seven layers, in order (DOCTRINE section 1). Read-only; writes nothing.

  1 simulated price   2 market state   3 factors   4 arm and why   5 that leaf's held-out net   6 size   7 order and fill   then the result
A layer with no evidence prints ``MISSING -> <file that should fill it>``.

The result line is SEALED for any decision inside a frozen test's own population (12_EXPLORATORY/exec_backfill/sealed.py): the trace never
reads an outcome a registered look has not read. No P&L is computed anywhere here.

  python3 scripts/path_trace.py --last 20 --fills        finished NBA decisions from the settled shadow ledgers
  python3 scripts/path_trace.py --ticker KXNBATOTAL-...  one market
  python3 scripts/path_trace.py --row-file row.json      one ledger row
"""
from __future__ import annotations

import argparse
import heapq
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT / "src", ROOT / "scripts", ROOT / "12_EXPLORATORY" / "exec_backfill"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from sealed import seal_of  # noqa: E402

LEDGERS = ROOT / "exp_output" / "PREGAME_SHADOW"
LEAF_MAP = ROOT / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
OUTCOME_KEYS = ("outcome", "y", "resolved_yes", "result")
MISSING = {
    "price": "src/prediction_market_bot/pregame_shadow/nba_forecaster.py (p_yes on the shadow row)",
    "market": "src/prediction_market_bot/pregame_shadow/runner.py (yes_bid / yes_ask on the shadow row)",
    "factors": "src/prediction_market_bot/decision_trees/filter_supply.py (router.filters_*)",
    "arm": "src/prediction_market_bot/decision_trees/shadow_route.py (row.router)",
    "net": "src/prediction_market_bot/decision_trees/leaf_map.json (leaf .test)",
    "size": "src/prediction_market_bot/decision_trees/arm_orders.py (size_for in the arm order log)",
    "order": "logs arm_orders/orders.jsonl (src/prediction_market_bot/decision_trees/arm_orders.py)",
    "fill": "demo GET /portfolio/fills (src/prediction_market_bot/c5_execution/placement/fill_join.py; run with --fills)",
    "result": "scripts/run_nba_pregame_shadow_settle.py (settled ledger)",
}
NAMES = (("price", "1 price  "), ("market", "2 market "), ("factors", "3 factors"), ("arm", "4 arm    "), ("net", "5 net    "),
         ("size", "6 size   "), ("order", "7 order  "), ("fill", "  fill   "), ("result", "  result "))


def miss(key: str) -> str:
    return "MISSING -> " + MISSING[key]


def rows_of(path: Path) -> Iterable[dict]:
    try:
        with path.open() as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue
    except FileNotFoundError:
        return


def pick_rows(ledger_dir: Path, sport: str, last: int, ticker: Optional[str]) -> List[dict]:
    """The newest ``last`` settled rows (or every settled row for ``ticker``), streamed: at most ``last`` rows are held."""
    keep: list = []
    n = 0
    for path in sorted((ledger_dir / "settled").glob(f"{sport}_*.jsonl")):
        for row in rows_of(path):
            if ticker and row.get("market_ticker") != ticker:
                continue
            n += 1
            item = (str(row.get("ts_utc", "")), n, row)
            if len(keep) < last:
                heapq.heappush(keep, item)
            elif item > keep[0]:
                heapq.heapreplace(keep, item)
    return [row for _, _, row in sorted(keep)]


def order_events(order_log: Path, rows: List[dict]) -> dict:
    """row_id -> the arm order log's events for it (only the wanted ids are kept)."""
    want = {f"{r.get('run_id')}|{r.get('market_ticker')}" for r in rows}
    out: dict = {}
    for e in rows_of(order_log):
        if e.get("row_id") in want:
            out.setdefault(e["row_id"], []).append(e)
    return out


def game_start(row: dict) -> Optional[datetime]:
    try:
        d = datetime.fromisoformat(str(row["start_time_utc"]).replace("Z", "+00:00"))
    except (KeyError, ValueError):
        try:
            d = datetime.fromisoformat(str(row["ts_utc"]).replace("Z", "+00:00")) + timedelta(hours=float(row["horizon_hours_to_start"]))
        except (KeyError, ValueError, TypeError):
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def result_line(row: dict) -> str:
    start = game_start(row)
    if start is None:
        return "SEALED (game start unknown)"
    router = row.get("router") or {}
    seal = seal_of(str(router.get("arm") or router.get("branch")), str(row.get("market_type")), start)
    if seal:
        return f"SEALED ({seal}: this decision is in that test's own population; not read)"
    for k in OUTCOME_KEYS:
        if row.get(k) is not None:
            return f"{k}={row[k]}"
    return miss("result")


def layers(row: dict, events: list, leaves: dict, fills: Optional[dict] = None) -> dict:
    """{layer key: one line}. Pure: everything comes from the arguments."""
    r = row.get("router") or {}
    out = {}
    p = row.get("p_yes")
    out["price"] = miss("price") if p is None else f"p_yes={p:.3f} (simulated)" + (f", {p - row['mid']:+.3f} vs mid" if row.get("mid") is not None else "")
    bid, ask = row.get("yes_bid"), row.get("yes_ask")
    out["market"] = miss("market") if bid is None or ask is None else (
        f"bid {bid:.2f} ask {ask:.2f}, {row.get('band')}, {row.get('horizon_hours_to_start')}h to start, move from {r.get('move_source')}")
    if not r.get("filters_n") and not r.get("depth_logged"):
        out["factors"] = miss("factors") + (f" [{r.get('filters_note')}]" if r.get("filters_note") else "")
    else:
        fired = r.get("split_kept") or []
        out["factors"] = (f"{r.get('filters_n', 0)} computed; moved the arm: {', '.join(fired) if fired and r.get('arm_pre_split') else 'none'}; "
                          f"kept splits matched: {len(fired)}; logged only: {len(r.get('split_logged_only') or [])}; untested: {r.get('split_untested_n', 0)}")
    arm = r.get("arm") or r.get("branch")
    out["arm"] = miss("arm") if not r or r.get("branch") in (None, "ERROR") else (
        f"{arm} {r.get('side') or ''} because {r.get('reason')}; leaf {r.get('leaf_id')}")
    rec = leaves.get(r.get("leaf_id"))
    overrode = bool(r.get("arm_pre_split"))
    test = (rec or {}).get("test") or {}
    if r.get("split_net"):
        out["net"] = "; ".join(f"split {n['split']} -> {n['arm']}: held-out net/contract {n['test_mean']:+.3f}, {n['test_games']} games, no interval"
                              for n in r["split_net"])
    elif overrode:
        out["net"] = (f"MISSING -> src/prediction_market_bot/decision_trees/split_net.py (split chose {arm} over the map's {r['arm_pre_split']}; "
                      "router.split_net is logged only with PM_SPLIT_NET on)")
    elif not rec or test.get("test_mean") is None:
        out["net"] = miss("net") + ("" if not rec else f" [map arm {rec.get('arm')}: no held-out test]")
    else:
        note = "" if rec.get("arm") == arm else f" -- NOTE: this is the MAP's arm {rec.get('arm')}, not the arm chosen ({arm}); the chosen arm has no net here"
        out["net"] = (f"held-out net/contract {test['test_mean']:+.3f} [{test.get('test_lo', float('nan')):+.3f}, "
                      f"{test.get('test_hi', float('nan')):+.3f}], {test.get('test_n_games')} games, thin={rec.get('thin')}{note}")
    sized = [e for e in events if isinstance(e.get("size_for"), dict)]
    if sized:
        s = sized[-1]["size_for"]
        out["size"] = f"stake ${s.get('stake_usd', s.get('stake'))} arm {s.get('arm')} {s.get('reason') or ''} (demo, Kelly 0)".replace("  ", " ")
    else:
        out["size"] = miss("size")
    placed = [e for e in events if e.get("event") == "arm_order"]
    if placed:
        e = placed[-1]
        out["order"] = f"{'placed' if e.get('ok') else 'refused'} {e.get('side')} at yes {e.get('price_yes')} id {e.get('order_id')}" + (
            f" error {e.get('error')}" if e.get("error") else "")
        oid = str(e.get("order_id"))
        if fills is None or not e.get("ok"):
            out["fill"] = miss("fill") if e.get("ok") else "none (order refused)"
        else:
            out["fill"] = f"{fills.get(oid, 0.0)} contracts filled"
    elif events:
        out["order"] = f"no order: {events[-1].get('reason')}"
        out["fill"] = "none (no order)"
    else:
        out["order"], out["fill"] = miss("order"), miss("fill")
    out["result"] = result_line(row)
    return out


def demo_fills(events: dict):
    """(order_id -> contracts filled, note). Authenticated demo GET, read-only; None when it cannot be read in full."""
    ids = {str(e["order_id"]) for es in events.values() for e in es if e.get("event") == "arm_order" and e.get("order_id")}
    if not ids:
        return {}, "no orders to look up"
    import arm_orders_read as aor
    from prediction_market_bot.c5_execution.placement import fill_join as fj
    client, why = aor.demo_client()
    if client is None:
        return None, str(why)
    res = fj.pull_fills(client._get, ids)
    if not res.get("complete"):
        return None, "fills pull incomplete: " + str(res.get("error"))
    got: dict = {}
    for f in res["fills"]:
        oid = str(f.get("order_id"))
        got[oid] = round(got.get(oid, 0.0) + float(f.get("count_fp") or f.get("count") or 0), 2)
    return got, "ok"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sport", default="NBA")
    ap.add_argument("--last", type=int, default=20)
    ap.add_argument("--ticker")
    ap.add_argument("--row-file")
    ap.add_argument("--ledger-dir", default=str(LEDGERS))
    ap.add_argument("--order-log")
    ap.add_argument("--fills", action="store_true")
    a = ap.parse_args(argv)
    if a.row_file:
        rows = [json.loads(Path(a.row_file).read_text())]  # ledger-read-ok: one row in a hand-made file
    else:
        rows = pick_rows(Path(a.ledger_dir), a.sport, a.last, a.ticker)
    if a.order_log:
        log = Path(a.order_log)
    else:
        from prediction_market_bot.decision_trees.arm_orders import order_log_path
        log = order_log_path()
    events = order_events(log, rows)
    fills, note = (None, "not requested") if not a.fills else demo_fills(events)
    leaves = json.loads(LEAF_MAP.read_text())["leaves"]  # ledger-read-ok: frozen leaf map committed to git
    print(f"rows {len(rows)} | order log {log} | fills: {note}")
    absent: dict = {}
    for row in rows:
        lines = layers(row, events.get(f"{row.get('run_id')}|{row.get('market_ticker')}", []), leaves, fills)
        print(f"--- {row.get('market_ticker')} {row.get('band')} {row.get('ts_utc')}")
        for key, name in NAMES:
            print(f"  {name} {lines[key]}")
            if lines[key].startswith("MISSING"):
                absent[key] = absent.get(key, 0) + 1
    print("MISSING by layer:", json.dumps(absent, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
