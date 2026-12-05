#!/usr/bin/env python3
"""READ-ONLY (W145.4 / PROOF P1, P2): the LEAF-MAP-FWD forward scorer, run against the box's settled shadow ledgers.

Prints (stdout only; writes nothing): the frozen map's sha check, the tests-reached table (counts only, no interval below a test's
judged n), then the first look on every test that reached its n and is not yet in LEAF_MAP_FORWARD_LOOKS.json. A test already in
that file is carried through as recorded and never re-scored (PREREG: a later look needs a new pre-registration). The operator
window copies this run's `new_looks` into the looks file the same session, so the next run sees them.

Streams ledgers one line at a time and keeps only the fields it scores (<= 200 MB). Python 3.9-safe.
Data: exp_output/PREGAME_SHADOW/settled/*.jsonl (rows carry y) and data/shadow/nhl/NHL_*.jsonl joined to data/shadow/nhl/settled/
on (market_ticker, run_id) for `outcome` -- the same sources 12_EXPLORATORY/retro_route/run.py used.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import leaf_map_forward as lmf  # noqa: E402

MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
LOOKS = REPO / "12_EXPLORATORY" / "retro_route" / "LEAF_MAP_FORWARD_LOOKS.json"


def _files(directory: Path, pattern: str):
    names = {str(p) for p in io_jsonl.ledger_files(directory, pattern)} | set(io_jsonl.jsonl_files(directory, pattern))
    return sorted(names)


def stream_rows(base: Path, nhl: Path):
    """Settled rows, one at a time, only the forward ones (the scorer drops everything before the freeze anyway)."""
    for f in _files(base / "settled", "*.jsonl"):
        for r in io_jsonl.iter_ledger_rows(f):
            if isinstance(r, dict) and lmf.is_forward(r):
                yield r
    for f in _files(nhl, "NHL_*.jsonl"):
        out = {}
        sp = nhl / "settled" / os.path.basename(f)
        try:
            for q in io_jsonl.iter_ledger_rows(str(sp)):
                out[(q.get("market_ticker"), q.get("run_id"))] = q.get("outcome")
        except FileNotFoundError:
            continue
        for r in io_jsonl.iter_ledger_rows(f):
            if not isinstance(r, dict) or not lmf.is_forward(r):
                continue
            y = out.get((r.get("market_ticker"), r.get("run_id")))
            if y is not None:
                r["y"] = float(y)
                yield r


def _line(tid, v):
    if not v.get("scored"):
        return "%s | %s | games %d | %s" % (tid, v["arm"], v["games"], v["reading"])
    return "%s | %s | %d (%d) %d | %+.4f [%+.4f, %+.4f] p %.4f | BH %s | %s" % (
        tid, v["arm"], v["games"], v["games_with_position"], v["rows"], v["mean"], v["lo90"], v["hi90"], v["p_gt0"], v["bh"],
        "KEEPS" if (v["lo90"] > 0 and v.get("bh")) else "routed-away" if not tid.startswith("POOLED|") else "pooled")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--nhl", default=str(REPO / "data" / "shadow" / "nhl"))
    ap.add_argument("--map", default=str(MAP))
    ap.add_argument("--looks", default=str(LOOKS))
    a = ap.parse_args(argv)

    sha = lmf.verify_map(a.map)  # a mismatch raises and stops the block
    doc = json.load(open(a.map))  # ledger-read-ok: the frozen leaf map (~100 KB JSON), not a ledger
    looks = json.load(open(a.looks))["looks"] if os.path.exists(a.looks) else {}  # ledger-read-ok: the looks file, at most 116 small entries
    skipped: dict = {}
    rows = lmf.forward_rows(stream_rows(Path(a.shadow), Path(a.nhl)), skipped)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    res = lmf.look(rows, doc, looks, now)
    tests = res["tests"]

    print("LEAF-MAP-FWD forward scorer | map sha256 %s (matches frozen) | freeze %s | read %s" % (sha[:12], lmf.FREEZE.isoformat(), now))
    print("forward rows after dedupe: %d | skipped: %s | tests: %d" % (len(rows), json.dumps(skipped, sort_keys=True), len(tests)))
    by_kind = {}
    for t in tests.values():
        k = by_kind.setdefault(t["kind"], {"tests": 0, "with_games": 0, "reached": 0})
        k["tests"] += 1
        k["with_games"] += t["games"] > 0
        k["reached"] += t["reached"]
    print("TESTS REACHED (counts only):", json.dumps(by_kind, sort_keys=True))
    # Pooled and the tallies come first: the box bounds output at 60 KB and cuts the middle (the first run lost its tail that way).
    new = res["new_looks"]
    scored = {k: v for k, v in new.items() if v.get("scored")}
    print("FIRST LOOKS THIS RUN: %d tests (%d scored, %d reached n with no position); BH pool %d (recorded + this run)" % (
        len(new), len(scored), len(new) - len(scored), res["bh_pool"]))
    print("  interval above 0: %s" % (sorted(k for k, v in scored.items() if v["lo90"] > 0) or "none"))
    print("  BH-rejected (q 0.10): %s" % (sorted(k for k, v in scored.items() if v.get("bh")) or "none"))
    for tid, v in sorted(new.items()):
        if tid.startswith("POOLED|"):
            print("  %s" % _line(tid, v))
    print("RECORDED LOOKS CARRIED (never re-scored): %d" % len(looks))
    print("games per test (id | arm | forward games / judged n | status), tests with games only:")
    for tid, t in sorted(tests.items()):
        if t["games"] > 0:
            st = "recorded" if tid in looks else ("REACHED" if t["reached"] else "not yet judged")
            print("  %s | %s | %d/%d | %s" % (tid, t["arm"], t["games"], t["judged_n"], st))
    print("LOOKS (id | arm | games (with position) rows | mean 90% [lo, hi] p | BH):")
    for tid, v in sorted(new.items()):
        if not tid.startswith("POOLED|"):
            print("  %s" % _line(tid, v))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
