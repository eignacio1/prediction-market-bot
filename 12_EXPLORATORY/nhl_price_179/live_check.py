"""W179.3 step 6: does the live module compute what the study computed? ``python3 live_check.py <store>`` writes LIVE_CHECK.md.

Runs ``team_form_nhl.season_results`` as the box would (two seasons, frozen fit) on the finished 2025-26 season and compares it with the
study's residuals and luck. The store's 2025-26 games all tip before the 2026-11-01 seal."""
import sys
from datetime import datetime, timezone

import numpy as np

from common import HERE, safe_out
from form import base_frame
from prediction_market_bot.nhl_engine import frozen as F, team_form_nhl as T


def main(store):
    y, res, luck = base_frame(store)
    y = y.assign(res=res, luck=luck)
    y = y[y.season == 2025].set_index("game_id")
    rows = F.UpcomingRows(store, F.load_frozen(), seasons=[2025, 2026])
    live = T.season_results(rows, 2025, datetime(2026, 7, 1, tzinfo=timezone.utc))
    ids = [r["game_id"] for r in live if r["game_id"] in y.index]
    by = {r["game_id"]: r for r in live}
    dl = np.array([by[g]["luck"] - y.luck[g] for g in ids])
    dr = np.array([by[g]["res"] - y.res[g] for g in ids])
    out = ["# W179.3 step 6: the live module against the study, 2025-26", "",
           f"- games in the study {len(y)}, live rows {len(live)}, matched {len(ids)}",
           f"- luck: largest absolute difference {np.abs(dl).max():.2e} goals",
           f"- margin residual (live uses the frozen fit, the study the other three seasons' fit): mean {dr.mean():+.4f}, "
           f"sd {dr.std():.4f}, largest {np.abs(dr).max():.3f} goals; correlation {np.corrcoef([by[g]['res'] for g in ids], y.res.loc[ids])[0, 1]:.5f}"]
    early = np.array([by[g]["date"] < "2025-12-01" for g in ids])
    out += [f"- residual difference sd before 2025-12-01: {dr[early].std():.4f} ({early.sum()} games); from then on: {dr[~early].std():.4f} ({(~early).sum()} games)",
            "- the check cannot load 2024 (no frozen xG model for it), so 2025-26 opens here without its prior season; on the box the previous season is in the store"]
    safe_out(HERE / "LIVE_CHECK.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
