"""Where the pilot misses, on the fitting seasons 2017-18 to 2021-22 (never a judged season). Usage: diagnose.py <NBA_EVENTS>"""
import json

import numpy as np

from data import ROOT, load
from walk import rmse, run, totals

DEV = [2018, 2019, 2020, 2021, 2022]

if __name__ == "__main__":
    g = load(ROOT)
    x = totals(g, run(g, DEV))
    x = x[x.st.astype(str) == "2"].copy()
    miss = x.y - x["T"]
    eff_act = x.y / (2 * x.ps) * 100
    x["poss_miss"] = 2 * (x.ps - x.pa) * x.eff / 100        # possessions (overtime included)
    x["eff_miss"] = 2 * (eff_act - x.eff) * x.ps / 100
    print("games", len(x), "rmse", round(rmse(miss), 3), "lean (actual-pred)", round(miss.mean(), 2))
    print("share of squared miss: possessions %.3f, efficiency %.3f, cross %.3f" % tuple(
        v / np.mean(miss ** 2) for v in ((x.poss_miss ** 2).mean(), (x.eff_miss ** 2).mean(), 2 * (x.poss_miss * x.eff_miss).mean())))
    x["miss"] = miss
    cut = dict(season=x.season, month=x.date.dt.month, overtime=(x.ot > 0), blowout=(x.margin.abs() >= 20), b2b_sides=x.b2b,
               early=(x.gno < 15))
    for name, key in cut.items():
        t = x.groupby(key).agg(n=("miss", "size"), lean=("miss", "mean"), rmse=("miss", rmse), poss=("poss_miss", "mean"),
                               eff=("eff_miss", "mean")).round(2)
        print("\n" + name, "\n", t.to_string())
