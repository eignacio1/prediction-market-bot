"""The assembled total: walk-forward base, overtime allowance, who plays, rest, and the level correction.

Coefficients for who plays and rest are fitted on the fitting seasons (leave one season out there; all five for the judged)."""
import numpy as np

from walk import level, run, totals

DEV = [2018, 2019, 2020, 2021, 2022]
BASE = dict(lghl=30)
FLIP = {"home": "away", "away": "home"}


def features(g, D):
    """Per team-game: who-plays deltas and back-to-backs, own and opponent's."""
    f = g[["game_id", "side", "points", "ps", "season", "b2b"]].copy()
    f["do"], f["dd"], f["dp"] = D.T
    o = f[["game_id", "side", "dd", "dp", "b2b"]].assign(side=lambda x: x.side.map(FLIP))
    return f.merge(o, on=["game_id", "side"], suffixes=("", "_o"))


def designs(m):
    """name -> (efficiency columns, pace column) for each layer."""
    return {"who": (m[["do", "dd_o"]].values, (m.dp + m.dp_o).values[:, None]),
            "rest": (m[["b2b", "b2b_o"]].values, (m.b2b + m.b2b_o).values[:, None])}


def fit(r, m, use):
    """Coefficients of one layer on the rows where ``use`` is true: what the base left over."""
    a = m.merge(r[["game_id", "side", "pa", "eff"]], on=["game_id", "side"], how="left")
    re_, rp = (a.points / a.ps * 100 - a.eff).values, (a.ps - a.pa).values
    ok = use & np.isfinite(re_)
    out = {}
    for name, (Xe, Xp) in designs(m).items():
        out[name] = tuple(np.linalg.lstsq(np.c_[np.ones(ok.sum()), X[ok]], y[ok], rcond=None)[0][1:]
                          for X, y in ((Xe, re_), (Xp, rp)))
    return out


def adjust(r, m, coef, which):
    """``coef``: {season: fit()} for the rows' seasons; ``which``: layer names applied."""
    a = r.merge(m[["game_id", "side"]].assign(i=np.arange(len(m))), on=["game_id", "side"])
    ds = designs(m)
    for name in which:
        Xe, Xp = ds[name]
        ke = np.array([coef[s][name][0] for s in m.season.values[a.i]])
        kp = np.array([coef[s][name][1][0] for s in m.season.values[a.i]])
        a["eff"] += (ke * Xe[a.i]).sum(1)
        a["pa"] += kp * Xp[a.i.values, 0]
    return a[r.columns]


def predict(g, r, fb=True):
    x = totals(g, r, True)
    return level(x, 10, 60) if fb else x
