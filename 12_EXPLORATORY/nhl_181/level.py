"""W181.3 comparator: one flat multiplier per event on role_alone's chance, fit on the fit seasons. A star or rookie change has to beat this.

    python3 level.py FIT_BASE.pkl JUDGE_BASE.pkl OUT.pkl
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from _fence import safe_out  # noqa: E402
import players as P  # noqa: E402

fit, judge = pd.read_pickle(sys.argv[1]), pd.read_pickle(sys.argv[2])
grid = np.linspace(0.85, 1.20, 351)
for k, (col, y) in P.STATS.items():
    q, t = fit[col].to_numpy(), y(fit).to_numpy()
    loss = [-np.where(t, np.log(np.clip(q * m, 2e-4, 1 - 2e-4)), np.log1p(-np.clip(q * m, 2e-4, 1 - 2e-4))).mean() for m in grid]
    m = float(grid[int(np.argmin(loss))])
    print(k, "multiplier", round(m, 3))
    judge[col] = np.clip(judge[col] * m, 0, 1 - 2e-4)
judge.to_pickle(safe_out(Path(sys.argv[3]).resolve()))
