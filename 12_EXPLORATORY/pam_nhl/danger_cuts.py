"""H-DEPTH-PAM-8: freeze the opposing shot-danger tercile cut points on 2025-26 ONLY (profile dated 2026-06-01, <= fit cutoff).
Team danger mix = TOI-weighted mean danger_share of a team's top 12 forwards by window TOI (team = the player's last 2025-26 team).
No price, no settlement, no 2026-27 row is read. Usage: PYTHONPATH=src python3 12_EXPLORATORY/pam_nhl/danger_cuts.py"""
import datetime as dt, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import pam_nhl_pit_build as B
from prediction_market_bot.pam import nhl_pit_archetype as A

tab = B.load()
d = dt.date(2026, 6, 1)
assert d <= A.FIT_CUTOFF
f = A.profiles_as_of(tab, d)["F"]
bx = tab["box_players"][tab["box_players"]["season"] == 2025].sort_values("game_id").groupby("player_id")["team_id"].last()
f = f.join(bx.to_frame("team_id")).dropna(subset=["danger_share", "team_id"])
mix = {}
for t, g in f.groupby("team_id"):
    g = g.nlargest(12, "toi")
    mix[int(t)] = float(np.average(g["danger_share"], weights=g["toi"]))
v = np.array(list(mix.values()))
# the leaf is read on a GAME, so the cuts are terciles of the mean of two teams' mixes over every pair of 2025-26 teams
pair = np.array([(v[i] + v[j]) / 2 for i in range(len(v)) for j in range(i + 1, len(v))])
lo, hi = np.quantile(pair, [1 / 3, 2 / 3])
out = {"hypothesis": "H-DEPTH-PAM-8", "profile_date": d.isoformat(), "teams": len(mix), "pairs": len(pair), "unit": "mean of the two teams' danger mix", "tercile_low_cut": round(float(lo), 4),
       "tercile_high_cut": round(float(hi), 4), "team_mix_min": round(float(v.min()), 4), "team_mix_max": round(float(v.max()), 4)}
print(json.dumps(out, indent=1))
safe_out(Path(__file__).with_name("danger_cuts.json")).write_text(json.dumps(out, indent=1, sort_keys=True))
