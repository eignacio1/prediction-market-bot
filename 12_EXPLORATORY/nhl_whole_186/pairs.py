"""W186.2 step 5: the links a hockey pair with a player leg rests on, 2025-26, on end-of-game draws (PM_NHL_ENDGAME) against history.

    NHL_EVENTS_DIR=<store> python3 pairs.py CACHE OUT.json N_DRAWS

The method is W181.3's (nhl_181/links.py), unchanged; only the team-goal draws differ. "shipped" = today's draws, "linked" = end-of-game draws.
CACHE is the 180.5 input cache (nhl_player_180), read only.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nhl_181"))
import links as L  # noqa: E402
from prediction_market_bot.nhl_engine import late_game  # noqa: E402

_base = L.S.goals.simulate


def _simulate(lam_h, lam_a, k, p_home_ot, n, seed, tie_odds=1.0, link=0.0):
    if not link:
        return _base(lam_h, lam_a, k, p_home_ot, n, seed, tie_odds)
    return late_game.simulate_endgame(lam_h, lam_a, k, p_home_ot, n, seed, tie_odds)


L.S.goals.simulate = _simulate

if __name__ == "__main__":
    L.main(sys.argv[1], sys.argv[2], sys.argv[3], 1)
