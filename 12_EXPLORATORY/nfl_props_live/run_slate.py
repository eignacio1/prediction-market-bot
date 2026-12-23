#!/usr/bin/env python3
"""W175.1 step 6: one command, a saved NFL slate -> board-ledger rows. Runs the chain's own two steps (producer, then challenger) on the list
saved by fetch_slate.py. No network: the slate is rewritten as a PRICE_ARCHIVE day file in a temp directory and read from there.
Usage: python3 12_EXPLORATORY/nfl_props_live/run_slate.py 12_EXPLORATORY/nfl_props_live/slate.json --out OUTDIR [--max-rows N]"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))


def _f(v):
    return float(v) if v not in (None, "") else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slate")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-rows", type=int, default=None)
    ap.add_argument("--horizon-h", type=float, default=150.0, help="games tipping within this many hours of the save time")
    a = ap.parse_args()
    s = json.load(open(a.slate))  # ledger-read-ok: the one saved open-market list
    out = Path(a.out)
    (out / "archive").mkdir(parents=True, exist_ok=True)
    at = s["saved_at"]
    with open(out / "archive" / f"prices_{at[:10]}.jsonl", "w") as fh:
        for m in s["markets"]:
            fh.write(json.dumps({"series_ticker": m["series_ticker"], "run_ts": at, "ticker": m["ticker"], "yes_bid": m["yes_bid_dollars"],
                                 "yes_ask": m["yes_ask_dollars"], "floor_strike": m.get("floor_strike")}) + "\n")
    listed = out / "markets.json"
    json.dump([{"ticker": m["ticker"], "event_ticker": m["event_ticker"], "yes_bid": _f(m["yes_bid_dollars"]), "yes_ask": _f(m["yes_ask_dollars"])}
               for m in s["markets"]], open(listed, "w"))
    games = sorted({m["ticker"].split("-")[1] for m in s["markets"] if m["series_ticker"] == "KXNFLGAME"})
    env = {**os.environ, "PM_BOARD_CHALLENGER": "on", "PM_BOARD_PROP_SHAPES": "on"}
    subprocess.run([sys.executable, str(ROOT / "scripts" / "board_draws_produce.py"), "--sport", "nfl", "--as-of", at, "--games", ",".join(games),
                    "--horizon-h", str(a.horizon_h), "--root", str(out / "draws"), "--archive-dir", str(out / "archive")], check=True, env=env)
    cmd = [sys.executable, str(ROOT / "scripts" / "run_board_challenger.py"), "--board", "--sport", "nfl", "--draws-root", str(out / "draws"),
           "--markets", str(listed), "--quote-root", str(out / "archive"), "--out", str(out / "board_rows.jsonl")]
    if a.max_rows:
        cmd += ["--max-rows", str(a.max_rows)]
    subprocess.run(cmd, check=True, env=env)
    return 0


if __name__ == "__main__":
    sys.exit(main())
