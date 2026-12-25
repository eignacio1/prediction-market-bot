"""W180.3: the shipped winning-margin factors, fitted on every graded game, and written into v4_params.json. judge_games.py fits the
same thing leaving one season out, to grade it. Same board (v3, neutral, tilted to each game's closing spread and total), same prior.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/fit_margin_factor.py <games.csv>"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import judge_games as J  # noqa: E402
from prediction_market_bot.nfl_engine import board_v2 as B2  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402


def main(games_path: str) -> None:
    os.environ["PM_NFL_SIM_V4"] = "off"
    g = C.games(games_path)
    m, t, w = C.support(*B3.simulate(None, 200_000, C.SEED, neutral=True))
    am = np.minimum(np.abs(m), J.TOP).astype(int)
    expected, seen = np.zeros(J.TOP + 1), np.zeros(J.TOP + 1)
    for (line, tot), games in g.groupby(["spread_line", "total_line"]):
        p = B2._tilt(w, m, t, float(line), float(tot))[0]
        expected += len(games) * np.bincount(am, weights=p, minlength=J.TOP + 1)
        for r in games.itertuples():
            seen[min(int(abs(r.home_score - r.away_score)), J.TOP)] += 1
    factor = [round(float(x), 4) for x in (seen + J.PRIOR) / (expected + J.PRIOR)]
    d = json.loads(B3.V4_PATH.read_text())  # ledger-read-ok: the frozen params file committed to git
    d["margin_factor"] = factor
    B3.V4_PATH.write_text(json.dumps(d, separators=(",", ":")))
    print(len(g), "games", factor)


if __name__ == "__main__":
    main(sys.argv[1])
