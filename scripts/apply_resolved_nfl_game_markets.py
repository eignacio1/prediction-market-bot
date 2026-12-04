#!/usr/bin/env python3
"""
NFL game-market paper-position resolver (T-527; W140.1 moved it off ESPN, GG-2037 item 3).

Settles OPEN NFL game-market paper positions (NFL_MONEYLINE / NFL_SPREAD / NFL_GAME_TOTAL /
NFL_TEAM_TOTAL) from KALSHI'S OWN SETTLEMENT (`result` yes / no / scalar), through the same typed
sweep the daily settle cron already runs (position_sweep.sweep_open_positions, GG-746, ADR-0071).
No ESPN call, no score-derived outcome: the venue decides what a position paid, so a tie, a push
or a voided market settles the way Kalshi settled it, not the way a script guessed from a score
(the old path REFUSED those; the venue path books them: scalar -> flagged cancelled, excluded
from G6 / calibration by the existing consumers).

Typed results per position (position_sweep docstring): booked / NOT_FINAL (inside the game's
scheduled-end window, left open) / LOOKUP_FAILED (venue state unknown, or past scheduled end +
grace with no settlement: left open, listed, and the exit code is 3 -- never read as "wait").

Dry run by default; --apply writes, after backing the portfolio file up.

    BOT_ENV=paper PYTHONPATH=src python3 scripts/apply_resolved_nfl_game_markets.py [--apply]

Source of the venue read: run_resolve_mlb._venue_market_state (public GET, historical endpoint
first, then live; no credentials, no order endpoint). Paper ledger only: no real capital.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("BOT_ENV", "paper")

_REPO_ROOT = Path(__file__).resolve().parent.parent
_SRC_ROOT = _REPO_ROOT / "src"
if str(_SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(_SRC_ROOT))

from prediction_market_bot.position_sweep import sweep_open_positions  # noqa: E402

LOG_DIR = Path(os.environ.get("LOG_DIR", str(_REPO_ROOT / "logs")))
# The same book the daily settle cron sweeps (run_pregame_shadow_settle.sweep_nfl_positions).
# The old default, paper_portfolio_nfl.json, never existed, so this script resolved nothing.
PORTFOLIO_PATH = Path(os.environ.get("NFL_PORTFOLIO_PATH",
                                     str(LOG_DIR / "paper_portfolio_t1_nfl_game_market.json")))
AUDIT_PATH = Path(os.environ.get("NFL_AUDIT_PATH", str(LOG_DIR / "audit_t1_nfl_game_market.jsonl")))


def _backup_portfolio(path: Path) -> Path:
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = path.with_name(f"{path.stem}.pre_resolve_{ts}{path.suffix}")
    shutil.copy2(path, backup_path)
    return backup_path


def run(portfolio: Path, audit: Path, apply: bool, state_fn=None, now=None, pause_s: float = 0.15) -> dict:
    """One sweep. `state_fn` is the venue read (tests swap it); default is the production reader."""
    kw: dict = {"apply": apply, "now": now, "pause_s": pause_s}
    if state_fn is not None:
        kw["state_fn"] = state_fn
    return sweep_open_positions(portfolio, audit, **kw)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)

    print(f"Portfolio path: {PORTFOLIO_PATH}")
    print(f"Mode:           {'APPLY (will write)' if args.apply else 'DRY RUN (no writes)'}")
    print("Source:         Kalshi settlement `result` (position_sweep); no ESPN")

    if not PORTFOLIO_PATH.exists():
        print(f"\nNo portfolio file at {PORTFOLIO_PATH} -- nothing to resolve.")
        return 0

    if args.apply:
        print(f"Backup written: {_backup_portfolio(PORTFOLIO_PATH)}")

    rep = run(PORTFOLIO_PATH, AUDIT_PATH, args.apply)
    print("\n--- Summary ---")
    print(json.dumps({k: rep[k] for k in ("applied", "open_before", "bookable", "booked", "cancelled",
                                          "venue_results", "open_after")}, sort_keys=True))
    for w in rep["not_final"]:
        print("NOT_FINAL (left open):", json.dumps(w))
    for a in rep["alarms"]:
        print("ALARM LOOKUP_FAILED position:", json.dumps(a), file=sys.stderr)
    if not args.apply:
        print("\nDRY RUN -- no writes made. Re-run with --apply to settle the bookable positions.")
    return 3 if rep["alarms"] else 0


if __name__ == "__main__":
    sys.exit(main())
