"""W180.3 step 4: where 179.6's gain on catches goes between its table and the simulated game. Run on 2024 (a fitting season), not
on the judged ones. PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/player_diag.py <data_dir> <scratch_table_dir>"""
from __future__ import annotations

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
import study as S  # noqa: E402
sys.path.insert(0, str(HERE))
import build_table as BT  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

N, SEASON = 2000, 2024
stats, T, g, report = S.load()
TW = S.team_weeks(T, g, report)
A = S.actual_map(g)
F = S.Fit(stats, T, g, report, TW, A, S.old_table(stats, g, T, report))
import json  # noqa: E402
P = json.loads((S.HERE / "params.json").read_text())["params"]
P["catch_all"] = F.parts(P, S.TRAIN)["catch_all"]
vol = S.volume(F.T, P["volume"])
full = dict(F.parts(P, S.TRAIN), **P)
table = S.predict(F.summ(P), A, full, vol, (SEASON,)).set_index(["week", "team", "pid"])
layer = S.PL.load_frozen(S.ROOT / "models")
games = S.read("games.csv")
games = games[(games.game_type == "REG") & (games.season == SEASON) & games.spread_line.notna()]
S.PU.TABLE_DIR = Path(ARGS[1])
os.environ[S.PU.SWITCH] = "1"
os.environ["PM_NFL_SIM_V4"] = "on"
cond = B3.GameConditions(WeatherContext(source="none"))
actual_cmp = g[g.season == SEASON].groupby(["week", "team"]).rec.sum()
teams, rows = [], []
for week, wk in games[games.week % 2 == 0].groupby("week"):
    S.build_table(F, stats, SEASON, int(week))
    BT.add_volume(F, SEASON, int(week), S.PU.TABLE_DIR / f"usage_{SEASON}.json")
    roster = DA.roster_asof(layer, stats, SEASON, int(week))
    for gm in wk.itertuples():
        got = DA.nfl_game_draws(cond, float(gm.spread_line), float(gm.total_line), gm.home_team, gm.away_team, roster, "g",
                                datetime(2026, 1, 1, tzinfo=timezone.utc), n=N, contract_cls=dict)
        for side, team in (("home", gm.home_team), ("away", gm.away_team)):
            key = (SEASON, week, team)
            catches = {pid: a.mean() for (s, pid, st), a in got["players"].items() if s == side and st == "REC"}
            teams.append(dict(table=vol["targets"][key] * full["catch_all"], actual=actual_cmp.get((week, team), np.nan),
                              priced=sum(catches.values())))
            for pid, mean in catches.items():
                act = A.get(key + (pid,))
                if act is not None and (week, team, pid) in table.index:
                    rows.append(dict(week=week, team=team, pid=pid, game=mean, table=table.loc[(week, team, pid)].new_rec, actual=act.rec))
    print(week, len(rows), flush=True)
t, r = pd.DataFrame(teams), pd.DataFrame(rows)
print("team receptions a game: table %.2f actual %.2f sum of priced players %.2f" % (t.table.mean(), t.actual.mean(), t.priced.mean()))
for col in ("table", "game"):
    print("%s: squared error %.4f lean %+.3f" % (col, ((r[col] - r.actual) ** 2).mean(), (r[col] - r.actual).mean()))
r.to_csv(safe_out(Path(ARGS[1]).resolve() / "player_diag_rows.csv"), index=False)
