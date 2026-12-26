import pickle

import numpy as np

from data import ROOT, load
from lineup import Effects, deltas
from minutes import oracle, players
from walk import level, rmse, run, totals

DEV = [2018, 2019, 2020, 2021, 2022]
OUT = "/Users/earlignacio/.claude/tmp/claude-501/s/805688875439/scratchpad/"
g = load(ROOT)
played = players(ROOT)
share, _ = oracle(g, played)
D = deltas(g, Effects(ROOT, g), share, played)
pickle.dump((share, D), open(OUT + "dev_c.pkl", "wb"))
gd = g[["game_id", "side", "points", "ps", "season"]].copy()
gd["do"], gd["dd"], gd["dp"] = D.T
opp = gd[["game_id", "side", "dd", "dp"]].copy()
opp["side"] = opp.side.map({"home": "away", "away": "home"})
gd = gd.merge(opp, on=["game_id", "side"], suffixes=("", "_o"))
r = run(g, DEV, lghl=10)
m = r.merge(gd, on=["game_id", "side"])
m["re"] = m.points / m.ps * 100 - m.eff
m["rp"] = m.ps - m.pa            # includes overtime; its mean is left out of the fit
Xe = m[["do", "dd_o"]].values
Xp = (m.dp + m.dp_o).values[:, None]
coef = {}
adj = r.set_index(["game_id", "side"]).copy()
for s in DEV + ["all"]:
    tr = (m.season != s).values
    ke = np.linalg.lstsq(np.c_[np.ones(tr.sum()), Xe[tr]], m.re.values[tr], rcond=None)[0][1:]
    kp = np.linalg.lstsq(np.c_[np.ones(tr.sum()), Xp[tr]], m.rp.values[tr], rcond=None)[0][1:]
    coef[s] = (ke, kp)
    print(s, "points-for, points-against", ke.round(2), "pace", kp.round(2))
print("sd of the deltas", np.std(Xe, axis=0).round(2), np.std(Xp).round(3))


def apply(which):
    a = r.merge(m[["game_id", "side"]].assign(i=np.arange(len(m))), on=["game_id", "side"])
    ke = np.array([coef[s][0] for s in m.season])[a.i.values]
    kp = np.array([coef[s][1][0] for s in m.season])[a.i.values]
    a["eff"] += which[0] * (ke * Xe[a.i.values]).sum(1)
    a["pa"] += which[1] * kp * Xp[a.i.values, 0]
    return a[r.columns]


for name, which in (("no players", (0, 0)), ("points only", (1, 0)), ("pace only", (0, 1)), ("both", (1, 1))):
    x = totals(g, apply(which), True)
    for lab, y in (("", x), ("+fb", level(x, 10, 60))):
        y = y[y.st.astype(str) == "2"]
        e, d = y.y - y["T"], y.season == 2022
        print(name, lab, "all %.3f 2021-22 %.3f" % (rmse(e), rmse(e[d])), flush=True)
pickle.dump(coef, open(OUT + "coef_c.pkl", "wb"))
