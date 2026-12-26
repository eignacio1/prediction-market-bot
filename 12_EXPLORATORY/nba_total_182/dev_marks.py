"""Fitting seasons only, regular season: the who-plays layer with the oracle's Out marks applied against the run as judged.
Writes DEV_MARKS.json."""
import json
import sys
from pathlib import Path

import model as M
from data import load, safe_out
from lineup import Effects, deltas
from minutes import oracle, players
from walk import rmse, run


def main(root):
    g = load(root)
    played, eff = players(root), Effects(root, g)
    base = run(g, M.DEV, **M.BASE)
    out = {}
    for lab, marks in (("no who plays", None), ("as judged (marks never landed)", False), ("Out marks applied", True)):
        x, res = base, {}
        if marks is not None:
            share, _ = oracle(g, played, marks)
            md = M.features(g, deltas(g, eff, share, played))
            coef = {s: M.fit(base, md, (md.season.isin(M.DEV) & (md.season != s)).values) for s in M.DEV}
            coef.update({s: coef[2022] for s in [2017, *range(2023, 2027)]})
            x = M.adjust(base, md, coef, ("who",))
            all_ = M.fit(base, md, md.season.isin(M.DEV).values)["who"]
            res["coefficients"] = dict(points_for=round(float(all_[0][0]), 3), points_against=round(float(all_[0][1]), 3),
                                       pace=round(float(all_[1][0]), 2))
        y = M.predict(g, x)
        reg = y.st.astype(str) == "2"
        res.update(rmse_all=round(rmse((y.y - y["T"])[reg]), 3), rmse_2022=round(rmse((y.y - y["T"])[reg & (y.season == 2022)]), 3))
        out[lab] = res
    safe_out(Path(__file__).parent / "DEV_MARKS.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1])
