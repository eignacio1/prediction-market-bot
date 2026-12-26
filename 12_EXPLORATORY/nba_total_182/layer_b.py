from data import ROOT, load
from walk import level, rmse, run, totals

DEV = [2018, 2019, 2020, 2021, 2022]
g = load(ROOT)


def score(x):
    x = x[x.st.astype(str) == "2"]
    m = x.y - x["T"]
    d = x.season == 2022
    return "all %.3f  2021-22 %.3f  lean %.2f / %.2f" % (rmse(m), rmse(m[d]), m.mean(), m[d].mean())


def show(name, **kw):
    x = totals(g, run(g, DEV, **kw), True)
    print(name, "|", score(x), "| +fb", score(level(x, 10, 60)), flush=True)


show("lghl10 whole", lghl=10)
show("lghl30 whole", lghl=30)
for lv, lm, mh in ((4, 40, 90), (10, 80, 180), (4, 15, 90), (6, 40, 45)):
    show(f"parts vol{lv} make{lm} hl{mh}", parts=True, lam_vol=lv, lam_make=lm, make_hl=mh, lghl=10)
