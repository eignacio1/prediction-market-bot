"""W144.1 look-back (DESCRIPTIVE, NOT A VERDICT; PREREG section 7). Per (market type, split, leaf, arm): mean net per contract after the exact
taker fee on settled 2026 NFL shadow rows whose row time has a capture known at or before it, with a game-clustered bootstrap interval and
the game count. Leaves are recomputed from the captures as-of each row's ts_utc (rows logged before the flag carry none). No leaf is routed,
no threshold is applied, and nothing here feeds the router.
Usage: python3 lookback.py SETTLED_DIR CAPTURE_DIR [OUT_JSON]   (SETTLED_DIR holds NFL_*.jsonl copied read-only from the box)"""
import collections
import glob
import json
import resource
import sys
import time
import tracemalloc
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.decision_trees import nfl_coverage_splits as ncs  # noqa: E402
from prediction_market_bot.quant import retro_route as rr  # noqa: E402

settled, caps = sys.argv[1], sys.argv[2]
out_path = sys.argv[3] if len(sys.argv) > 3 else "nfl_coverage_splits/lookback_results.json"
ARMS = ("RIDE", "FADE", "MOMENTUM")

tracemalloc.start()
rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
t0 = time.time()
store = ncs.load_store(caps)
rows = []
for p in sorted(glob.glob(f"{settled}/NFL_*.jsonl")):
    for ln in open(p):
        if ln.strip():
            r = json.loads(ln)
            rows.append({k: r[k] for k in ("market_ticker", "run_id", "ts_utc", "sport", "market_type", "band", "event_ticker",
                                           "start_time_utc", "mid", "yes_bid", "yes_ask", "p_yes", "y") if k in r})
n_loaded = len(rows)
rows = rr.dedupe(rows)
rr.add_moves(rows)

cells = collections.defaultdict(lambda: collections.defaultdict(list))   # (mt, split, leaf, arm) -> game -> [net]
cov = collections.Counter()
t_leaf = time.time()
mem_before_leaves = tracemalloc.get_traced_memory()[0]
for r in rows:
    try:
        lv = ncs.coverage_leaves(r, store)
        nets = rr.arm_nets(r)
        g = rr.game_id(r)
    except (KeyError, ValueError, TypeError):
        continue
    if lv is None:
        cov["series_not_registered"] += 1
        continue
    for split, leaf in lv.items():
        cov[(r["market_type"], split, leaf == "unknown")] += 1
        if leaf == "unknown":
            continue
        for a in ARMS:
            if nets.get(a) is not None:
                cells[(r["market_type"], split, leaf, a)][g].append(nets[a])
cur, peak = tracemalloc.get_traced_memory()
res = []
for (mt, split, leaf, arm), byg in sorted(cells.items()):
    m, lo, hi, p = rr.boot_ci(byg)
    res.append({"market_type": mt, "split": split, "leaf": leaf, "arm": arm, "games": len(byg), "rows": sum(map(len, byg.values())),
                "mean_net": round(m, 4), "ci95": [round(lo, 4), round(hi, 4)]})
meta = {"rows_loaded": n_loaded, "rows_after_dedupe": len(rows), "captures": {k: len(v) for k, v in store.items()},
        "first_capture_known_utc": min(s.known_utc for v in store.values() for s in v).isoformat(),
        "coverage": {f"{k[0]}|{k[1]}|{'unknown' if k[2] else 'leaf'}" if isinstance(k, tuple) else k: v for k, v in sorted(cov.items(), key=str)},
        "memory": {"tracemalloc_peak_mb": round(peak / 1e6, 2), "tracemalloc_current_mb": round(cur / 1e6, 2),
                   "leaf_phase_added_mb": round((cur - mem_before_leaves) / 1e6, 2),
                   "capture_store_and_state_mb": round(sum(len(json.dumps(s.teams)) for v in store.values() for s in v) / 1e6, 3)},
        "seconds": round(time.time() - t0, 1)}
safe_out(out_path).write_text(json.dumps({"descriptive_not_a_verdict": True, "meta": meta, "cells": res}, indent=1))
print(json.dumps(meta, indent=1))
