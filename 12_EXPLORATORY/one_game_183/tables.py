"""The real NBA team and player tables W183.1's fit and one-game script share (2022-26 box files, the 182.7 total)."""
import glob

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import follow_game as FG

S = ["points", "rebounds", "assists", "threes"]


def rd(d):
    return pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + "/*.parquet"))], ignore_index=True)


def mins(s):
    mm = s.astype(str).str.extract(r"^(\d+)(?::(\d+))?").astype(float)
    return mm[0] + mm[1].fillna(0) / 60


def load(player_dir: str, team_dir: str):
    p = rd(player_dir)
    p = p[p.season_type_id.astype(str).isin(["2", "4"])].rename(columns={"rebounds_total": "rebounds", "three_pointers_made": "threes", "team_tricode": "team"})
    p["game_id"] = p.game_id.astype(str).str.zfill(10)
    p["min"] = mins(p.minutes)
    p[S] = p[S].apply(pd.to_numeric, errors="coerce")
    p = p[p["min"] > 0]
    tb = rd(team_dir)
    tb["game_id"] = tb.game_id.astype(str).str.zfill(10)
    tb["pace"] = (tb.field_goals_attempted - tb.rebounds_offensive + tb.turnovers + .44 * tb.free_throws_attempted)
    tm = tb.groupby("game_id").agg(ps=("pace", "mean"), mn=("minutes", lambda x: mins(x).max() / 5))
    tb = tb[["game_id", "team_tricode", "points"]].rename(columns={"team_tricode": "team"}).join(tm, on="game_id")
    tb["pace"] = tb.ps / tb.mn * 48  # both teams' possessions per 48
    s = pd.read_csv("12_EXPLORATORY/nba_joined_run/season_table.csv.gz", dtype={"game_id": str})
    r = pd.read_csv("12_EXPLORATORY/nba_total_182/pred.csv.gz", dtype={"game_id": str})[["game_id", "ship", "full_blend", "pa"]]
    s = s.merge(r, on="game_id")
    e = pd.concat([s.assign(team=s.home, old=(s.eng_total + s.eng_margin) / 2), s.assign(team=s.away, old=(s.eng_total - s.eng_margin) / 2)])
    e["new"] = e.old + (e.full_blend - e.ship) / 2
    e = e[["game_id", "season", "date", "team", "old", "new", "pa"]].merge(tb, on=["game_id", "team"]).sort_values("date")
    gr = e.groupby(["season", "team"])
    e["usual"] = gr.points.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    e["usual_pa"] = gr.pace.transform(lambda x: x.shift().expanding(FG.MIN_GAMES).mean())
    clip = lambda x: x.clip(*FG.CAP)  # noqa: E731
    e["ra"] = clip(e.old / e.usual)
    e["rb"] = clip(e.new / e.usual)
    e["rp"] = clip(e.pa / e.usual_pa)
    e["re"] = clip((e.new / e.pa) / (e.usual / e.usual_pa))
    return p, s, e
