"""Dev seasons, regular season (the basis of layer_c.py) only: what the serving definition costs against the research one. Serving freezes the player effects at the start
of the season and takes the level correction from the walk without who plays (the box keeps no past expected lineups)."""
import json
import sys
from pathlib import Path

import numpy as np

import model as M
from data import load, safe_out
from lineup import Effects, deltas
from minutes import oracle, players
from walk import level, rmse, run, totals


class Frozen:
    def __init__(self, eff, starts):
        self.ids, self.eff, self.starts = eff.ids, eff, starts

    def walk(self, days):
        fits = self.eff.walk(self.starts)
        return {d: fits[s] for d in days for s in [max([x for x in self.starts if x <= d], default=None)] if s in fits}


def main(root):
    g = load(root)
    played = players(root)
    share, _ = oracle(g, played)
    day = (g.date - g.date.min()).dt.days
    starts = sorted(day.groupby(g.season).min())
    base = run(g, M.DEV, **M.BASE)
    out = {}
    for eff_name in ("refit_14d", "frozen_at_start"):
        eff = Effects(root, g)
        md = M.features(g, deltas(g, eff if eff_name == "refit_14d" else Frozen(eff, starts), share, played))
        coef = {s: M.fit(base, md, (md.season.isin(M.DEV) & (md.season != s)).values) for s in M.DEV}
        coef.update({s: coef[2022] for s in range(2023, 2027)})
        coef[2017] = coef[2018]
        adj = totals(g, M.adjust(base, md, coef, ("who",)), True)
        off = level(totals(g, base, True), 10, 60).set_index("game_id").offset
        for lv_name, x in (("level_on_adjusted", level(adj, 10, 60)),
                           ("level_on_plain", adj.assign(T=adj["T"] + adj.game_id.map(off)))):
            out[f"{eff_name}, {lv_name}"] = dict(
                all=round(rmse((x.y - x["T"])[x.st.astype(str) == "2"]), 3),
                s2022=round(rmse((x.y - x["T"])[x.season.isin([2022]) & (x.st.astype(str) == "2")]), 3))
    safe_out(Path(__file__).parent / "SERVING_DEF.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
