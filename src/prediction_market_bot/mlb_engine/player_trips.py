"""W180.4: one MLB simulated game with each batter's trips (new layer; frozen engine files are imported, never edited).

Applies: (1) the measured (bases, outs, outcome) table of `team_form_mlb` with per-batter PA, hits, total bases, home runs
and strikeouts kept; (2) a starter is taken out before a later trip with a chance counted from real games by trip, batting
spot, home or away and score margin (the slot keeps batting, so team runs do not change; the starter's stats stop);
(3) home advantage as a per-class factor on the plate-appearance odds; (4) exponential tilting of the joint (home, away)
runs distribution to two fitted means, so every game and team price comes from one distribution.
Does not apply: pinch hitters' own skill, double switches by name, weather, the posted lineup (callers hand in the nine).
"""
from __future__ import annotations

from typing import Dict, Optional

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine.sim import BF_MAX, BF_MIN, BF_SD, MAX_INNINGS
from prediction_market_bot.mlb_engine.team_form_mlb import END, MAXR

TRIPS = (2, 3, 4, 5, 6)        # 6 means sixth or later
K_REMOVAL = 100.0              # at-risk PA of shrinkage of a (trip, spot, home, margin) cell toward (trip, home, margin)
CAP = 25                       # runs per side kept in the joint histogram
_TB = np.array([0, 0, 1, 2, 3, 4, 0], np.int64)


def margin_bucket(m: np.ndarray) -> np.ndarray:
    """Batting side's lead: <=-4, -3..-1, 0, 1..3, >=4."""
    return np.digitize(m, [-3, 0, 1, 4])


def simulate_players(P: np.ndarray, bf_mean: np.ndarray, cum_t: np.ndarray, n: int, seed: int = 0,
                     removal: Optional[np.ndarray] = None) -> Dict[str, np.ndarray]:
    """P[bat_side, ptype, slot, class] as in `sim.simulate`. `removal[trip, spot, home, margin]` is the chance the starter
    is out before that trip given he batted the one before; None keeps every starter in. Batter arrays are (n, 2, 9) and
    hold the STARTER's stats; `pa_all` counts every PA of the spot. Removal uses its own random stream, so with or without
    it the runs are identical."""
    rng = np.random.default_rng(seed)
    rng_rm = np.random.default_rng(seed + 7_000_000_000)
    cum = np.cumsum(P, axis=-1)
    cum[..., -1] = 1.0
    bf_lim = np.clip(np.rint(rng.normal(bf_mean[None, :], BF_SD, size=(n, 2))), BF_MIN, BF_MAX)
    ptr, pas = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    runs, f5 = np.zeros((n, 2), np.int64), np.zeros((n, 2), np.int64)
    done, innings = np.zeros(n, bool), np.zeros(n, np.int64)
    inside = np.ones((n, 2, 9), bool)
    stat = {k: np.zeros((n, 2, 9), np.int16) for k in ("pa", "pa_all", "hits", "tb", "hrs", "ks")}
    for inn in range(1, MAX_INNINGS + 1):
        for s in (0, 1):
            if s == 1 and inn >= 9:
                done |= ~done & (runs[:, 1] > runs[:, 0])
            idx = np.flatnonzero(~done)
            if not idx.size:
                continue
            innings[idx] = inn
            state = np.full(idx.size, 2 * 3 if inn >= 10 else 0)
            while idx.size:
                slot = ptr[idx, s]
                ptype = (pas[idx, s] >= bf_lim[idx, s]).astype(np.int64)
                if removal is not None:
                    trip = stat["pa_all"][idx, s, slot] + 1
                    later = trip >= 2
                    q = removal[np.clip(trip, 2, 6) - 2, slot, s, margin_bucket(runs[idx, s] - runs[idx, 1 - s])]
                    gone = later & inside[idx, s, slot] & (rng_rm.random(idx.size) < q)
                    inside[idx[gone], s, slot[gone]] = False
                cls = np.minimum((rng.random(idx.size)[:, None] > cum[s][ptype, slot]).sum(1), 6)
                out = (rng.random(idx.size)[:, None] > cum_t[state, cls]).sum(1)
                state, scored = out // MAXR, out % MAXR
                runs[idx, s] += scored
                mine = inside[idx, s, slot]
                stat["pa_all"][idx, s, slot] += 1
                stat["pa"][idx, s, slot] += mine
                stat["hits"][idx, s, slot] += mine & (cls >= 2) & (cls <= 5)
                stat["tb"][idx, s, slot] += (_TB[cls] * mine).astype(np.int16)
                stat["hrs"][idx, s, slot] += mine & (cls == 5)
                stat["ks"][idx, s, slot] += mine & (cls == 0)
                ptr[idx, s] = (slot + 1) % 9
                pas[idx, s] += 1
                on = state != END
                if s == 1 and inn >= 9:
                    on &= runs[idx, 1] <= runs[idx, 0]
                idx, state = idx[on], state[on]
        if inn == 5:
            f5 = runs.copy()
        if inn >= 9:
            done |= runs[:, 0] != runs[:, 1]
    tie, flip = runs[:, 0] == runs[:, 1], rng.random(n) < 0.5
    runs[tie & flip, 1] += 1
    runs[tie & ~flip, 0] += 1
    return {"away_runs": runs[:, 0], "home_runs": runs[:, 1], "runs_f5": f5, "innings": innings, **stat}


# ---------------------------------------------------------------- real trips

def batting_pa(pa: pd.DataFrame) -> pd.DataFrame:
    """One row per completed PA with the batting spot (0..8), the trip number, the starter of that spot and the score."""
    d = pa[pa.events != "truncated_pa"].sort_values(["game_pk", "at_bat_number"]).copy()
    d["home"] = (d.inning_topbot == "Bot").astype(int)
    d["spot"] = d.groupby(["game_pk", "home"]).cumcount() % 9
    g = d.groupby(["game_pk", "home", "spot"])
    d["trip"] = g.cumcount() + 1
    d["starter_of_spot"] = g.batter.transform("first")
    return d


def removal_table(b: pd.DataFrame, margin: np.ndarray) -> np.ndarray:
    """removal[trip 2..6, spot, home, margin]: of the starters who took trip k-1, the share not at bat for trip k.
    `b` from `batting_pa`; `margin` is the batting side's lead at the start of each row."""
    d = b.assign(mb=margin_bucket(np.asarray(margin)), own=b.batter == b.starter_of_spot)
    key = ["game_pk", "home", "spot"]
    d["prev_own"] = d.groupby(key).own.shift(1)
    d["still"] = d.groupby(key).own.cummin().astype(bool)
    risk = d[(d.trip >= 2) & (d.prev_own == True)].copy()  # noqa: E712 (object column with NaN)
    risk["t"] = np.clip(risk.trip, 2, 6) - 2
    risk["gone"] = (~risk.still).astype(float)
    cell, pool = np.zeros((2, 5, 9, 2, 5)), np.zeros((2, 5, 2, 5))
    np.add.at(cell[0], (risk.t, risk.spot, risk.home, risk.mb), risk.gone)
    np.add.at(cell[1], (risk.t, risk.spot, risk.home, risk.mb), 1.0)
    pool = cell.sum(axis=2)
    pooled = pool[0] / np.maximum(pool[1], 1.0)
    return (cell[0] + K_REMOVAL * pooled[:, None]) / (cell[1] + K_REMOVAL)


# ---------------------------------------------------------------- home advantage

def home_factor(prepped: pd.DataFrame) -> np.ndarray:
    """(7,) per PA class: sqrt(rate when home bats / rate when away bats), innings 1-8 only (the 9th is picked on score).
    `prepped` from `pa_model.prep` on seasons BEFORE the one being priced."""
    d = prepped[prepped.inning <= 8]
    home = np.bincount(d[d.inning_topbot == "Bot"].cls, minlength=7).astype(float)
    away = np.bincount(d[d.inning_topbot == "Top"].cls, minlength=7).astype(float)
    return np.sqrt((home / home.sum()) / (away / away.sum()))


def apply_home(P: np.ndarray, f: np.ndarray) -> np.ndarray:
    """P[..., bat_side, ptype, slot, class] with bat_side 1 = home: home odds times f, away odds divided by f."""
    w = P.copy()
    w[..., 1, :, :, :] *= f
    w[..., 0, :, :, :] /= f
    return w / w.sum(-1, keepdims=True)


# ---------------------------------------------------------------- one distribution for every game price

def joint_hist(home_runs: np.ndarray, away_runs: np.ndarray) -> np.ndarray:
    h = np.zeros((CAP + 1, CAP + 1))
    np.add.at(h, (np.minimum(home_runs, CAP), np.minimum(away_runs, CAP)), 1.0)
    return h


def tilt(hist: np.ndarray, margin: float, total: float, iters: int = 50) -> np.ndarray:
    """Reweight the joint (home, away) histogram by exp(a*margin + b*total) so its two means are the ones asked."""
    h, a = np.indices(hist.shape)
    x = np.stack([(h - a).ravel(), (h + a).ravel()], axis=1).astype(float)
    p0 = hist.ravel() / hist.sum()
    target, theta = np.array([margin, total], float), np.zeros(2)
    for _ in range(iters):
        w = p0 * np.exp(x @ theta)
        w /= w.sum()
        mean = w @ x
        cov = (x - mean).T @ ((x - mean) * w[:, None])
        step = np.linalg.solve(cov, target - mean)
        theta += np.clip(step, -0.5, 0.5)
        if np.abs(target - mean).max() < 1e-9:
            break
    w = p0 * np.exp(x @ theta)
    return (w / w.sum()).reshape(hist.shape)


def game_prices(dist: np.ndarray) -> Dict[str, float]:
    """Every game and team price from a normalised joint (home, away) runs distribution. Rung units as `board.py`:
    total k = total >= k; spread k = wins by >= k; team total k = scores >= k."""
    h, a = np.indices(dist.shape)
    out = {"home_win": float(dist[h > a].sum()), "away_win": float(dist[a > h].sum())}
    for k in range(5, 15):
        out[f"total_ge_{k}"] = float(dist[h + a >= k].sum())
    for k in range(2, 6):
        out[f"home_by_ge_{k}"] = float(dist[h - a >= k].sum())
        out[f"away_by_ge_{k}"] = float(dist[a - h >= k].sum())
    for k in range(2, 8):
        out[f"home_team_ge_{k}"] = float(dist[h >= k].sum())
        out[f"away_team_ge_{k}"] = float(dist[a >= k].sum())
    return out
