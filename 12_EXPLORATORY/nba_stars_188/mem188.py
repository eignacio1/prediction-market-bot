#!/usr/bin/env python3
"""W188.4: a copy of nba_live_187/mem_trace.py reading 187.1's saved 12-28 quotes (read only).
W187.1 step 4: what one NBA board produce step holds, stage by stage, on 12-28's saved quotes. Mac figures, not the server's.
usage: mem_trace.py OUT_DIR [quiet]   (run with the step environment; writes draws under OUT_DIR, prints one line a stage)."""
import os, resource, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "src")]
PM = Path("/Users/earlignacio/Documents/Claude/Projects/PM-worktrees")
RAW = PM / "20261222T004358Z-w167-4-game-routes/exp_output/NBA_EVENTS/raw"
S187 = PM / "20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw"
CURRENT = PM / "20261222T004358Z-w167-4-game-routes/exp_output/NBA_EVENTS/current"
AS_OF = "2026-12-28T23:55:00Z"
GAMES = os.environ.get("TRACE_GAMES", "26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR")
QUIET = "quiet" in sys.argv


def say(label):
    if not QUIET:
        print(f"{label:34s} peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:6.1f}", flush=True)


def wrap(mod, name, label=None):
    f = getattr(mod, name)

    def g(*a, **k):
        out = f(*a, **k)
        say(label or name)
        return out
    setattr(mod, name, g)


say("start")
import board_draws_produce as P
say("imports: runner")
import pandas as pd, numpy as np  # noqa
say("imports: pandas")
from prediction_market_bot.c1_signal_ingestion import nba_current_season as C
C.DEFAULT_OUT = CURRENT
from prediction_market_bot.nba_engine import live as L, engine_v4 as V4, board_draws_nba as B
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F, nba_engine_props_c2_forecaster as C2
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
say("imports: engine")
wrap(L, "load_history", "team history loaded")
wrap(V4, "game_stats", "game_stats copy")
wrap(F, "parse_box", "parse_box")
wrap(C2, "parse_attempts", "parse_attempts")
wrap(V2.NBAEnginePropsV2, "__init__", "second forecaster built")
wrap(V2.NBAEnginePropsV2, "base_means", "second forecaster: a team")
wrap(B, "build_game_draws", "game drawn")
wrap(P.store, "save", "game saved")
P.main(["--sport", "nba", "--root", str(Path(sys.argv[1]) / "draws"), "--archive-dir", os.environ.get("TRACE_QUOTES", str(S187 / "r1228/quotes")), "--as-of", AS_OF,
        "--games", GAMES, "--nba-raw", str(RAW), "--props-raw", str(S187 / "props"), "--switches", "trace"])
say("end")
