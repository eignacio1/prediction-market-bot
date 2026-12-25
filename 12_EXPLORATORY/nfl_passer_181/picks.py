"""The passer prior, the start picks and 180.2's data with both swapped in. Used by the rating and passing studies and the rebuild."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from common import HERE, B
from prediction_market_bot.nfl_engine import passer as PQ

PRIOR_UNDER = 400       # the prior is fit on passers with fewer weighted dropbacks than this: the ones it is used on


def season_of(day) -> int:
    return day.year if day.month >= 3 else day.year - 1


def fit_prior(data, src, upto: int = 2021) -> list:
    """EPA a dropback on draft round, experience and age, over passer-games by men with little history, weighted by dropbacks."""
    q = data.qb.sort_values("day")
    q = q.assign(before=q.groupby("pid")["size"].cumsum() - q["size"])
    q = q[(q.season >= 2017) & (q.season <= upto) & (q.before < PRIOR_UNDER)]
    X = np.array([PQ.prior_row(src.players.get(p, {}), s) for p, s in zip(q.pid, q.season)])
    w = q["size"].to_numpy(float)
    y = q["sum"].to_numpy() / w
    return np.linalg.lstsq(X * np.sqrt(w)[:, None], y * np.sqrt(w), rcond=None)[0].tolist()


def values(data, src, coefs: list, day, prior_n: float, hl_q: float) -> tuple:
    q = data.qb[data.qb.day < day]
    age = (day - q.day).dt.days.to_numpy()
    w = 0.5 ** (age / hl_q)
    n = np.bincount(q.pi, weights=w * q["size"].to_numpy(), minlength=len(data.qb_i))
    s = np.bincount(q.pi, weights=w * q["sum"].to_numpy(), minlength=len(data.qb_i))
    recent = q[age <= 730]
    league = float(recent["sum"].sum() / recent["size"].sum())
    season = season_of(day)
    ids = set(data.qb_i) | set(src.players)
    vals = {}
    for p in ids:
        i = data.qb_i.get(p)
        vals[p] = PQ.GR.qb_value(0.0 if i is None else s[i], 0.0 if i is None else n[i],
                                 PQ.prior_epa(src.players.get(p, {}), season, coefs), prior_n, league, B.PER_GAME)
    unknown = PQ.GR.qb_value(0.0, 0.0, PQ.prior_epa({}, season, coefs), prior_n, league, B.PER_GAME)
    return vals, unknown


def candidates(data, src, team: str, season: int, week: int, day) -> dict:
    st = data.stakes_states(season, week, day)
    return src.candidates(team, season, week, day, bool(st) and st.get(team) in PQ.GR.DEAD)


def start_probs(data, src, team, season, week, day) -> dict:
    beta = json.loads((HERE / "start_results.json").read_text())["beta"]
    return PQ.start_probs(candidates(data, src, team, season, week, day), beta)


class Named:
    """180.2's Data with the start model's pick as the expected starter."""

    def __init__(self, data, src):
        self.probs: dict = {}

        def starter(team, day, season, week, kick):
            p = self.probs.get((team, day))
            if p is None:
                p = self.probs[(team, day)] = start_probs(data, src, team, season, week, day)
            if not p:
                return None, "no candidate"
            return max(p, key=p.get), "start model"

        data.starter = starter
