#!/usr/bin/env python3
"""W189.2: the 12-28 NBA night rebuilt from files this Mac holds (read only), for the board run with the players part on.
usage: night.py produce|challenge OUT_DIR    (W187.1's inputs and switches; nothing is written outside OUT_DIR)."""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PM = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees")
SRC = PM / "20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw"
RAW = Path.home() / "PredictionMarketEvidence/data/exp_output/NBA_EVENTS/raw"   # read only
CURRENT = PM / "20261222T004358Z-w167-4-game-routes/exp_output/NBA_EVENTS/current"   # through 12-21, read only
AS_OF = os.environ.get("W189_AS_OF", "2026-12-28T23:55:00Z")
GAMES = "26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR"
ON = ("PM_BOARD_CHALLENGER PM_BOARD_PROP_SHAPES PM_NBA_WHO_PLAYS PM_NBA_SEASON_SHIFTS PM_NHL_TEAM_FORM PM_NFL_PLAYER_USAGE "
      "PM_NFL_SIM_V4 PM_NBA_NO_REPORT_PRICE PM_NBA_TOTAL_V2 PM_NBA_PACE_FOLLOW PM_NBA_TRIES PM_NBA_TRIM_CENTRE PM_NBA_THREE_FLOOR "
      "PM_PROP_TIE_TOL PM_BOARD_LOW_MEM").split()
for k in ON:
    os.environ.setdefault(k, "on")
os.environ.setdefault("PM_NFL_GAME_RATING", "1")
os.environ.setdefault("ARROW_DEFAULT_MEMORY_POOL", "system")
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]


def main() -> int:
    what, out = sys.argv[1], Path(sys.argv[2])
    if what == "produce":
        from prediction_market_bot.c1_signal_ingestion import nba_current_season as C
        C.DEFAULT_OUT = CURRENT
        import board_draws_produce as P
        return P.main(["--sport", "nba", "--root", str(out / "draws"), "--archive-dir", str(SRC / "r1228/quotes"), "--as-of", AS_OF,
                       "--games", GAMES, "--nba-raw", str(RAW), "--props-raw", str(SRC / "props"), "--switches", "replay"]) or 0
    import run_board_challenger as R
    sys.argv = ["run_board_challenger.py", "--board", "--sport", "nba", "--draws-root", str(out / "draws"), "--quote-root",
                str(SRC / "r1228/quotes"), "--out", str(out / "rows.jsonl"), "--now", AS_OF, "--markets", str(SRC / "r1228/markets.json")]
    return R.main() or 0


if __name__ == "__main__":
    raise SystemExit(main())
