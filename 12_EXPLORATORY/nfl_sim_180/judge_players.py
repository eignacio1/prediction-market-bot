"""W180.3 step 5: player means out of the simulated game, 2025 and 2026 before November (seasons nothing here was fitted on).
Three versions per game, same seed: "v3" (both switches off, what serves today), "u" (179.6's usage switch on), "new" (usage and
PM_NFL_SIM_V4 on). Also the quarterback to top-receiver yard correlation inside a game.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/judge_players.py <data_dir> <scratch_table_dir>"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:]
sys.path.insert(0, str(HERE.parent / "nfl_player_179"))
sys.path.append(str(HERE.parent))
sys.argv = ["study", ARGS[0]]
from _fence import safe_out  # noqa: E402
import study as S  # noqa: E402
sys.path.insert(0, str(HERE))
import build_table as BT  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

N = 2000
STATS = dict(REC="rec", RECYDS="recyd", RSHATT="car", RSHYDS="rushyd", PASSYDS="passyd")
VERSIONS = {"v3": ("0", "off"), "u": ("1", "off"), "new": ("1", "on")}


def qb_wr(players: dict, side: str):
    """Correlation of the passer's yards with the top receiver's yards across one game's draws."""
    qb = [a for (s, _, st), a in players.items() if s == side and st == "PASSYDS"]
    wr = [a for (s, _, st), a in players.items() if s == side and st == "RECYDS"]
    if not qb or not wr:
        return None
    q, w = max(qb, key=np.mean), max(wr, key=np.mean)
    return float(np.corrcoef(q, w)[0, 1]) if q.std() > 0 and w.std() > 0 else None


def main():
    stats, T, g, report = S.load()
    TW = S.team_weeks(T, g, report)
    A = S.actual_map(g)
    F = S.Fit(stats, T, g, report, TW, A, S.old_table(stats, g, T, report))
    layer = S.PL.load_frozen(S.ROOT / "models")
    games = S.read("games.csv")
    games = games[(games.game_type == "REG") & games.season.isin((2025, 2026)) & (games.gameday < S.CUT) & games.spread_line.notna()]
    S.PU.TABLE_DIR = Path(ARGS[1]).resolve()
    cond = B3.GameConditions(WeatherContext(source="none"))
    rows, corr = [], {v: [] for v in VERSIONS}
    for (season, week), wk in games.groupby(["season", "week"]):
        S.build_table(F, stats, int(season), int(week))
        BT.add_volume(F, int(season), int(week), S.PU.TABLE_DIR / f"usage_{int(season)}.json")
        roster = DA.roster_asof(layer, stats, int(season), int(week))
        for gm in wk.itertuples():
            out = {}
            for v, (usage, sim) in VERSIONS.items():
                os.environ[S.PU.SWITCH], os.environ["PM_NFL_SIM_V4"] = usage, sim
                out[v] = DA.nfl_game_draws(cond, float(gm.spread_line), float(gm.total_line), gm.home_team, gm.away_team, roster, "g",
                                           datetime(2026, 1, 1, tzinfo=timezone.utc), n=N, contract_cls=dict)["players"]
            for side, team in (("home", gm.home_team), ("away", gm.away_team)):
                for v in VERSIONS:
                    c = qb_wr(out[v], side)
                    if c is not None:
                        corr[v].append(c)
                for key in set().union(*[set(o) for o in out.values()]):
                    s, pid, stat = key
                    act = A.get((season, week, team, pid))
                    if s != side or stat not in STATS or act is None:
                        continue
                    rows.append(dict(game=gm.game_id, season=season, stat=STATS[stat], actual=getattr(act, STATS[stat]),
                                     **{v: out[v][key].mean() if key in out[v] else np.nan for v in VERSIONS}))
        print(season, week, len(rows), flush=True)
    r = pd.DataFrame(rows)
    res = {"qb_wr1_yard_corr": {v: float(np.mean(x)) for v, x in corr.items()}, "stats": {}}
    for stat, x in r.groupby("stat"):
        b = x.dropna(subset=list(VERSIONS))
        one = {"rows": len(b), "games": int(b.game.nunique())}
        for v in VERSIONS:
            one["sq_" + v] = float(((b[v] - b.actual) ** 2).mean())
            one["lean_" + v] = float((b[v] - b.actual).mean())
        for a, base in (("new", "v3"), ("new", "u"), ("u", "v3")):
            diff = (b[a] - b.actual) ** 2 - (b[base] - b.actual) ** 2
            est, lo, hi, p = S.boot(diff.to_numpy(), b.game.to_numpy())
            one[f"{a}_minus_{base}"] = dict(diff=est, lo=lo, hi=hi, p=p)
        res["stats"][stat] = one
    safe_out(HERE / "judge_players.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


main()
