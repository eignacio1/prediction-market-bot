"""W180.3: each cause switched on alone, then all four, against the real games. In-sample tables: it ranks, it does not judge.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/ablate.py <games.csv>"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common as C  # noqa: E402

from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402

N = 60_000


def main(gpath: str) -> None:
    g = C.games(gpath)
    seen = {k: float(((g.home_score - g.away_score).abs() == k).mean()) for k in (3, 6, 7, 10, 14)}
    print("seen      " + "  ".join(f"{k}:{v:.4f}" for k, v in seen.items()), flush=True)
    for label, parts in [("v3", None), ("clock", ("clock",)), ("fourth", ("fourth",)), ("two", ("two",)), ("ot", ("ot",)),
                         ("all", B3.V4_PARTS)]:
        h, a = B3.simulate(None, N, C.SEED, neutral=True, v4=None if parts is None else B3.V4(B3.v4_tables(), parts))
        w = C.draw_weights(h, a, g)
        m = np.abs(h.astype(int) - a)
        print(f"{label:9s} " + "  ".join(f"{k}:{w[m == k].sum():.4f}" for k in (3, 6, 7, 10, 14)), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
