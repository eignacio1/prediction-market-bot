"""Step 4: the passing model. Team-game table from play-by-play, point-in-time histories, three small regressions fit on 2017-2021.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/passing.py <data_dir>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import HERE, B, load
from _fence import safe_out
from prediction_market_bot.nfl_engine import passer as PQ

COLS = ["game_id", "season", "week", "posteam", "defteam", "qb_dropback", "pass_attempt", "sack", "qb_scramble", "passer_player_id",
        "rusher_player_id", "passing_yards", "two_point_attempt"]
HL_TEAM, HL_DEF, HL_QB = 6.0, 8.0, 32.0      # games
K_GAMES, K_DEF_ATT, K_QB_ATT, K_QB_DB = 4.0, 150.0, 200.0, 150.0


def passer_games(d: Path) -> pd.DataFrame:
    """One row per (game, team, passer): dropbacks, attempts, sacks, scrambles, passing yards."""
    out = []
    for y in PQ.YEARS:
        p = pd.read_csv(d / f"pbp_{y}.csv.gz", usecols=COLS, low_memory=False)
        p = p[(p.qb_dropback == 1) & (p.two_point_attempt != 1) & p.posteam.notna()].copy()
        p["pid"] = p.passer_player_id.where(p.passer_player_id.notna(), p.rusher_player_id)
        p["att"] = ((p.pass_attempt == 1) & (p.sack != 1)).astype(int)
        p["yards"] = p.passing_yards.fillna(0.0)
        p["team"], p["opp"] = p.posteam.map(B.SS.code), p.defteam.map(B.SS.code)
        out.append(p.groupby(["game_id", "season", "team", "opp", "pid"], as_index=False).agg(
            db=("att", "size"), att=("att", "sum"), sacks=("sack", "sum"), scr=("qb_scramble", "sum"), yards=("yards", "sum")))
    return pd.concat(out, ignore_index=True)


def _ewma(hist: list, hl: float) -> tuple:
    """(weights, stacked values) for the games so far."""
    w = 0.5 ** (np.arange(len(hist))[::-1] / hl)
    return w, np.array(hist, float)


class Histories:
    """Walks games in date order; ``offence`` / ``defence`` / ``thrower`` answer from what came before."""

    def __init__(self, low_ypa: float, low_sr: float, low_scr: float):
        self.low = (low_ypa, low_sr, low_scr)
        self.team: dict = {}
        self.opp: dict = {}
        self.qb: dict = {}
        self.start: dict = {}
        self.league = [33.0 * 200, 34.0 * 200, 2.3 * 200, 7.0 * 34 * 200, 200]     # att, db, sacks, yards, games

    def lg(self) -> dict:
        att, db, sacks, yards, n = self.league
        return {"db": db / n, "ypa": yards / att, "sr": sacks / db}

    def offence(self, team: str, pid: str) -> dict:
        lg = self.lg()
        h = self.team.get(team, [])
        db = lg["db"]
        if h:
            w, x = _ewma(h, HL_TEAM)
            db = float((w @ x + K_GAMES * lg["db"]) / (w.sum() + K_GAMES))
        recent = self.start.get(team, [])[-6:]
        usual = max(set(recent), key=recent.count) if recent else pid
        return {"db": db, "backup": float(pid != usual)}

    def defence(self, opp: str) -> dict:
        lg = self.lg()
        h = self.opp.get(opp, [])
        if not h:
            return {"db": lg["db"], "sr": 0.0, "ypa": 0.0}
        w, x = _ewma(h, HL_DEF)
        db, att, sacks, yards = w @ x
        return {"db": float((db + K_GAMES * lg["db"]) / (w.sum() + K_GAMES)),
                "sr": float((sacks - db * lg["sr"]) / (db + K_QB_DB)),
                "ypa": float((yards - att * lg["ypa"]) / (att + K_DEF_ATT))}

    def thrower(self, pid: str) -> dict:
        lg = self.lg()
        low_ypa, low_sr, low_scr = self.low
        h = self.qb.get(pid, [])
        if not h:
            return {"ypa": low_ypa, "sr": low_sr, "scr": low_scr}
        w, x = _ewma(h, HL_QB)
        db, att, sacks, scr, yards = w @ x
        return {"ypa": float((yards - att * lg["ypa"] + K_QB_ATT * low_ypa) / (att + K_QB_ATT)),
                "sr": float((sacks - db * lg["sr"] + K_QB_DB * low_sr) / (db + K_QB_DB)),
                "scr": float((scr + K_QB_DB * low_scr) / (db + K_QB_DB))}

    def add(self, games: pd.DataFrame, starters: dict) -> None:
        """``games`` = one day's passer rows."""
        for (gid, team, opp), t in games.groupby(["game_id", "team", "opp"]):
            db, att, sacks, yards = t[["db", "att", "sacks", "yards"]].sum()
            self.team.setdefault(team, []).append(float(db))
            self.opp.setdefault(opp, []).append((db, att, sacks, yards))
            self.start.setdefault(team, []).append(starters.get((gid, team), t.sort_values("db").pid.iloc[-1]))
            for k, v in zip(range(5), (att, db, sacks, yards, 1)):
                self.league[k] = self.league[k] * 0.998 + v
        for r in games.itertuples():
            self.qb.setdefault(r.pid, []).append((r.db, r.att, r.sacks, r.scr, r.yards))


def low_experience(pg: pd.DataFrame, upto: int = 2021) -> tuple:
    """(ypa, sack rate) departures from league and the scramble rate, for passers with under 300 career attempts before the game."""
    p = pg.sort_values(["season", "game_id"])
    before = p.groupby("pid").att.cumsum() - p.att
    fit = p[(p.season >= 2017) & (p.season <= upto)]
    low = fit[before.loc[fit.index] < 300]
    return (float(low.yards.sum() / low.att.sum() - fit.yards.sum() / fit.att.sum()),
            float(low.sacks.sum() / low.db.sum() - fit.sacks.sum() / fit.db.sum()), float(low.scr.sum() / low.db.sum()))


def walk(pg: pd.DataFrame, games: pd.DataFrame, named: dict | None = None) -> tuple:
    """(one row per team-game with the inputs as they stood before it and what happened, the histories at the end).
    ``named`` = {(game_id, team): passer} replaces the passer who really started."""
    g = games[games.game_id.isin(set(pg.game_id))]
    starters, meta = {}, []
    for r in g.itertuples():
        for side, sign, other in (("home", 1.0, "away"), ("away", -1.0, "home")):
            team, q = getattr(r, f"{side}_team"), getattr(r, f"{side}_qb_id")
            starters[(r.game_id, team)] = q
            meta.append((r.day, r.game_id, r.season, r.week, team, getattr(r, f"{other}_team"), q, sign * r.spread_line, r.total_line,
                         getattr(r, "game_type", "REG")))
    m = pd.DataFrame(meta, columns=["day", "game_id", "season", "week", "team", "opp", "pid", "margin", "total", "game_type"])
    h = Histories(*low_experience(pg))
    by_game = {k: v for k, v in pg.groupby("game_id")}
    rows = []
    for _, day in m.sort_values("day").groupby("day", sort=True):
        for r in day.itertuples():
            q = (named or {}).get((r.game_id, r.team), r.pid)
            off, dfn, thr = h.offence(r.team, q), h.defence(r.opp), h.thrower(q)
            t = by_game[r.game_id]
            t = t[t.team == r.team]
            mine = t[t.pid == r.pid]
            rows.append(dict(game_id=r.game_id, season=r.season, week=r.week, team=r.team, opp=r.opp, pid=r.pid, named=q,
                             margin=r.margin, total=r.total, o_db=off["db"], backup=off["backup"], d_db=dfn["db"], d_sr=dfn["sr"],
                             d_ypa=dfn["ypa"], q_ypa=thr["ypa"], q_sr=thr["sr"], q_scr=thr["scr"],
                             db=float(t.db.sum()), att=float(t.att.sum()), sacks=float(t.sacks.sum()), yards=float(t.yards.sum()),
                             qb_yards=float(mine.yards.sum()), qb_att=float(mine.att.sum())))
        h.add(pd.concat([by_game[i] for i in day.game_id.unique()]), starters)
    return pd.DataFrame(rows), h


def fit(x: pd.DataFrame, upto: int = 2021) -> dict:
    f = x[(x.season >= 2017) & (x.season <= upto) & x.margin.notna() & x.total.notna()]
    one = np.ones(len(f))

    def ols(cols, y, w, shrink_last=False):
        X = np.column_stack([one, *cols])
        c = np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0]
        if shrink_last:                     # the backup term rests on few games: pulled toward zero by n / (n + 100)
            n = float(cols[-1].sum())
            c[-1] *= n / (n + 100.0)
        return c.tolist()

    return {"dropbacks": ols([f.margin, f.total, f.o_db, f.d_db, f.backup], f.db.to_numpy(), one, True),
            "sack": ols([f.q_sr, f.d_sr, f.margin], (f.sacks / f.db).to_numpy(), f.db.to_numpy()),
            "ypa": ols([f.q_ypa, f.d_ypa, f.total, f.backup], (f.yards / f.att).to_numpy(), f.att.to_numpy(), True)}


def predict(coefs: dict, x: pd.DataFrame) -> tuple:
    out = [PQ.passing_mean(coefs, {"db": r.o_db, "backup": r.backup}, {"db": r.d_db, "sr": r.d_sr, "ypa": r.d_ypa},
                           {"ypa": r.q_ypa, "sr": r.q_sr, "scr": r.q_scr}, r.margin, r.total) for r in x.itertuples()]
    return np.array([a for a, _ in out]), np.array([y for _, y in out])


def main(d: Path) -> None:
    data = load(d)[0]
    pg = passer_games(d)
    pg.to_pickle(safe_out(HERE / "_cache" / "passer_games.pkl"))
    x, _ = walk(pg, data.games)
    coefs = fit(x)
    x["att_hat"], x["yards_hat"] = predict(coefs, x)
    j = x[x.season.isin((2024, 2025, 2026))]
    res = {"coefs": coefs, "low_experience": low_experience(pg), "judge_team_games": len(j),
           "rmse_yards": float(np.sqrt(((j.yards_hat - j.yards) ** 2).mean())),
           "rmse_att": float(np.sqrt(((j.att_hat - j.att) ** 2).mean())),
           "bias_yards": float((j.yards_hat - j.yards).mean())}
    safe_out(HERE / "passing_model.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
