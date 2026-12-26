import itertools

import numpy as np

from data import ROOT, load
from walk import level, rmse, run, totals

DEV = [2018, 2019, 2020, 2021, 2022]
g = load(ROOT)


def score(x):
    x = x[x.st.astype(str) == "2"]
    m = x.y - x["T"]
    d = x.season == 2022
    return "all %.3f  2021-22 %.3f  lean %.2f / %.2f" % (rmse(m), rmse(m[d]), m.mean(), m[d].mean())


for lghl, lgcarry in itertools.product((10, 20, 30, 60), (0.02, .15, .5)):
    r = run(g, DEV, lghl=lghl, lgcarry=lgcarry)
    print("lghl", lghl, "lgcarry", lgcarry, "|", score(totals(g, r)), "| +OT", score(totals(g, r, True)))
base = totals(g, run(g, DEV), True)
for hl, k in itertools.product((10, 20, 45, 120), (20, 60, 150)):
    print("feedback hl", hl, "k", k, "|", score(level(base, hl, k)))
