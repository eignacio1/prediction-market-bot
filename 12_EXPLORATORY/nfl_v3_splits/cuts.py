"""W148.3: frozen cut points for the v3 matchup-cross splits, from the HISTORICAL matchup book only (seasons 2024-2025, point in time at each
game's week). No logged v3 row is read. Run once; the output is copied into ``decision_trees/nfl_v3_splits.py`` and pinned by a test.

    python3 12_EXPLORATORY/nfl_v3_splits/cuts.py
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine.matchup_book_v3 import load_book  # noqa: E402
from prediction_market_bot.nfl_engine.matchup_cross import MatchupBook  # noqa: E402

SEASONS = (2024, 2025)
tg, info = load_book()
book = MatchupBook(tg)
games = tg[tg.season.isin(SEASONS)].drop_duplicates("game_id")
pass_sum, side_d, n = [], [], 0
for _, g in games.iterrows():
    # team_games rows are per team; each game appears twice, take the (team, opp) pair of the first row as "home"-agnostic: the side split is antisymmetrised below
    s, w, a, b = int(g.season), int(g.week), g.team, g.opp
    xa = [book.cross(s, w, a, b, m) for m in ("pass", "rush", "pressure")]
    xb = [book.cross(s, w, b, a, m) for m in ("pass", "rush", "pressure")]
    pass_sum.append(xa[0] + xb[0])
    side_d.append((xa[0] + xa[1]) - (xb[0] + xb[1]))
    n += 1
pass_sum = np.array(pass_sum)
d = np.array(side_d)
d_sym = np.concatenate([d, -d])                       # each game seen from both sides: symmetric by construction
out = {"book_id": info["book_id"], "seasons": list(SEASONS), "n_games": n,
       "pass_sum_q33": round(float(np.quantile(pass_sum, 1 / 3)), 5), "pass_sum_q67": round(float(np.quantile(pass_sum, 2 / 3)), 5),
       "side_diff_q67": round(float(np.quantile(d_sym, 2 / 3)), 5),
       "pass_sum_sd": round(float(pass_sum.std()), 5), "side_diff_sd": round(float(d_sym.std()), 5)}
safe_out(Path(__file__).with_name("cuts.json")).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps(out, indent=1, sort_keys=True))
