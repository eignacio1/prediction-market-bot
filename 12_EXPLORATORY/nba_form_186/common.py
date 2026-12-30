"""W186.3: the pinned local inputs (185.4's replay box file and current-season table), read only."""
import json
import os
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "12_EXPLORATORY")]
import data_store as _ds  # noqa: E402  finds data in the data folder, the main folder or the evidence copy, never in an old copy
RAW = _ds.path("exp_output/NBA_EVENTS/raw")
PROPS = Path(os.environ.get("W186_PROPS_RAW") or HERE / "_raw" / "props")
CURRENT = _ds.path("exp_output/NBA_EVENTS/current")     # 185.4's exact table is in the private repo (copy-leftovers); this one may be newer
AS_OF = datetime.fromisoformat("2026-12-28T23:55:00+00:00")
SLATE = (("CLE", "BOS"), ("GSW", "PHX"), ("MIN", "DEN"), ("NOP", "TOR"))     # (away, home), 185.4's four games
SWITCHES = ("PM_NBA_WHO_PLAYS", "PM_NBA_SEASON_SHIFTS", "PM_NBA_NO_REPORT_PRICE", "PM_NBA_TOTAL_V2", "PM_NBA_PACE_FOLLOW",
            "PM_NBA_TRIES")


def source():
    from prediction_market_bot.board_draws.box_sources import NbaBoxSource
    for k in SWITCHES:
        os.environ[k] = "on"
    return NbaBoxSource(str(RAW), str(PROPS), str(CURRENT))


def game(away: str, home: str):
    from prediction_market_bot.board_draws.producers import Game
    return Game("nba", f"26DEC28{away}{home}", away, home)


TIPS = {"MINDEN": "2026-12-29T03:30:00+00:00"}


def timed(away: str, home: str):
    """The same game with its tip time, which the draw requires."""
    from prediction_market_bot.board_draws.producers import Game
    tips = json.loads((PROPS / "tips.json").read_text())
    tip = TIPS.get(away + home) or tips[f"26DEC28{away}{home}"]
    return Game("nba", f"26DEC28{away}{home}", away, home, datetime.fromisoformat(str(tip).replace("Z", "+00:00")))
