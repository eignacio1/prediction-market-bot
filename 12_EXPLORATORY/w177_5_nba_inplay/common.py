"""W177.5: per-game on-floor grids from the NBA event store (regulation only, one sample every STEP seconds).

A team-game is ``dict(gid, date, season, side, team, pids, on[players x N], fouls[players x N], start[players], dressed, out, margin[N])``.
"""
from __future__ import annotations

from collections import defaultdict, deque
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/exp_output/NBA_FLOOR/events/raw")
STEP = 30
N = 2880 // STEP
TYPES = ["regular-season", "playoffs", "play-in", "nba-cup"]
USUAL_GAMES = 10


def read(source: str, season: int, cols=None) -> pd.DataFrame:
    return pd.read_parquet(RAW / source / f"{source if source != 'pbp' else 'pbp'}_{season}.parquet", columns=cols)


def season_games(season: int):
    """Yield per game, in date order: (meta, home, away) team-game dicts."""
    sch = read("schedule", season)
    sch = sch[sch.season_type.isin(TYPES)]
    meta = {r.game_id: (str(r.game_date)[:10], int(r.home_team_id)) for r in sch.itertuples()}
    pbp = read("pbp", season, ["game_id", "order_index", "period", "seconds_remaining", "score_home", "score_away",
                               "person_id", "player_fouls", "is_foul", "is_substitution"])
    lu = read("lineups", season)
    cols = [f"{s}_player_{i}" for s in ("home", "away") for i in range(1, 6)]
    m = pbp.merge(lu[["game_id", "order_index"] + cols], on=["game_id", "order_index"], how="inner")
    m = m[(m.period <= 4) & m.game_id.isin(meta)]
    box = {g: d for g, d in read("player_box", season).groupby("game_id")}
    for gid, g in sorted(m.groupby("game_id"), key=lambda kv: (meta[kv[0]][0], kv[0])):
        if gid not in box:
            continue
        g = g.sort_values("order_index")
        date, home_id = meta[gid]
        elapsed = ((g.period - 1) * 720 + 720 - g.seconds_remaining).to_numpy(float)
        period = g.period.to_numpy()
        plays = ~g.is_substitution.to_numpy(bool)
        fives = np.nan_to_num(g[cols].to_numpy(float)).astype(np.int64)
        # sample k is the middle of its interval: the five that produced the next play of that period
        rows = np.empty(N, int)
        for k in range(N):
            t, p = k * STEP + STEP / 2, k * STEP // 720 + 1
            idx = np.flatnonzero((period == p) & plays)
            if idx.size == 0:
                break
            j = np.searchsorted(elapsed[idx], t, side="left")
            rows[k] = idx[min(j, idx.size - 1)]
        else:
            hs = pd.to_numeric(g.score_home, errors="coerce").ffill().fillna(0).to_numpy(float)
            as_ = pd.to_numeric(g.score_away, errors="coerce").ffill().fillna(0).to_numpy(float)
            times = np.arange(N) * STEP
            last = np.clip(np.searchsorted(elapsed, times, side="right") - 1, 0, None)
            margin = (np.maximum.accumulate(hs) - np.maximum.accumulate(as_))[last]
            margin[0] = 0
            b = box[gid]
            fouls = g[g.is_foul.astype(bool) & g.player_fouls.notna()]
            ft = ((fouls.period - 1) * 720 + 720 - fouls.seconds_remaining).to_numpy(float)
            sides = []
            for side, s in (("home", 0), ("away", 5)):
                bs = b[(b.team_id == home_id) if side == "home" else (b.team_id != home_id)]
                if bs.empty:
                    break
                five = fives[rows][:, s:s + 5]
                dressed = [int(x) for x in bs.person_id]
                pids = sorted(set(dressed) | set(np.unique(five).tolist()) - {0})
                ix = {p: i for i, p in enumerate(pids)}
                on = np.zeros((len(pids), N), np.int8)
                for k in range(N):
                    for p in five[k]:
                        if p in ix:
                            on[ix[p], k] = 1
                nf = np.zeros((len(pids), N), np.int8)
                for t, pid, n in zip(ft, fouls.person_id.to_numpy(), fouls.player_fouls.to_numpy()):
                    i = ix.get(int(pid))
                    if i is not None:
                        k = min(N, int(t // STEP) + 1)
                        nf[i, k:] = np.maximum(nf[i, k:], int(n))
                comment = {int(r.person_id): str(r.comment or "") for r in bs.itertuples()}
                out = {p for p in dressed if on[ix[p]].sum() == 0 and comment[p] and "Coach" not in comment[p]}
                starters = [int(r.person_id) for r in bs.itertuples() if str(r.position or "").strip()]
                sides.append(dict(gid=gid, date=date, season=season, side=side, team=str(bs.team_tricode.iloc[0]),
                                  team_id=int(bs.team_id.iloc[0]), pids=pids, on=on, fouls=nf, out=out,
                                  starters=starters, margin=margin if side == "home" else -margin))
            if len(sides) == 2:
                yield dict(gid=gid, date=date), sides[0], sides[1]


class Usual:
    """A player's share of the team's time over its last USUAL_GAMES games of the season, before tonight."""

    def __init__(self):
        self.games = defaultdict(lambda: deque(maxlen=USUAL_GAMES))

    def shares(self, tg: dict):
        past = self.games[tg["team"]]
        if len(past) < 3:
            return None
        tot = defaultdict(float)
        for g in past:
            for p, v in g.items():
                tot[p] += v
        return {p: v / len(past) for p, v in tot.items()}

    def add(self, tg: dict):
        self.games[tg["team"]].append({p: float(v) / N for p, v in zip(tg["pids"], tg["on"].sum(axis=1))})
