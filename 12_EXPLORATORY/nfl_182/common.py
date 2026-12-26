"""Shared loading for W182.3: the 179 study's loaders, the shipped adapter, a week cache under ``_cache/`` (not committed)."""
from __future__ import annotations

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
CACHE = HERE / "_cache"
NFLVERSE = Path(sys.argv[1])
sys.path.insert(0, str(HERE.parent / "nfl_player_179"))
sys.path.append(str(HERE.parent / "nfl_sim_180"))
_argv, sys.argv = sys.argv, ["study", str(NFLVERSE)]
import study  # noqa: E402
import build_table as BT  # noqa: E402
sys.argv = _argv
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

os.environ["PM_NFL_SIM_V4"] = "on"
os.environ[study.PU.SWITCH] = "1"
ASOF = datetime(2026, 1, 1, tzinfo=timezone.utc)
COND = B3.GameConditions(WeatherContext(source="none"))       # stand-in: no weather, no matchup book (history has none point-in-time)
games = study.read("games.csv")
games = games[(games.game_type == "REG") & (games.gameday < study.CUT) & games.spread_line.notna() & games.result.notna()]
S = SimpleNamespace(PU=study.PU, DA=DA, BT=BT, build_table=study.build_table, games=games, study=study)


def fit_objects():
    stats, T, g, report = study.load()
    F = study.Fit(stats, T, g, report, study.team_weeks(T, g, report), study.actual_map(g), study.old_table(stats, g, T, report))
    return F, stats, study.PL.load_frozen(study.ROOT / "models")
