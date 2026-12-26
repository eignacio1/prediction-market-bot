import pickle

import numpy as np
import pandas as pd
from scipy.stats import norm

import model as M
from data import ROOT, load
from walk import rmse

OUT = "/Users/earlignacio/.claude/tmp/claude-501/s/805688875439/scratchpad/"
g = load(ROOT)
share, D = pickle.load(open(OUT + "dev_c.pkl", "rb"))
m = M.features(g, D)
r, rp, coef = pickle.load(open(OUT + "dev_d.pkl", "rb"))
pace_only = {s: {"who": c["who"], "rest": (c["rest"][0] * 0, c["rest"][1])} for s, c in coef.items()}
x = M.predict(g, M.adjust(r, m, pace_only, ("who", "rest")))
y = x[x.st.astype(str) == "2"]
e, d = y.y - y["T"], y.season == 2022
print("who+rest on pace only: all %.3f 2021-22 %.3f" % (rmse(e), rmse(e[d])))

# the spread: how wide is this game's total
x = M.predict(g, M.adjust(r, m, coef, ("who",)))
a = M.adjust(r, m, coef, ("who",)).set_index(["game_id", "side"])
pm = (a.xs("home", level=1).eff - a.xs("away", level=1).eff) * a.xs("home", level=1).pa / 100
x["pm"] = x.game_id.map(pm).abs()
g["tr"] = g.threeA / g.field_goals_attempted
g["tr_"] = g.groupby(["season", "team_tricode"]).tr.transform(lambda s: s.shift().ewm(halflife=20, min_periods=1).mean())
x["three"] = x.game_id.map(g.groupby("game_id").tr_.mean())
x["three"] = x.three.fillna(x.three.mean())
x = x.reset_index(drop=True)
e = (x.y - x["T"]).values
ot = (x.ot > 0).values


def nll(e, mean, sd):
    return -norm.logpdf(e, mean, sd)


def fit_spread(tr, te, cols, mix):
    """Log score on ``te`` of a spread fitted on ``tr``: variance linear in ``cols``, with or without the overtime mixture."""
    Z = np.c_[np.ones(len(x))] if not cols else np.c_[np.ones(len(x)), x[cols].values - x[cols].values[tr].mean(0)]
    use = tr & ~ot if mix else tr
    mu = e[use].mean()
    v = (e - mu) ** 2
    c = np.linalg.lstsq(Z[use], v[use], rcond=None)[0]
    sd = np.sqrt(np.clip(Z @ c, 150, None))
    if not mix:
        return nll(e, mu, sd)[te], c, mu
    p, shift = ot[tr].mean(), e[tr & ot].mean() - mu
    mean = e[tr].mean()
    reg = mean - p * shift
    f = (1 - p) * norm.pdf(e, reg, sd) + p * norm.pdf(e, reg + shift, np.sqrt(sd ** 2 + 60))
    return -np.log(f)[te], c, (p, shift, reg)


reg = (x.st.astype(str) == "2").values
for name, cols, mix in (("one width", [], False), ("width by possessions", ["pa"], False),
                        ("width by possessions, threes, closeness", ["pa", "three", "pm"], False),
                        ("overtime mixture, one width", [], True), ("overtime mixture, width by game", ["pa", "three", "pm"], True)):
    s = np.concatenate([fit_spread(reg & (x.season != q).values, reg & (x.season == q).values, cols, mix)[0] for q in M.DEV])
    d, c, extra = fit_spread(reg, reg, cols, mix)
    print("%-42s log score %.5f" % (name, s.mean()), "coef", np.round(c, 2).tolist(), np.round(extra, 3).tolist())
print("overtime rate by predicted margin:", x[reg].groupby(pd.cut(x.pm[reg], [-1, 2, 4, 7, 40])).ot.agg(lambda v: (v > 0).mean()).round(3).tolist())
