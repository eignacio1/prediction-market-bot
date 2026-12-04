"""W142.3: equality proof of the dated matchup book v3 against the live snapshot (nfl_team_games.csv), and what the differences do to the v3 inputs.

usage: python3 scripts/nfl_matchup_book_v3_proof.py [--book data/nfl/matchup_book_v3]
Compares every (season, week, game, team) the live snapshot holds. Exact columns must match exactly; the EPA-derived columns are reported, not
asserted: nflverse re-released the 2022-2025 play-by-play after the snapshot was built, so they are expected to differ (see the handoff)."""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nfl_engine import matchup_book_v3 as mb  # noqa: E402
from prediction_market_bot.nfl_engine.matchup_cross import MatchupBook  # noqa: E402

LIVE = ROOT / "src/prediction_market_bot/decision_trees/filter_data/nfl_team_games.csv"


def compare(new: pd.DataFrame, old: pd.DataFrame) -> dict:
    key = ["season", "week", "game_id", "team"]
    m = old.merge(new, on=key, how="outer", suffixes=("_o", "_n"), indicator=True)
    both = m[m._merge == "both"]
    out = {"old_rows": len(old), "matched": len(both), "old_only": int((m._merge == "left_only").sum()),
           "new_only": int((m._merge == "right_only").sum()),
           "opp_mismatch": int((both.opp_o != both.opp_n).sum()), "game_date_mismatch": int((both.game_date_o != both.game_date_n).sum())}
    for c in ("pass_n", "rush_n", "pressured", "pass_epa", "rush_succ"):
        out[f"{c}_rows_differing"] = int(((both[c + "_o"] - both[c + "_n"]).abs() > 1e-9).sum())
    out["pass_epa_per_play_corr"] = float(np.corrcoef(both.pass_epa_o / both.pass_n_o, both.pass_epa_n / both.pass_n_n)[0, 1])
    old_k = old[old.game_id.isin(both.game_id)]
    new_k = new[new.game_id.isin(old.game_id)]
    bo, bn = MatchupBook(old_k), MatchupBook(new_k)
    season, week = int(old.season.max()), int(old[old.season == old.season.max()].week.max()) + 1
    teams = sorted(set(old[old.season == season].team))
    for k in ("pass", "rush", "pressure"):
        d = np.array([bn.cross(season, week, a, b, k) - bo.cross(season, week, a, b, k) for a in teams for b in teams if a != b])
        sd = np.std([bo.cross(season, week, a, b, k) for a in teams for b in teams if a != b])
        out[f"cross_{k}_abs_shift_median"], out[f"cross_{k}_abs_shift_max"], out[f"cross_{k}_old_sd"] = (float(np.median(np.abs(d))), float(np.abs(d).max()), float(sd))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", default=str(mb.BOOK_DIR))
    a = ap.parse_args(argv)
    new, info = mb.load_book(Path(a.book))
    for k, v in {**info, **compare(new, pd.read_csv(LIVE))}.items():
        print(f"{k}: {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
