"""W179.1: the shipped margin (season_shift_weights.json) against results and against Kalshi, and what is still left. Usage: python3 after.py <cache>"""
import json
import sys

import numpy as np
import pandas as pd

import gap as G
from pathlib import Path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

w = json.loads((G.HERE.parents[1] / "data/reference/season_shift_weights.json").read_text())
d = G.context(G.load(sys.argv[1]))
d["joined"] = (d.eng_margin + w["weights"]["margin"]["form"] * d.form + w["weights"]["margin"]["stakes"] * d.stakes
               + w["rest_points"]["home_b2b"] * d.home_b2b + w["rest_points"]["away_b2b"] * d.away_b2b)
d["srs"] = G.srs(d, lam=10.0, carry=0.5)
k = d[(d.season == 2026) & d.kalshi_margin.notna() & (d.date < "2026-11-01")].copy()
rms = lambda s: round(float(np.sqrt(np.mean(s ** 2))), 3)
s26 = d[d.season == 2026]
out = dict(games=len(k), to_kalshi_engine=rms(k.kalshi_margin - k.eng_margin), to_kalshi_shipped=rms(k.kalshi_margin - k.joined),
           result_rmse_2025_26_printed=dict(engine=rms(s26.margin - s26.eng_margin), shipped=rms(s26.margin - s26.joined),
                                            kalshi_on_896=rms(k.margin - k.kalshi_margin), shipped_on_896=rms(k.margin - k.joined)),
           left=G.rank(k), splits=G.splits(k))
safe_out(G.HERE / "after.json").write_text(json.dumps(out, indent=1))
print({x: out[x] for x in ("games", "to_kalshi_engine", "to_kalshi_shipped", "result_rmse_2025_26_printed")})
print(pd.DataFrame(out["left"]).to_string(index=False))
print(json.dumps(out["splits"]["month"]), json.dumps(out["splits"]["b2b"]), out["splits"]["same_team_last5_corr"])
