"""W163.2 engine column: nfl_game_draws (board_v3 + the v1 player layer) anchored on the game's main spread and total, priced at every rung.

INPUTS: line / total = the median of the game's own spread and total ladders at tip - 1 h (public candles). Roster = nflverse week stats strictly
before the game's (season, week) (point in time). Weather and matchup crosses are NEUTRAL (``WeatherContext('none')``, ``SideCross()``): the
point-in-time forecasts and the matchup-book snapshots are live-box files that do not exist for 2025 or for past 2026 games, so the engine here is
board_v3 without its weather / matchup factors, and says so. ``joint_version``: nfl_game_draws takes none (w161_4_nfl_a is NOT wired into the
adapter on this tree), so only the base layer is scored.
"""
import os, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ppl  # noqa: E402,F401  (puts src on the path)
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3, draws_adapter as DA, player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_forecaster import KALSHI_TO_NFLVERSE  # noqa: E402
from prediction_market_bot.pregame_shadow.nfl_v3_challenger import ladder_median  # noqa: E402

REPO = Path(HERE).parents[1]
CACHE = REPO / "exp_output" / "NFL" / "passyds_cache"      # nflverse week stats (box or laptop); absent -> score.py skips the engine columns
MAXHALF = 0.10


def main_lines(main_quotes: list) -> tuple:
    """(line, total) = ladder medians of the game's two-sided spread / total quotes (rows: dict ticker,bid,ask). None for a missing one."""
    sp, tt = [], []
    for q in main_quotes:
        if q["bid"] is None or q["ask"] is None or q["ask"] < q["bid"] or (q["ask"] - q["bid"]) / 2 > MAXHALF or q["bid"] <= 0 or q["ask"] >= 1:
            continue
        lg = L.parse_ticker(q["ticker"])
        mid = (q["bid"] + q["ask"]) / 2
        if lg.kind == "total" and lg.period is None:
            tt.append((lg.line - 0.5, mid))                       # strike N = total >= N = total > N - 0.5
        elif lg.kind == "spread" and lg.period is None:
            n = lg.line
            sp.append((n - 0.5, mid) if lg.side == "home" else (-n + 0.5, 1 - mid))
    return ladder_median(sp)[0], ladder_median(tt)[0]


class Engine:
    def __init__(self, n: int = 10000):
        self.layer = PL.load_frozen(REPO / "models")
        self.wk = PL.load_week_stats(CACHE, range(2018, 2027), columns=PL.RUNTIME_COLS)
        self.rosters, self.n = {}, n

    def roster(self, season: int, week: int):
        k = (season, week)
        if k not in self.rosters:
            self.rosters[k] = DA.roster_asof(self.layer, self.wk, season, week)
        return self.rosters[k]

    def draws(self, rec: dict, season: int, week: int):
        """(GameDraws, info) or (None, reason)."""
        line, total = main_lines(rec["main"])
        if line is None or total is None:
            return None, "no_game_lines"
        suf = rec["suffix"]
        lg = L.parse_ticker(f"KXNFLTOTAL-{suf}-40")
        away, home = KALSHI_TO_NFLVERSE.get(lg.away, lg.away), KALSHI_TO_NFLVERSE.get(lg.home, lg.home)
        dec = datetime.strptime(rec["decision"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        cond = B3.GameConditions(weather=WeatherContext("none"))
        try:
            g = DA.nfl_game_draws(cond, line, total, home, away, self.roster(season, week), f"nfl:{suf}", dec, n=self.n)
        except Exception as e:  # noqa: BLE001
            return None, f"error:{type(e).__name__}:{str(e)[:80]}"
        pid_of = {}
        for kv in g.inputs_stamp.get("player_codes", "").split(";"):
            if "=" in kv:
                a, c = kv.rsplit("=", 1)
                side, pid = a.split(":", 1)
                pid_of[(side, c)] = pid
        return g, dict(line=line, total=total, home=home, away=away, pid_of=pid_of)

    @staticmethod
    def player_x(g, info, side: str, code: str, stat: str):
        pid = info["pid_of"].get((side, code))
        return None if pid is None else g.players.get((side, pid, stat))
