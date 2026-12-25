"""W180.5: point-in-time inputs of every game, once per season. Today's skaters come from the shipped ``team_inputs``; nothing is read from the game
priced except the outcomes kept beside it.

    python3 inputs.py STORE_DIR CACHE_DIR SEASON
"""
import pickle
import sys
from collections import defaultdict
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.nhl_engine.player_usage_nhl import WINDOW  # noqa: E402

BEFORE = pd.Timestamp("2026-11-01", tz="UTC")
LEAGUE_GOALS, HOME_EDGE = 3.05, 1.04


def main(store: str, cache: str, season: int) -> None:
    store = Path(store)
    g = pd.concat([pd.read_parquet(store / f"games_{s}.parquet") for s in (season - 1, season)])
    g = g[g.game_state.isin(["OFF", "FINAL"])]
    g = g.assign(start=pd.to_datetime(g.start_time_utc, utc=True)).sort_values("start")
    start_of = dict(zip(g.game_id.astype("int64"), g.start))
    cols = PL._BOX_COLS + ["position"]
    box = pd.concat([pd.read_parquet(store / f"box_players_{s}.parquet", columns=cols) for s in (season - 1, season)])
    box = box.assign(start=box.game_id.astype("int64").map(start_of)).dropna(subset=["start"]).sort_values("start", kind="stable")
    lg = PL.league_rates(box, season)
    lg_so = PL.shootout_share(store, (season - 1, season), season)
    pos = dict(zip(box.player_id.astype(int), box.position))
    # team goals for / against, game by game (skater goals: shootout never)
    tg = box.groupby(["game_id", "team_id"]).goals.sum()
    hist_t = defaultdict(list)                       # team -> [(start, for, against)]
    for r in g.itertuples():
        for t, o in ((r.home_team_id, r.away_team_id), (r.away_team_id, r.home_team_id)):
            if (r.game_id, t) in tg.index:
                hist_t[t].append((r.start, float(tg[(r.game_id, t)]), float(tg.get((r.game_id, o), 0.0))))
    hist_p = defaultdict(list)                       # pid -> [(start, game_id, team_id, toi_s, sog, goals, assists)]
    for r in box[box["group"] != "goalies"].itertuples():
        hist_p[int(r.player_id)].append((r.start, int(r.game_id), int(r.team_id), r.toi_s, r.sog, r.goals, r.assists))
    out, skipped = [], 0
    starts = box.start.dt.tz_convert(None).to_numpy()
    for r in g[(g.season == season) & (g.game_type == 2) & (g.start < BEFORE)].itertuples():
        cut = r.start - PL.FINAL_AFTER
        past = box.iloc[: int(np.searchsorted(starts, cut.tz_convert(None).to_datetime64(), side="right"))]
        now = box[box.game_id == r.game_id]
        rec = dict(gid=int(r.game_id), season=season, date=str(r.game_date_et)[:10], sides={})
        for side, t in (("home", int(r.home_team_id)), ("away", int(r.away_team_id))):
            try:
                sk, _gl, _n = PL.team_inputs(past, {}, t)
            except LookupError:
                break
            pids = [int(s.pid) for s in sk]
            history = {p: [(h[1], h[2]) for h in hist_p[p] if h[0] <= cut][-WINDOW:] for p in pids}
            last = {p: [h for h in hist_p[p] if h[0] <= cut][-PL.LAST_GAMES:] for p in pids}
            act = now[(now.team_id == t) & (now["group"] != "goalies")]
            a = {int(x.player_id): dict(goals=int(x.goals), assists=int(x.assists), sog=int(x.sog), toi=float(x.toi_s)) for x in act.itertuples()}
            tm = [h for h in hist_t[t] if h[0] <= cut][-40:]
            rec["sides"][side] = dict(team=t, skaters=sk, history=history, actual=a, pos={p: pos.get(p) for p in pids},
                                      toi10={p: float(np.mean([h[3] for h in last[p]])) for p in pids},
                                      ppg10={p: float(np.mean([h[5] + h[6] for h in last[p]])) for p in pids},
                                      gf=(sum(h[1] for h in tm) + 10 * LEAGUE_GOALS) / (len(tm) + 10),
                                      ga=(sum(h[2] for h in tm) + 10 * LEAGUE_GOALS) / (len(tm) + 10))
        if len(rec["sides"]) != 2:
            skipped += 1
            continue
        h, aw = rec["sides"]["home"], rec["sides"]["away"]
        rec["lam"] = {"home": (h["gf"] + aw["ga"]) / 2 * HOME_EDGE * 0.975, "away": (aw["gf"] + h["ga"]) / 2 / HOME_EDGE * 0.975}
        rec["league"] = lg
        rec["p_so"] = lg_so
        out.append(rec)
    with open(safe_out((Path(cache) / f"inputs_{season}.pkl").resolve()), "wb") as fh:
        pickle.dump(out, fh)
    print(season, len(out), "games;", skipped, "skipped; league", round(lg.shooting_pct, 4), [round(x, 3) for x in lg.assist_split], "so", lg_so)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
