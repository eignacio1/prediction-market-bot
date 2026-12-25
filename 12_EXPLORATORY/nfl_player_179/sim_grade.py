"""Grade what the switch actually produces: the simulated game's player means, off and on, 2025 and 2026 before November."""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
ARGS = sys.argv[1:]
sys.argv = ["study", ARGS[0]]
sys.path.append(str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
import study as S  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

N = 2000
STATS = dict(REC="rec", RECYDS="recyd", RSHATT="car", RSHYDS="rushyd", PASSYDS="passyd")


def main():
    stats, T, g, report = S.load()
    TW = S.team_weeks(T, g, report)
    A = S.actual_map(g)
    F = S.Fit(stats, T, g, report, TW, A, S.old_table(stats, g, T, report))
    layer = S.PL.load_frozen(S.ROOT / "models")
    games = S.read("games.csv")
    games = games[(games.game_type == "REG") & games.season.isin((2025, 2026)) & (games.gameday < S.CUT) & games.spread_line.notna()]
    S.PU.TABLE_DIR = Path(ARGS[1])          # scratch: the committed table is not touched
    cond = B3.GameConditions(WeatherContext(source="none"))
    rows = []
    for (season, week), wk in games.groupby(["season", "week"]):
        S.build_table(F, stats, int(season), int(week))
        roster = DA.roster_asof(layer, stats, int(season), int(week))
        for gm in wk.itertuples():
            out = {}
            for on in ("0", "1"):
                os.environ[S.PU.SWITCH] = on
                out[on] = DA.nfl_game_draws(cond, float(gm.spread_line), float(gm.total_line), gm.home_team, gm.away_team, roster, "g",
                                            datetime(2026, 1, 1, tzinfo=timezone.utc), n=N, contract_cls=dict)["players"]
            for side, team in (("home", gm.home_team), ("away", gm.away_team)):
                for key in set(out["0"]) | set(out["1"]):
                    s, pid, stat = key
                    act = A.get((season, week, team, pid))
                    if s != side or stat not in STATS or act is None:
                        continue
                    rows.append(dict(game=gm.game_id, season=season, stat=STATS[stat], actual=getattr(act, STATS[stat]),
                                     old=out["0"][key].mean() if key in out["0"] else np.nan,
                                     new=out["1"][key].mean() if key in out["1"] else np.nan))
        print(season, week, len(rows), flush=True)
    r = pd.DataFrame(rows)
    res = {}
    for stat, v in r.groupby("stat"):
        b = v.dropna(subset=["old", "new"])
        diff = (b.new - b.actual) ** 2 - (b.old - b.actual) ** 2
        est, lo, hi, p = S.boot(diff.to_numpy(), b.game.to_numpy())
        res[stat] = dict(rows=len(b), games=int(b.game.nunique()), sq_old=float(((b.old - b.actual) ** 2).mean()),
                         sq_new=float(((b.new - b.actual) ** 2).mean()), diff=est, lo=lo, hi=hi, p=p,
                         lean_old=float((b.old - b.actual).mean()), lean_new=float((b.new - b.actual).mean()),
                         only_old=int(v.new.isna().sum()), only_new=int(v.old.isna().sum()))
    safe_out(S.HERE / "sim_grade.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


main()
