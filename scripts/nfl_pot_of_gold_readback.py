#!/usr/bin/env python3
"""W159.4: READ-ONLY readback of the three pot-of-gold combo runners, after the window switches one on. COUNTS AND MEMORY ONLY.

Runners (ledger / log / run-line event):
  nfl_same_game   exp_output/COMBO_SHADOW/NFL_SAME_GAME_COMBO.jsonl   logs/nfl_combo_shadow.log            NFL_COMBO_SHADOW_RUN
  nfl_multigame   exp_output/COMBO_SHADOW/NFL_MULTIGAME_COMBO.jsonl   logs/nfl_multigame_combo_shadow.log  NFL_MULTIGAME_COMBO_RUN
  nba_multigame   exp_output/COMBO_SHADOW/NBA_MULTIGAME_COMBO.jsonl   logs/nba_combo_shadow.log            COMBO_SHADOW_RUN (its `multigame` dict)

Per runner and UTC day it prints: runs seen in the log, ledger rows and bytes, the rows the run lines CLAIM they wrote (the two must agree), rows with a full
engine price / a quote showing / BOTH with empty flags (COVERAGE counts; `eligible` = the rows that could be scored once settled: an upper bound, because the PREREG's
mc_se gate is a value and is not read here), the log's own peak RSS (max over the day's runs), runs with truncated=true, and Tracebacks.
It never prints, computes or stores engine_p, an edge, an arm, a price, a mean or an outcome: forward rows of these families are not read for a score
(Wave 159 common rule 3). Streams line by line; peak memory is one line. Not run by this PR.

  python3 scripts/nfl_pot_of_gold_readback.py [--root DIR] [--days N] [--day YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNNERS = {
    "nfl_same_game": dict(ledger="NFL_SAME_GAME_COMBO.jsonl", log="nfl_combo_shadow.log", event="NFL_COMBO_SHADOW_RUN", day_cap=None),
    "nfl_multigame": dict(ledger="NFL_MULTIGAME_COMBO.jsonl", log="nfl_multigame_combo_shadow.log", event="NFL_MULTIGAME_COMBO_RUN", day_cap=1_000_000),
    "nba_multigame": dict(ledger="NBA_MULTIGAME_COMBO.jsonl", log="nba_combo_shadow.log", event="COMBO_SHADOW_RUN", day_cap=1_000_000),
}


def _day(ts) -> str | None:
    try:
        d = datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).astimezone(timezone.utc).strftime("%Y-%m-%d")
    except ValueError:
        return None


def read_ledger(path: Path) -> dict:
    """{day: {rows, bytes, fully_priced, quoted}} by the row's own ts_utc. Counts of presence only; no value is kept."""
    out: dict = defaultdict(lambda: dict(rows=0, bytes=0, fully_priced=0, quoted=0, eligible=0))
    if not path.exists():
        return {}
    with open(path) as f:  # ledger-read-ok: streamed one line at a time, only presence flags are kept
        for line in f:
            try:
                r = json.loads(line)
            except ValueError:
                continue
            d = _day(r.get("ts_utc"))
            if d is None:
                continue
            o = out[d]
            o["rows"] += 1
            o["bytes"] += len(line)
            priced = r.get("engine_p") is not None
            quoted = r.get("yes_ask") is not None or r.get("yes_bid") is not None
            o["fully_priced"] += priced
            o["quoted"] += quoted
            o["eligible"] += bool(priced and quoted and not r.get("flags"))
    return dict(out)


def read_log(path: Path, event: str, nba: bool) -> dict:
    """{day: {runs, rows_claimed, rss_peak_max_mb, truncated_runs, capped, tracebacks}} from the cron log's run lines."""
    out: dict = defaultdict(lambda: dict(runs=0, rows_claimed=0, rss_peak_max_mb=None, truncated_runs=0, capped=0, tracebacks=0))
    if not path.exists():
        return {}
    last_day = None
    with open(path, errors="replace") as f:  # ledger-read-ok: a cron log, streamed
        for line in f:
            if line.startswith("{") and f'"event": "{event}"' in line:
                try:
                    e = json.loads(line)
                except ValueError:
                    continue
                d = _day(e.get("ts"))
                last_day = d or last_day
                if d is None:
                    continue
                o = out[d]
                sec = e.get("multigame") if nba else e
                if nba and not isinstance(sec, dict):
                    continue            # the NBA run line carries `multigame` only when PM_MULTIGAME_COMBO is on
                o["runs"] += 1
                o["rows_claimed"] += int((sec.get("rows", sec.get("combos", 0)) if sec else 0) or 0)   # same-game run line: `combos`; the others: `rows`
                o["capped"] += int(sec.get("capped") or 0)
                if not nba:
                    o["truncated_runs"] += bool(e.get("truncated"))
                    r = e.get("rss_peak_mb")
                    if r is not None:
                        o["rss_peak_max_mb"] = max(o["rss_peak_max_mb"] or 0.0, float(r))
            elif "Traceback" in line and last_day:
                out[last_day]["tracebacks"] += 1
    return dict(out)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--days", type=int, default=3, help="last N UTC days, ending today")
    ap.add_argument("--day", help="one UTC day instead")
    a = ap.parse_args(argv)
    root = Path(a.root)
    today = datetime.now(timezone.utc).date()
    days = [a.day] if a.day else [(today - timedelta(days=i)).isoformat() for i in range(a.days)][::-1]
    for name, c in RUNNERS.items():
        led = read_ledger(root / "exp_output" / "COMBO_SHADOW" / c["ledger"])
        log = read_log(root / "logs" / c["log"], c["event"], name == "nba_multigame")
        print(f"== {name}  ledger={c['ledger']}  {'(ledger absent)' if not led else ''}{'(log absent)' if not log else ''}")
        for d in days:
            L = led.get(d, dict(rows=0, bytes=0, fully_priced=0, quoted=0, eligible=0))
            G = log.get(d, dict(runs=0, rows_claimed=0, rss_peak_max_mb=None, truncated_runs=0, capped=0, tracebacks=0))
            agree = "AGREE" if L["rows"] == G["rows_claimed"] else "DISAGREE"
            cap = f" over_day_cap={L['bytes'] > c['day_cap']}" if c["day_cap"] else ""
            print(f"  {d}  runs={G['runs']}  ledger_rows={L['rows']}  ledger_bytes={L['bytes']}  run_lines_claim_rows={G['rows_claimed']} [{agree}]  "
                  f"fully_priced={L['fully_priced']}  quoted={L['quoted']}  eligible={L['eligible']}  capped={G['capped']}  truncated_runs={G['truncated_runs']}  "
                  f"rss_peak_max_mb={G['rss_peak_max_mb']}  tracebacks={G['tracebacks']}{cap}")
    print("NOTE: counts and memory only. engine_p, edges, arms and prices are never read here (Wave 159 common rule 3).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
