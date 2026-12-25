"""W181.4: log loss at real line heights, reported beside the judge (never the verdict). Run after `run.py judge`.

python lines.py <table_dir>   (reads fitted.pkl; writes LINES.json beside this file)
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (writes stay inside 12_EXPLORATORY)

import numpy as np
import pandas as pd

LINES = dict(points=(10, 15, 20, 25), rebounds=(4, 6, 8, 10), assists=(2, 4, 6, 8), threes=(1, 2, 3, 4),
             rec=(2, 3, 4, 5, 6), recyd=(25, 40, 50, 60, 80), rushyd=(25, 40, 50, 60, 80), passyd=(200, 225, 250, 275))


def main():
    fitted = pickle.load(open(Path(sys.argv[1]) / "fitted.pkl", "rb"))
    out = {}
    for sport, (t, split, m1, m2, _) in fitted.items():
        parts = []
        for stat in sorted(t.stat.unique()):
            s = (t.stat == stat).to_numpy()
            # shape of the price's standardized miss, from the fitting seasons only
            e = np.sort(t.z.to_numpy()[s & np.isin(t.season, split["fit"])])
            J = s & np.isin(t.season, split["judge"])
            y, mu, sd = (t[c].to_numpy(float)[J] for c in ("y", "mu", "sd"))
            shifts = dict(price=None, singles=m1[J], combos=m2[J])
            for line in LINES[stat]:
                cut, hit = (line - 0.5 - mu) / sd, (y >= line).astype(float)
                row = dict(game=t.game.to_numpy()[J])
                for name, m in shifts.items():
                    x = cut if m is None else cut - m + e.mean()
                    p = np.clip(1 - np.searchsorted(e, x, side="right") / len(e), 0.005, 0.995)
                    row[name] = -(hit * np.log(p) + (1 - hit) * np.log(1 - p))
                parts.append(pd.DataFrame(row))
        u = pd.concat(parts)
        g = u.assign(gain=u.singles - u.combos, n=1).groupby("game")[["gain", "n"]].sum().to_numpy()
        w = np.random.default_rng(20261225).multinomial(len(g), np.full(len(g), 1 / len(g)), size=2000)
        draws = (w @ g[:, 0]) / (w @ g[:, 1])
        out[sport] = {k: round(float(u[k].mean()), 6) for k in ("price", "singles", "combos")}
        out[sport].update(quotes=len(u), combos_gain_over_singles=round(float(g[:, 0].sum() / g[:, 1].sum()), 6),
                          lo=round(float(np.quantile(draws, 0.025)), 6), hi=round(float(np.quantile(draws, 0.975)), 6))
    safe_out(Path(__file__).resolve().parent / "LINES.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
