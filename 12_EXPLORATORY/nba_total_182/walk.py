"""Walk forward, one day at a time, on games before that day only: teams' pace and points per possession.

``run`` gives one row per team-game: pa (possessions per 48), eff (points per 100), lg_ot (league overtime periods per game).
Flags turn layers on; with none it is the window's pilot."""
import numpy as np
import pandas as pd

VOL = ("rimA", "midA", "threeA", "ftA")
MAKE = (("rimM", "rimA"), ("midM", "midA"), ("threeM", "threeA"), ("ftM", "ftA"))
PTS = (2.0, 2.0, 3.0, 1.0)
PILOT = dict(hl=45, lam=4, luck=.3, carry=.35, lghl=30, lgcarry=.15, window=420, parts=False, lam_vol=4, lam_make=40,
             make_hl=90)


def design(g):
    teams = sorted(g.team_tricode.unique())
    ix = {t: i for i, t in enumerate(teams)}
    n, m = len(teams), len(g)
    o, d = g.team_tricode.map(ix).values, g.team_tricode_o.map(ix).values
    X = np.zeros((m, 2 * n + 1))
    X[np.arange(m), o] = 1
    X[np.arange(m), n + d] = 1
    X[:, 2 * n] = (g.side == "home").values - .5
    P = np.zeros((m, n))
    P[np.arange(m), o] += 1
    P[np.arange(m), d] += 1
    return X, P


def ridge(X, y, w, lam):
    """Weighted ridge around the weighted mean; returns the coefficients."""
    A = X * w[:, None]
    return np.linalg.solve(A.T @ X + lam * np.eye(X.shape[1]), A.T @ (y - np.average(y, weights=w)))


def run(g, seasons, **kw):
    c = {**PILOT, **kw}
    X, P = design(g)
    day = (g.date - g.date.min()).dt.days.values.astype(float)
    sea = g.season.values
    ps = g.ps.values
    ft = g.ftM.values / np.maximum(g.ftA.values, 1)
    p3 = g.threeM.values / np.maximum(g.threeA.values, 1)
    adj = (2 * (g.field_goals_made - g.threeM) + 3 * g.threeA * (c["luck"] * p3 + (1 - c["luck"]) * .36)
           + g.ftA * (c["luck"] * ft + (1 - c["luck"]) * .78)).values / ps * 100
    raw = g.points.values / ps * 100
    pace, ot = g.pace.values, g.ot.values
    vol = {k: g[k].values / ps * 100 for k in VOL}
    made = {m: g[m].values for m, _ in MAKE}
    att = {a: g[a].values.astype(float) for _, a in MAKE}
    out = []
    for t in np.unique(day[np.isin(sea, seasons)]):
        k = day == t
        b = (day < t) & (day > t - c["window"])
        if b.sum() < 300:
            continue
        s = sea[k][0]
        age = t - day[b]
        same = sea[b] == s
        w = .5 ** (age / c["hl"]) * np.where(same, 1, c["carry"])
        wl = .5 ** (age / c["lghl"]) * np.where(same, 1, c["lgcarry"])
        mp = np.average(pace[b], weights=wl)
        pa = mp + P[k] @ ridge(P[b], pace[b], w, c["lam"])
        lg_raw = np.average(raw[b], weights=wl)
        if not c["parts"]:
            eff = lg_raw + X[k] @ ridge(X[b], adj[b], w, c["lam"])
        else:
            eff = np.zeros(k.sum())
            lg_model = 0.0
            wm = .5 ** (age / c["make_hl"]) * np.where(same, 1, c["carry"])
            for (m, a), v, val in zip(MAKE, VOL, PTS):
                lv = np.average(vol[v][b], weights=wl)
                vk = lv + X[k] @ ridge(X[b], vol[v][b], w, c["lam_vol"])
                na = att[a][b]
                lr = np.sum(made[m][b] * wl) / np.sum(na * wl)
                rate = made[m][b] / np.maximum(na, 1)
                wr = wm * na / na.mean()
                coef = ridge(X[b], rate, wr, c["lam_make"])
                rk = lr + X[k] @ coef
                eff += val * vk * rk
                lg_model += val * lv * lr
            eff += lg_raw - lg_model
        out.append(pd.DataFrame(dict(game_id=g.game_id.values[k], side=g.side.values[k], pa=pa, eff=eff,
                                     lg_ot=np.average(ot[b], weights=.5 ** (age / 400)))))
    return pd.concat(out, ignore_index=True)


def totals(g, r, ot_allow=False):
    """One row per game: T (predicted total), pa, eff, and the truth."""
    m = r.merge(g[["game_id", "side", "points", "pace", "ps", "ot", "season", "date", "season_type_id", "gno", "b2b", "rest",
                   "plus_minus_points"]], on=["game_id", "side"])
    m["pts"] = m.pa * m.eff / 100
    x = m.groupby("game_id").agg(T=("pts", "sum"), pa=("pa", "mean"), eff=("eff", "mean"), lg_ot=("lg_ot", "first"),
                                 y=("points", "sum"), ps=("ps", "mean"), pace=("pace", "mean"), ot=("ot", "first"),
                                 season=("season", "first"), date=("date", "first"), st=("season_type_id", "first"),
                                 gno=("gno", "mean"), b2b=("b2b", "sum"), margin=("plus_minus_points", "first")).reset_index()
    if ot_allow:
        x["T"] *= 1 + x.lg_ot * 5 / 48
    return x


def rmse(e):
    return float(np.sqrt(np.mean(np.square(e))))


def level(x, hl=20, k=60):
    """Add the model's own recent miss on the level: the decayed mean of (actual - predicted) over this season's earlier games,
    shrunk by ``k`` games toward zero."""
    x = x.sort_values(["date", "game_id"]).copy()
    off = np.zeros(len(x))
    day = (x.date - x.date.min()).dt.days.values
    res, sea = (x.y - x["T"]).values, x.season.values
    for t in np.unique(day):
        now = day == t
        b = (day < t) & (sea == sea[now][0])
        if b.any():
            w = .5 ** ((t - day[b]) / hl)
            off[now] = np.sum(w * res[b]) / (w.sum() + k)
    x["T"] += off
    x["offset"] = off
    return x
