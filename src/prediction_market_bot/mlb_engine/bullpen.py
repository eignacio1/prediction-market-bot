"""W160.3-A: bullpen fatigue, point-in-time, as an availability cut on the relief corps (ADR-0073, ADR-0075).

Applies: for a game on date D and the fielding team T, the load on T's relievers (every pitcher who is not that game's starter)
over the calendar days D-1..D-3 counted STRICTLY before D: `pitches_3d` (pitches thrown by relievers) and `b2b` (relievers who
pitched on BOTH D-1 and D-2, i.e. back-to-back use). `fit_tired` measures, on a training window only, how the relief class
rates differ between heavily and lightly loaded bullpens (the "tired" shift `delta`, a class-rate difference that sums to
zero, shrunk toward 0 by `K_FATIGUE` PA) and the load scale (`load_lo`, `load_hi`) that maps a load to an unavailability
`u` in [0, 1]. `sim.simulate(..., pen_u, P_tired)` then lets each relief PA be handled by an arm at the tired rates with
probability `u` (otherwise the team's normal relief rates): the mean is the linear mixture P_pen + u * delta, the draw-level
structure is a coin per PA, and with `pen_u=None` the simulation is bit-identical to before.
Does not apply: per-reliever identity (the corps is one pool, as in `pa_model`), leverage and closer usage, days rest beyond
three, travel, a relief load carried by an opener or a bulk-innings starter (a starter is the pitcher on the first pitch of the
game, as `store.games` defines him), and doubleheader splitting within one date (both games see the same prior days).
Constants (K_FATIGUE, the load quantiles) are set before any look; the shift is fit on PA before the held-out season.
"""
from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine.pa_model import NC

K_FATIGUE = 4000.0   # PA of shrinkage of the tired-minus-rested class rate difference toward zero
LO_Q, HI_Q = 0.25, 0.75   # load quantiles that anchor "rested" and "tired" on the training window
WINDOW_DAYS = 3


def reliever_days(pitches: pd.DataFrame, games: pd.DataFrame) -> pd.DataFrame:
    """One row per (fielding team, date, reliever) with pitches thrown. `pitches` needs game_pk, game_date, pitcher,
    inning_topbot, home_team, away_team; `games` needs game_pk, home_starter, away_starter."""
    p = pitches[["game_pk", "game_date", "pitcher", "inning_topbot", "home_team", "away_team"]].copy()
    p["team"] = np.where(p["inning_topbot"] == "Top", p["home_team"], p["away_team"])   # fielding team pitches
    st = pd.concat([games[["game_pk", "home_starter"]].rename(columns={"home_starter": "pitcher"}),
                    games[["game_pk", "away_starter"]].rename(columns={"away_starter": "pitcher"})])
    st["_st"] = True
    p["pitcher"] = p["pitcher"].astype("int64")
    st = st.dropna(subset=["pitcher"]).astype({"pitcher": "int64"})
    p = p.merge(st, on=["game_pk", "pitcher"], how="left")
    p = p[p["_st"].isna()]
    return p.groupby(["team", "game_date", "pitcher"]).size().rename("pitches").reset_index()


def load_before(rel_days: pd.DataFrame, teams, dates, window: int = WINDOW_DAYS) -> Tuple[np.ndarray, np.ndarray]:
    """(pitches_3d, b2b) per (team, date) for D-1..D-window strictly before D. Teams with no rows get zeros."""
    rd = rel_days.copy()
    rd["game_date"] = pd.to_datetime(rd["game_date"])
    q = pd.DataFrame({"team": list(teams), "game_date": pd.to_datetime(list(dates))})
    q["_q"] = np.arange(len(q))
    pit = np.zeros(len(q))
    for k in range(1, window + 1):
        day = rd.assign(game_date=rd["game_date"] + pd.Timedelta(days=k))      # a pitch on D-k lands on date D
        m = q.merge(day.groupby(["team", "game_date"])["pitches"].sum().rename("x").reset_index(), on=["team", "game_date"], how="left")
        pit += m.sort_values("_q")["x"].fillna(0.0).to_numpy()
    d1 = rd.assign(game_date=rd["game_date"] + pd.Timedelta(days=1))[["team", "game_date", "pitcher"]]
    d2 = rd.assign(game_date=rd["game_date"] + pd.Timedelta(days=2))[["team", "game_date", "pitcher"]]
    both = d1.merge(d2, on=["team", "game_date", "pitcher"]).groupby(["team", "game_date"]).size().rename("b").reset_index()
    m = q.merge(both, on=["team", "game_date"], how="left").sort_values("_q")
    return pit, m["b"].fillna(0.0).to_numpy()


def load_index(pitches_3d: np.ndarray, b2b: np.ndarray) -> np.ndarray:
    """One load number: pitches over three days plus 25 per back-to-back reliever (a fixed prior weight, set before any look)."""
    return np.asarray(pitches_3d, float) + 25.0 * np.asarray(b2b, float)


def relief_pa_with_load(pa: pd.DataFrame, games: pd.DataFrame, rel_days: pd.DataFrame) -> pd.DataFrame:
    """Relief PA (class 0..6) each carrying the fielding team's load index for its game date."""
    from prediction_market_bot.mlb_engine.pa_model import prep
    d = prep(pa)
    st = pd.concat([games[["game_pk", "home_starter"]].rename(columns={"home_starter": "pitcher"}),
                    games[["game_pk", "away_starter"]].rename(columns={"away_starter": "pitcher"})]).dropna()
    st["pitcher"] = st["pitcher"].astype("int64")
    st["_st"] = True
    d["pitcher"] = d["pitcher"].astype("int64")
    d = d.merge(st, on=["game_pk", "pitcher"], how="left")
    d = d[d["_st"].isna()].copy()
    keys = d[["fld", "game_date"]].drop_duplicates().reset_index(drop=True)
    p3, b2 = load_before(rel_days, keys["fld"], keys["game_date"])
    keys["load"] = load_index(p3, b2)
    return d.merge(keys, on=["fld", "game_date"], how="left")


def fit_tired(rel_pa: pd.DataFrame, k: float = K_FATIGUE) -> Dict[str, object]:
    """Training-window fit. Returns delta (NC,) = shrunk (rate in the loaded quartile - rate in the rested quartile), the load
    anchors, and the PA counts behind each. delta sums to zero. No loaded/rested contrast -> delta = 0."""
    ld = rel_pa["load"].to_numpy()
    lo, hi = float(np.quantile(ld, LO_Q)), float(np.quantile(ld, HI_Q))
    rest, tired = rel_pa[rel_pa["load"] <= lo], rel_pa[rel_pa["load"] >= hi]
    cr = np.bincount(rest["cls"].to_numpy(), minlength=NC).astype(float)
    ct = np.bincount(tired["cls"].to_numpy(), minlength=NC).astype(float)
    if hi <= lo or cr.sum() == 0 or ct.sum() == 0:
        return {"delta": np.zeros(NC), "load_lo": lo, "load_hi": hi, "n_rest": int(cr.sum()), "n_tired": int(ct.sum())}
    base = (cr + ct) / (cr + ct).sum()
    rr = (cr + k * base) / (cr.sum() + k)
    rt = (ct + k * base) / (ct.sum() + k)
    return {"delta": rt - rr, "load_lo": lo, "load_hi": hi, "n_rest": int(cr.sum()), "n_tired": int(ct.sum())}


def unavailability(load: np.ndarray, load_lo: float, load_hi: float) -> np.ndarray:
    """u in [0, 1]: 0 at or below the rested anchor, 1 at or above the loaded anchor, linear between."""
    if load_hi <= load_lo:
        return np.zeros(np.shape(load))
    return np.clip((np.asarray(load, float) - load_lo) / (load_hi - load_lo), 0.0, 1.0)


def tired_rates(P_pen: np.ndarray, delta: np.ndarray) -> np.ndarray:
    """P_pen (..., NC) + delta, floored at a tiny positive and renormalised: the rates a tired arm throws."""
    t = np.maximum(P_pen + delta, 1e-6)
    return t / t.sum(-1, keepdims=True)
