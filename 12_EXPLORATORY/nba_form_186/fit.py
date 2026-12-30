"""W186.3: the candidate rules, fitted on 2021-22 and 2022-23 only. Writes FIT.txt.
A settled player = star in SPEC. w = how far expected minutes go back to the season's when below it;
lam = share of a downward form move that still counts. Upward form and everyone else: unchanged."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

import diag
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
S = diag.STATS


def mean(d, s, w, lam, star):
    m = d.min_if + np.where(star, w * np.maximum(d.s_min - d.min_if, 0), 0)
    move = d[f"form_{s}"] + d[f"opp2_{s}"]
    move = np.where(star & (d[f"form_{s}"] < 0), lam * d[f"form_{s}"] + d[f"opp2_{s}"], move)
    return np.maximum(d[f"rate_{s}"] * m, 0.05) * d[f"x1_{s}"] * np.clip(1 + move, 0.85, 1.15)


if __name__ == "__main__":
    d = diag.labels(pd.read_pickle(HERE / "_raw" / "walk_2022_2023.pkl"))
    star = (d.star == "star").to_numpy()
    cold = star & (d.stretch == "cold").to_numpy()
    grid = [(w, lam) for w in (0, .25, .5, .75, 1.0) for lam in (0, .25, .5, .75, 1.0)]
    out = ["squared miss, sum of the four stats each scaled by its own all-row miss at w=0 lam=1; season avg shown last"]
    scale = {s: ((mean(d, s, 0, 1, star) - d[f"y_{s}"]) ** 2)[star].mean() for s in S}
    out.append(f"{'w':>5}{'lam':>5}{'stars':>9}{'cold stars':>12}  cold stars: " + "  ".join(f"{s} miss/bias" for s in S))
    for w, lam in grid:
        err = {s: mean(d, s, w, lam, star) - d[f"y_{s}"] for s in S}
        a = sum(((err[s] ** 2)[star].mean() / scale[s]) for s in S) / 4
        b = sum(((err[s] ** 2)[cold].mean() / scale[s]) for s in S) / 4
        out.append(f"{w:5.2f}{lam:5.2f}{a:9.5f}{b:12.5f}  " +
                   "  ".join(f"{(err[s] ** 2)[cold].mean():.2f}/{err[s][cold].mean():+.2f}" for s in S))
    out.append("season avg cold stars: " + "  ".join(
        f"{((d[f'savg_{s}'] - d[f'y_{s}']) ** 2)[cold].mean():.2f}/{(d[f'savg_{s}'] - d[f'y_{s}'])[cold].mean():+.2f}" for s in S))
    out.append(f"stars {star.sum()}  cold stars {cold.sum()}  stars with a downward points form {(star & (d.form_points < 0)).sum()}")
    for yr in (2022, 2023):
        k = cold & (d.season == yr).to_numpy()
        for w, lam in ((0, 1), (0, 0), (.5, 0), (1, 0)):
            out.append(f"{yr} cold stars n={k.sum()} w={w} lam={lam}: points miss " +
                       f"{((mean(d, 'points', w, lam, star) - d.y_points) ** 2)[k].mean():.2f}")
    safe_out(HERE / "FIT.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
