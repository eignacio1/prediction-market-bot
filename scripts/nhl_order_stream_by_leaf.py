#!/usr/bin/env python3
"""W159.2 -- READ-ONLY, COUNTS ONLY (box task `nhl_order_stream_by_leaf`). NHL arm-order events per leaf and arm, against the v1 map and the NHL routing v2 draft.

For the window to run on the box (TO RUN), not run by the block. Streams logs/arm_orders/orders.jsonl (plain or .gz) one line at a
time; keeps one small counter per (leaf, arm, event). Computes no net, no fill price, no outcome, no mean. Writes nothing: stdout only.
Peak memory is the counter table (a few hundred keys) plus one line.

What it answers (the block's item 3): for each NHL leaf, how many orders / would-orders / skips carried which arm since the fill
epoch, whether that arm is the leaf's v1 map arm or a filter-split arm (a split arm survives a NO_BET leaf: router.py
_route_leaf applies a kept split to any non-thin known leaf), and what the draft would change.

  PYTHONPATH=src:. venv/bin/python scripts/nhl_order_stream_by_leaf.py [--log PATH] [--since ISO] [--until ISO]

--until exists so the count can stop at the day the draft is switched (a clean before / after); default: no upper bound.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HERE = REPO / "12_EXPLORATORY" / "nhl_routing_v2"
V1 = REPO / "src/prediction_market_bot/decision_trees/leaf_map.json"
DRAFT = HERE / "nhl_routing_v2_draft_map.json"
EPOCH = "2026-11-06T01:03:42Z"      # GG-1771 / GG-1784 fill epoch (same cut as arm_funnel_read)
EVENTS = ("arm_order", "arm_would_order", "arm_skip")


def parse(ts):
    try:
        return datetime.strptime(str(ts)[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def stream(path: Path):
    sys.path.insert(0, str(REPO / "src"))
    from prediction_market_bot import io_jsonl
    with io_jsonl.open_jsonl(path) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict):
                yield r


def count(rows, since, until, v1, draft):
    c = Counter()
    other = Counter()
    for r in rows:
        if r.get("event") not in EVENTS or str(r.get("sport") or "").upper() != "NHL":
            continue
        ts = parse(r.get("ts"))
        if ts is None or ts < since or (until is not None and ts >= until):
            other["outside_window_or_no_ts"] += 1
            continue
        lid = r.get("leaf_id") or "(no leaf: unrouted / error / legacy tree)"
        arm = str(r.get("arm_pre_nfl_rule") or r.get("arm") or "UNROUTED")
        live = (v1.get(lid) or {}).get("arm", "(not in v1)")
        new = (draft.get(lid) or {}).get("arm", "(not in draft)")
        if r.get("leaf_id") is None:
            src = "no_leaf"
        elif arm == live:
            src = "map_arm"
        elif arm in ("NO_BET", "UNROUTED"):
            src = "other"
        else:
            src = "split_arm"   # the order's arm is not the leaf's v1 map arm: a kept filter split (or depth / prop split) set it
        filt = 1 if (r.get("split_path") or {}).get("filters_fired") else 0
        c[(lid, arm, r["event"], live, new, src)] += 1
        other["rows_with_filters_fired"] += filt
    return c, other


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=str(REPO / "logs/arm_orders/orders.jsonl"))
    ap.add_argument("--since", default=EPOCH)
    ap.add_argument("--until", default=None)
    a = ap.parse_args(argv)
    since, until = parse(a.since), (parse(a.until) if a.until else None)
    v1 = json.load(open(V1))["leaves"]  # ledger-read-ok: committed frozen map (~100 kB), changes only through a PR
    draft = json.load(open(DRAFT))["leaves"]  # ledger-read-ok: committed draft map (~100 kB), changes only through a PR
    c, other = count(stream(Path(a.log)), since, until, v1, draft)
    print(f"order_stream_by_leaf: NHL arm events {a.since} .. {a.until or 'now'}; log {a.log}; counts only")
    print(f"draft map: {DRAFT.name}; v1 map: {V1.name}")
    tot = Counter()
    print("\nleaf | arm | event | v1 arm | draft arm | arm source | count")
    for (lid, arm, ev, live, new, src), n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"{lid} | {arm} | {ev} | {live} | {new} | {src} | {n}")
        tot[(ev, "changes" if live != new else "same")] += n
        tot[(ev, "split_arm" if src == "split_arm" else "map_or_other")] += n
    print("\nTOTALS (events): " + "; ".join(f"{k[0]} {k[1]}={v}" for k, v in sorted(tot.items())))
    print("rows with filters_fired:", other["rows_with_filters_fired"], "| not counted:", other["outside_window_or_no_ts"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
