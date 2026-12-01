"""H-DEPTH-PAM-8 judged n (W136.2). PRICES ONLY, NO OUTCOME READ: the net of a one-contract bet priced in [0.30, 0.70] has variance
p(1-p) <= 0.25 (sd <= 0.5, a CEILING; costs add none). Rows per game and within-game ICC are the NHL total-ladder grid from
12_EXPLORATORY/pam_splits/judged_n.py (4.0 rows, ICC 0.5), not fitted: no forward NHL row of this split exists. Replace them with
measured values at the first descriptive look; judged n is then RE-DERIVED and the pre-registered row below binds until then.
Usage: PYTHONPATH=src python3 12_EXPLORATORY/pam_nhl/judged_n.py"""
import json
from prediction_market_bot.quant import variance as V

SD, ALPHA, POWER = 0.5, 0.05, 0.80
RPG, ICC, LEAVES, GAMES_PER_SEASON = 4.0, 0.5, 9, 1312
out = {"sd_ceiling": SD, "alpha": ALPHA, "power": POWER, "rows_per_game": RPG, "icc": ICC, "leaves": LEAVES,
       "games_per_regular_season": GAMES_PER_SEASON, "per_leaf": {}}
for e in (0.02, 0.03, 0.05):
    n = V.games_needed(SD, RPG, ICC, e, alpha=ALPHA, power=POWER)
    out["per_leaf"][str(e)] = {"games_per_leaf": round(n), "games_all_leaves": round(n * LEAVES),
                               "seasons_if_games_spread_evenly": round(n * LEAVES / GAMES_PER_SEASON, 1)}
print(json.dumps(out, indent=1))
