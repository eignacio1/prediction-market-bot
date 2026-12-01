"""H-DEPTH-ARCH-1 judged n (W136.1). PRICES ONLY, NO OUTCOME READ, no data file read: the row payoff of a one-contract bet priced
in [0.30, 0.70] has variance p(1-p) <= 0.25 (sd <= 0.5; the cost term adds none), so the sd below is the CEILING (conservative).
Rows per game and within-game ICC are grids, not fitted: no 2026-27 NBA row of these cells exists to fit them on. Replace them
with measured values at the first descriptive look; judged n is then RE-DERIVED and the pre-registered row below is what binds
until then. Usage: PYTHONPATH=src python3 12_EXPLORATORY/archive_intake/judged_n.py"""
import json
from prediction_market_bot.quant import variance as V

SD, ALPHA, POWER = 0.5, 0.05, 0.80
EFFECTS = (0.02, 0.03, 0.05)                 # net $/contract a leaf's arm must clear zero by (the grid is the pre-registration)
GRID = {"game_cells": (1.0, 0.0), "total_ladder": (4.0, 0.5), "props": (6.0, 0.3)}   # (rows per game, ICC)
LEAVES = {"game_cells": 9, "total_ladder": 3, "props": 3}   # side 3x3 tiers | total 3 tiers | player 3 tiers (unknown is counted, never scored); per filter, 2 filters
UNITS_PER_SEASON = {"game_cells": 1230, "total_ladder": 1230, "props": 12300}   # games; props = player-games (ASSUMED ~10 priced per game)
out = {"sd_ceiling": SD, "alpha": ALPHA, "power": POWER, "units_per_regular_season": UNITS_PER_SEASON, "cells": {}}
for k, (rpg, rho) in GRID.items():
    out["cells"][k] = {"unit": "player-game" if k == "props" else "game", "rows_per_game": rpg, "icc": rho, "leaves": LEAVES[k], "per_leaf": {}}
    for e in EFFECTS:
        n = V.games_needed(SD, rpg, rho, e, alpha=ALPHA, power=POWER)
        out["cells"][k]["per_leaf"][str(e)] = {"units_per_leaf": round(n), "units_all_leaves": round(n * LEAVES[k]),
                                               "seasons_if_every_game_lands_in_one_leaf": round(n * LEAVES[k] / UNITS_PER_SEASON[k], 1)}
print(json.dumps(out, indent=1))
