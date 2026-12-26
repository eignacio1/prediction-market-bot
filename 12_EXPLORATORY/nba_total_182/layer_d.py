import pickle
import sys

import numpy as np
from scipy.stats import norm

import model as M
from data import ROOT, load
from walk import rmse, run

OUT = "/Users/earlignacio/.claude/tmp/claude-501/s/805688875439/scratchpad/"
g = load(ROOT)
share, D = pickle.load(open(OUT + "dev_c.pkl", "rb"))
m = M.features(g, D)
r = run(g, M.DEV, **M.BASE)
rp = run(g, M.DEV, **M.BASE, parts=True, lam_make=15)
half = r.merge(rp[["game_id", "side", "eff"]], on=["game_id", "side"], suffixes=("", "_p"))
half["eff"] = (half.eff + half.eff_p) / 2
half = half[r.columns]
coef = {s: M.fit(r, m, (m.season != s).values & m.season.isin(M.DEV).values) for s in M.DEV}


def score(name, base, which):
    x = M.predict(g, M.adjust(base, m, coef, which))
    x = x[x.st.astype(str) == "2"]
    e, d = x.y - x["T"], x.season == 2022
    print(name, "all %.3f 2021-22 %.3f lean %.2f / %.2f" % (rmse(e), rmse(e[d]), e.mean(), e[d].mean()), flush=True)
    return x


score("base", r, ())
score("who", r, ("who",))
score("rest", r, ("rest",))
score("who+rest", r, ("who", "rest"))
score("who+half parts", half, ("who",))
score("who+rest+half parts", half, ("who", "rest"))
print("rest coefficients by held-out season:", {s: (c["rest"][0].round(2).tolist(), c["rest"][1].round(2).tolist()) for s, c in coef.items()})
pickle.dump((r, rp, coef), open(OUT + "dev_d.pkl", "wb"))
