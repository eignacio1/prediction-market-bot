"""Fixed opp_dev tercile cut points for H-DEPTH-PAM-6, from seasons 2020-2025 only (W133.3). Uses the frozen model's own
defense_games / _shrunk / league_priors definitions. Reads passing yards allowed (past-game data), no 2026 row, no Kalshi row.
Usage: PYTHONPATH=src python3 12_EXPLORATORY/pam_nfl/opp_dev_cuts.py CACHE_DIR"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out
import numpy as np, pandas as pd
from prediction_market_bot.pregame_shadow import passyds_model as M

cache = Path(sys.argv[1]); cache.mkdir(parents=True, exist_ok=True)
fr = [pd.read_parquet(M._fetch(f"{M._BASE}/stats_player/stats_player_week_{y}.parquet", cache / f"w{y}.parquet", None)) for y in range(2018, 2026)]
ws = pd.concat(fr, ignore_index=True); ws = ws[ws["season_type"] == "REG"]
sched = pd.read_parquet(M._fetch(f"{M._BASE}/schedules/games.parquet", cache / "games.parquet", None))
qg, dg = M.qb_games(ws, sched), M.defense_games(ws, sched)
vals = []
for r in dg[(dg["gameday"] >= "2020-09-01") & (dg["gameday"] < "2026-03-01")].itertuples():
    pq, pdv = M.league_priors(qg, dg, r.gameday)
    dh = dg[(dg["opponent_team"] == r.opponent_team) & (dg["gameday"] < r.gameday)]
    if len(dh):
        vals.append(M._shrunk(dh["passing_yards"].to_numpy(float), pdv) - pdv)
lo, hi = np.quantile(vals, [1 / 3, 2 / 3])
out = {"fit_seasons": "2020-2025", "n": len(vals), "opp_soft_above": round(float(hi), 4), "opp_stiff_below": round(float(lo), 4),
       "rule": "opp_dev >= opp_soft_above -> opp_soft (defense allows more passing yards); <= opp_stiff_below -> opp_stiff; else opp_mid"}
safe_out(Path(__file__).with_name("opp_dev_cuts.json")).write_text(json.dumps(out, indent=1))
print(out)
