#!/usr/bin/env python3
"""READ-ONLY (W146.2 / PROOF P1, P2; DEPTH D6 layers 4-5): the LEAF-MAP-V2-FWD scorer on the box's settled shadow ledgers.

Prints a bounded summary (<= ~40 KB; the box cuts a result at 60 KB, which lost W145.4's tail): the population counts and skip
reasons, tests reached (counts only below n), the first looks this run (pooled first, then the interval-above-0 / earned pairs, then
the rest as far as the budget allows), the per-leaf arm table for leaves that reached n. The FULL result goes to
exp_output/LEAF_MAP_V2_FWD/result.json (the one file this writes; `--out ''` writes nothing). A test already in
12_EXPLORATORY/leaf_map_v2/LEAF_MAP_V2_FWD_LOOKS.json is carried through and never re-scored; the operator window copies this run's
`new_looks` from the printed block into that file the same session.

Streams ledgers one line at a time, keeps only the fields it scores. Data: exp_output/PREGAME_SHADOW/settled/*.jsonl (rows carry y)
and data/shadow/nhl/NHL_*.jsonl joined to data/shadow/nhl/settled/ on (market_ticker, run_id) for `outcome`. Python 3.9-safe.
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
sys.path.insert(0, str(REPO / "scripts"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.quant import leaf_map_v2_forward as lm2  # noqa: E402
import leaf_map_forward_read as lmfr  # noqa: E402  (its _files finds .jsonl and .jsonl.gz)

V1_MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_map.json"
CHAL_MAP = REPO / "src" / "prediction_market_bot" / "decision_trees" / "leaf_maps" / "leaf_map_challenger_w141.json"
LOOKS = REPO / "12_EXPLORATORY" / "leaf_map_v2" / "LEAF_MAP_V2_FWD_LOOKS.json"
OUT = REPO / "exp_output" / "LEAF_MAP_V2_FWD" / "result.json"
STDOUT_BUDGET = 40_000
ARM_TABLE_LINES = 40


def stream_rows(base: Path, nhl: Path):
    """Settled rows that may be forward (start after DEPLOY), one at a time."""
    for f in lmfr._files(base / "settled", "*.jsonl"):
        for r in io_jsonl.iter_ledger_rows(f):
            if isinstance(r, dict) and lm2.is_forward(r):
                yield r
    for f in lmfr._files(nhl, "NHL_*.jsonl"):
        out = {}
        sp = nhl / "settled" / os.path.basename(f)
        try:
            for q in io_jsonl.iter_ledger_rows(str(sp)):
                out[(q.get("market_ticker"), q.get("run_id"))] = q.get("outcome")
        except FileNotFoundError:
            continue
        for r in io_jsonl.iter_ledger_rows(f):
            if not isinstance(r, dict) or not lm2.is_forward(r):
                continue
            y = out.get((r.get("market_ticker"), r.get("run_id")))
            if y is not None:
                r["y"] = float(y)
                yield r


def _line(tid, v):
    if not v.get("scored"):
        return "%s | games %d | %s" % (tid, v["games"], v["reading"][:60])
    return "%s | %d (%d) %d | %+.4f [%+.4f, %+.4f] p %.4f | BH %s | %s" % (
        tid, v["games"], v["games_with_position"], v["rows"], v["mean"], v["lo90"], v["hi90"], v["p_gt0"], v["bh"],
        "EARNED" if (v["lo90"] > 0 and v.get("bh")) else "above0" if v["lo90"] > 0 else "-")


def _cap(ids, k=12):
    """A bounded list of test ids: the first k and a count (the full list is in the result file)."""
    return "none" if not ids else (str(ids) if len(ids) <= k else "%s ... +%d more (all in the result file)" % (ids[:k], len(ids) - k))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--nhl", default=str(REPO / "data" / "shadow" / "nhl"))
    ap.add_argument("--v1", default=str(V1_MAP))
    ap.add_argument("--looks", default=str(LOOKS))
    ap.add_argument("--out", default=str(OUT))
    a = ap.parse_args(argv)

    from prediction_market_bot.quant import leaf_map_forward as lmf
    lmf.verify_map(a.v1)  # v1's frozen sha (T-A's comparator); a mismatch raises and stops the block
    import hashlib
    with open(CHAL_MAP, "rb") as fh:
        csha = hashlib.sha256(fh.read()).hexdigest()  # ledger-read-ok: the frozen challenger map (~200 KB JSON), not a ledger
    if csha != lm2.MAP_SHA256:
        raise SystemExit("challenger map sha256 %s != frozen %s" % (csha, lm2.MAP_SHA256))
    v1doc = json.load(open(a.v1))  # ledger-read-ok: the frozen leaf map (~100 KB JSON), not a ledger
    looks = json.load(open(a.looks))["looks"] if os.path.exists(a.looks) else {}  # ledger-read-ok: the looks file, small
    skipped: dict = {}
    chal = json.load(open(CHAL_MAP))  # ledger-read-ok: the frozen challenger map (~200 KB JSON), not a ledger
    chal_arms = {k: v["arm"] for k, v in chal["leaves"].items()}
    rows = lm2.forward_rows(stream_rows(Path(a.shadow), Path(a.nhl)), skipped, chal_arms)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    res = lm2.look(rows, v1doc, looks, now)
    tests, new = res["tests"], res["new_looks"]
    table = lm2.arm_table(rows, tests, looks, new)

    if a.out:
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        with open(a.out, "w") as fh:
            json.dump({"read": now, "deploy": lm2.DEPLOY.isoformat(), "challenger_sha256": csha, "skipped": skipped,
                       "tests": tests, "new_looks": new, "arm_table": table, "bh_pools": res["bh_pools"]}, fh, sort_keys=True)

    lines = []
    p = lines.append
    p("LEAF-MAP-V2-FWD forward scorer | challenger sha256 %s (matches frozen) | forward after %s | read %s" % (
        csha[:12], lm2.DEPLOY.isoformat(), now))
    p("forward challenger rows after dedupe: %d | population/skips: %s | tests: %d" % (len(rows), json.dumps(skipped, sort_keys=True), len(tests)))
    by_kind = {}
    for t in tests.values():
        k = by_kind.setdefault(t["kind"], {"tests": 0, "with_games": 0, "reached": 0})
        k["tests"] += 1
        k["with_games"] += t["games"] > 0
        k["reached"] += t["reached"]
    p("TESTS REACHED (counts only): " + json.dumps(by_kind, sort_keys=True))
    leaves = {t["leaf"]: t["games"] for t in tests.values() if t["kind"] == "pair" and t["family"] == "E" and t["arm"] == "RIDE"}  # one entry per leaf
    p("leaves with forward games: %d | at judged n (%d games): %d | max games in a leaf: %d" % (
        len(leaves), lm2.N_LEAF, sum(g >= lm2.N_LEAF for g in leaves.values()), max(leaves.values()) if leaves else 0))
    arms = {}
    for r in rows:
        arms[r["ca"]] = arms.get(r["ca"], 0) + 1
    p("challenger arm mix on forward rows: " + json.dumps(arms, sort_keys=True))
    scored = {k: v for k, v in new.items() if v.get("scored")}
    p("FIRST LOOKS THIS RUN: %d tests (%d scored, %d reached n with no position); BH pools (recorded + this run): %s" % (
        len(new), len(scored), len(new) - len(scored), json.dumps(res["bh_pools"], sort_keys=True)))
    p("  EARNED (interval above 0 and BH): %s" % _cap(sorted(k for k, v in scored.items() if v["lo90"] > 0 and v.get("bh"))))
    p("  interval above 0 (not earned): %s" % _cap(sorted(k for k, v in scored.items() if v["lo90"] > 0 and not v.get("bh"))))
    for tid, v in sorted(new.items()):
        if v["kind"] == "ta_pooled":
            p("  %s" % _line(tid, v))
    p("RECORDED LOOKS CARRIED (never re-scored): %d" % len(looks))
    p("ARM TABLE, leaves at n (leaf | games | best arm by mean | earned arms): %d leaves" % len(table))
    ranked = sorted(table.items(), key=lambda kv: (-len(kv[1]["earned"]), -kv[1]["games"], kv[0]))
    for lid, e in ranked[:ARM_TABLE_LINES]:
        p("  %s | %d | %s | %s" % (lid, e["games"], e["best_by_mean"], ",".join(e["earned"]) or "-"))
    if len(ranked) > ARM_TABLE_LINES:
        p("  ... %d more leaves in %s" % (len(ranked) - ARM_TABLE_LINES, a.out or "(not written)"))
    used = sum(len(x) + 1 for x in lines)
    p("T-A / T-E LOOKS (id | games (with position) rows | mean 90%% [lo, hi] p | BH | flag), full set in %s:" % (a.out or "(not written)"))
    shown = 0
    for tid, v in sorted(new.items(), key=lambda kv: (not (kv[1].get("scored") and kv[1]["lo90"] > 0), kv[0])):
        if v["kind"] == "ta_pooled":
            continue
        ln = "  %s" % _line(tid, v)
        if used + len(ln) > STDOUT_BUDGET:
            break
        p(ln)
        used += len(ln) + 1
        shown += 1
    rest = len([1 for v in new.values() if v["kind"] != "ta_pooled"]) - shown
    if rest > 0:
        p("  ... %d more looks not printed (bounded at %d bytes); they are in %s and are NOT recorded until copied" % (
            rest, STDOUT_BUDGET, a.out or "(not written)"))
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
