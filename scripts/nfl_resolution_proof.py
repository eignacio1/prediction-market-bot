#!/usr/bin/env python3
"""W140.1 (GG-2037 item 3): PROOF that Kalshi's settlement and the nflverse outcome agree on every settled NFL shadow row.

The NFL paper-position resolver now settles from Kalshi's `result` (apply_resolved_nfl_game_markets.py ->
position_sweep). The NFL shadow rows are settled from the nflverse schedule (run_pregame_shadow_settle.py ->
PREGAME_SHADOW/settled/NFL*_T[123].jsonl, field `y`). Two independent outcome sources; this compares them.

  y = 1.0  <->  Kalshi result "yes"
  y = 0.0  <->  Kalshi result "no"
  y = 0.5  <->  Kalshi result "scalar" at settlement value 0.5 (a moneyline tie; EXP-037 pre-registration, GG-763a)

Verdict wording is exact: "identical on 100%" is printed ONLY when every ticker found a Kalshi result and none
disagreed. A ticker with no terminal Kalshi result (not captured, not settled, lookup failed, wall-clock budget
spent) is UNRESOLVED and listed; it is never counted as a match. Mismatches are listed with both values.

READ-ONLY. Writes nothing: no shadow row, settled row or capture-store row is touched. Any backfill a mismatch or a
gap would need goes to the settled / capture store with provenance in its own change, never into original rows.
Kalshi read order: (1) the capture store (capture_settlements.py, provenance = its content_sha256 / retrieved_utc),
(2) public Kalshi GET, bulk per series then per ticker via run_resolve_mlb._venue_market_state (historical endpoint
first). No credentials, no order endpoint.

  PYTHONPATH=src:. python3 scripts/nfl_resolution_proof.py [--settled-dir D] [--store S] [--budget-s 600] [--json]
Exit: 0 identical on 100% | 1 any mismatch | 2 no mismatch but some UNRESOLVED | 4 nothing to compare.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Callable, Optional

os.environ.setdefault("BOT_ENV", "paper")   # run_resolve_mlb refuses to import otherwise; this script only reads

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from prediction_market_bot.io_jsonl import iter_lines  # noqa: E402

DEFAULT_SETTLED = ROOT / "exp_output" / "PREGAME_SHADOW" / "settled"
DEFAULT_STORE = ROOT / "exp_output" / "SETTLEMENT_ARCHIVE"
LIST_CAP = 200          # mismatches / unresolved listed individually; the counts are always complete


def load_shadow_outcomes(settled_dir: Path) -> tuple[dict[str, dict], int, list[dict]]:
    """ticker -> {y, files, bands}. Also total settled rows read and any ticker whose rows disagree on y."""
    by: dict[str, dict] = {}
    n_rows = 0
    conflicts: list[dict] = []
    for path in sorted(glob.glob(str(settled_dir / "NFL*_T[123].jsonl*"))):
        for line in iter_lines(Path(path)):
            if not line.strip():
                continue
            r = json.loads(line)
            t, y = r.get("market_ticker"), r.get("y")
            if not t or y is None:
                continue
            n_rows += 1
            e = by.setdefault(t, {"y": float(y), "files": set(), "bands": set()})
            e["files"].add(Path(path).name)
            e["bands"].add(r.get("band"))
            if float(y) != e["y"]:
                conflicts.append({"ticker": t, "y_first": e["y"], "y_other": float(y), "file": Path(path).name})
    return by, n_rows, conflicts


def store_results(store: Path) -> dict[str, dict]:
    """Latest captured Kalshi settlement per ticker from the capture store (capture_settlements.load_index)."""
    import capture_settlements as cs
    out: dict[str, dict] = {}
    if store.exists():
        for t, rows in cs.load_index(store).items():
            r = max(rows, key=lambda x: x.get("retrieved_utc") or "")
            out[t] = {"result": str(r.get("result") or "").lower(), "value": _value(r),
                      "source": "capture_store", "content_sha256": r.get("content_sha256"),
                      "retrieved_utc": r.get("retrieved_utc")}
    return out


def _value(raw: dict) -> Optional[float]:
    v = raw.get("settlement_value_dollars", raw.get("settlement_value"))
    try:
        return None if v in (None, "") else float(v)
    except (TypeError, ValueError):
        return None


def venue_results(tickers: list[str], budget_s: float, bulk_fn: Optional[Callable] = None,
                  state_fn: Optional[Callable] = None, clock: Callable = time.monotonic,
                  pause_s: float = 0.15) -> tuple[dict[str, dict], dict[str, str]]:
    """(found, why_not) for tickers absent from the store. Bulk per series first, then one by one until the budget is spent."""
    import capture_settlements as cs
    bulk_fn = bulk_fn or cs.fetch_bulk
    if state_fn is None:
        from prediction_market_bot.run_resolve_mlb import _venue_market_state
        state_fn = _venue_market_state
    t0 = clock()
    found: dict[str, dict] = {}
    why: dict[str, str] = {}
    by_series: dict[str, list[str]] = defaultdict(list)
    for t in tickers:
        by_series[t.split("-")[0]].append(t)
    for series, need in sorted(by_series.items()):
        if clock() - t0 > budget_s:
            break
        try:
            got, _ = bulk_fn(series, set(need))
        except Exception as e:  # noqa: BLE001 - a failed series falls through to per-ticker reads
            why.update({t: f"bulk_failed:{type(e).__name__}" for t in need})
            continue
        for t, (m, _url) in got.items():
            if cs.is_terminal(m):
                found[t] = {"result": str(m.get("result")).lower(), "value": _value(m), "source": "kalshi_bulk"}
    for t in tickers:
        if t in found:
            continue
        if clock() - t0 > budget_s:
            why[t] = "budget_exhausted"
            continue
        state, raw = state_fn(t)
        if state in ("settled", "cancelled"):
            found[t] = {"result": str(raw.get("result") or "").lower(), "value": _value(raw), "source": "kalshi_single"}
            why.pop(t, None)
        else:
            why[t] = f"venue_state={state}"
        if pause_s:
            time.sleep(pause_s)
    return found, why


def compare(y: float, k: dict) -> Optional[str]:
    """None when the two sources agree, else the reason."""
    res, val = k.get("result"), k.get("value")
    if y == 1.0 and res == "yes":
        return None
    if y == 0.0 and res == "no":
        return None
    if y == 0.5 and res == "scalar" and val is not None and abs(val - 0.5) < 1e-9:
        return None
    return f"nflverse y={y} vs Kalshi result={res!r} value={val!r}"


def prove(settled_dir: Path, store: Path, budget_s: float = 600.0, bulk_fn=None, state_fn=None,
          clock: Callable = time.monotonic, pause_s: float = 0.15) -> dict:
    shadow, n_rows, conflicts = load_shadow_outcomes(settled_dir)
    kalshi = store_results(store)
    missing = sorted(t for t in shadow if t not in kalshi)
    got, why = venue_results(missing, budget_s, bulk_fn, state_fn, clock, pause_s) if missing else ({}, {})
    kalshi.update(got)
    matched, mismatched, unresolved = 0, [], []
    sources: Counter = Counter()
    for t in sorted(shadow):
        k = kalshi.get(t)
        if k is None:
            unresolved.append({"ticker": t, "y": shadow[t]["y"], "why": why.get(t, "no_kalshi_result")})
            continue
        sources[k["source"]] += 1
        bad = compare(shadow[t]["y"], k)
        if bad is None:
            matched += 1
        else:
            mismatched.append({"ticker": t, "reason": bad, "source": k["source"],
                               "files": sorted(shadow[t]["files"])})
    rep = {
        "settled_rows_read": n_rows, "tickers": len(shadow), "matched": matched,
        "mismatched": len(mismatched), "unresolved": len(unresolved), "y_conflicts_within_shadow": len(conflicts),
        "kalshi_source_counts": dict(sources),
        "mismatches": mismatched[:LIST_CAP], "unresolved_list": unresolved[:LIST_CAP], "y_conflict_list": conflicts[:LIST_CAP],
        "identical_on_100pct": bool(shadow) and not mismatched and not unresolved and not conflicts,
    }
    rep["verdict"] = verdict(rep)
    return rep


def verdict(rep: dict) -> str:
    if not rep["tickers"]:
        return "NOTHING TO COMPARE: no settled NFL shadow rows found"
    if rep["mismatched"] or rep["y_conflicts_within_shadow"]:
        return (f"MISMATCH: {rep['mismatched']} ticker(s) disagree and {rep['y_conflicts_within_shadow']} conflict within the shadow "
                f"rows; {rep['matched']}/{rep['tickers']} identical, {rep['unresolved']} unresolved")
    if rep["unresolved"]:
        return (f"NOT PROVEN: {rep['matched']}/{rep['tickers']} identical, 0 mismatches, {rep['unresolved']} UNRESOLVED "
                f"(no terminal Kalshi result obtained); not a 100% claim")
    return f"IDENTICAL ON 100%: {rep['matched']}/{rep['tickers']} tickers ({rep['settled_rows_read']} settled shadow rows)"


def exit_code(rep: dict) -> int:
    if not rep["tickers"]:
        return 4
    if rep["mismatched"] or rep["y_conflicts_within_shadow"]:
        return 1
    return 2 if rep["unresolved"] else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--settled-dir", type=Path, default=DEFAULT_SETTLED)
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--budget-s", type=float, default=600.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    rep = prove(a.settled_dir, a.store, a.budget_s)
    if a.json:
        print(json.dumps(rep, sort_keys=True, indent=1))
    else:
        print(rep["verdict"])
        print(json.dumps({k: rep[k] for k in ("settled_rows_read", "tickers", "matched", "mismatched", "unresolved",
                                              "y_conflicts_within_shadow", "kalshi_source_counts")}, sort_keys=True))
        for m in rep["mismatches"]:
            print("MISMATCH", json.dumps(m, sort_keys=True))
        for u in rep["unresolved_list"]:
            print("UNRESOLVED", json.dumps(u, sort_keys=True))
        for c in rep["y_conflict_list"]:
            print("Y_CONFLICT", json.dumps(c, sort_keys=True))
    return exit_code(rep)


if __name__ == "__main__":
    sys.exit(main())
