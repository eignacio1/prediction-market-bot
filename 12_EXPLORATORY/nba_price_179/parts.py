"""W179.1: what each shipped part is worth, on the ruler (RMS to Kalshi's margin, 896 games) and on results. Usage: python3 parts.py <cache>"""
import json
import sys

import numpy as np

import gap as G
from pathlib import Path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

w = json.loads((G.HERE.parents[1] / "data/reference/season_shift_weights.json").read_text())
d = G.context(G.load(sys.argv[1]))
m, r = w["weights"]["margin"], w["rest_points"]
term = dict(form=m["form"] * d.form, stakes=m["stakes"] * d.stakes, rest=r["home_b2b"] * d.home_b2b + r["away_b2b"] * d.away_b2b)
rms = lambda s: round(float(np.sqrt(np.mean(s ** 2))), 3)
keep = (d.season == 2026) & d.kalshi_margin.notna() & (d.date < "2026-11-01")
out = {}
for name, on in [("engine", ()), ("form", ("form",)), ("stakes", ("stakes",)), ("rest", ("rest",)), ("form+stakes", ("form", "stakes")),
                 ("shipped", ("form", "stakes", "rest")), ("without form", ("stakes", "rest")), ("without stakes", ("form", "rest"))]:
    p = d.eng_margin + sum(term[t] for t in on)
    out[name] = dict(to_kalshi=rms((d.kalshi_margin - p)[keep]), results_896=rms((d.margin - p)[keep]))
safe_out(G.HERE / "parts.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out))
