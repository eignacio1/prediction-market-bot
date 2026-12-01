"""W136.3 sanity check (NOT the verdict): does the simulation's weather shift in the TOTAL agree in sign and rough size with what the
history shows? Regress (game total - closing total) on realised exposures over 2013-2025, then compare with the simulated shift per unit of
FORECAST-scaled exposure. Reported in RESULT.md as a sanity line; the judged test is the forward per-leaf net (PREREG.md)."""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit_params import exposures  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as b  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

pdir = Path(sys.argv[1])
parts = []
for s in range(2013, 2026):
    d = pd.read_parquet(pdir / f"pbp_{s}.parquet", columns=["game_id", "season_type", "home_score", "away_score", "total_line", "wind", "temp", "roof", "weather", "week"])
    d = d[d.season_type == "REG"].groupby("game_id", as_index=False).first()
    parts.append(d)
g = pd.concat(parts)
g = g[g.total_line.notna() & g.home_score.notna()]
txt = g.weather.fillna("").str.lower()
w, c, p = exposures(g.wind, g.temp, g.roof, txt.str.contains(r"rain|snow|shower|drizzle|sleet|storm").astype(float))
y = (g.home_score + g.away_score - g.total_line).to_numpy(float)
X = np.column_stack([np.ones(len(g)), w, c, p])
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * ((y - X @ beta) ** 2).sum() / (len(y) - 4))
print("history  : points of total per unit exposure  wind %.2f (se %.2f)  cold %.2f (se %.2f)  precip %.2f (se %.2f)  n=%d" % (beta[1], se[1], beta[2], se[2], beta[3], se[3], len(g)))
P = b.params()
base = b.GameConditions(WeatherContext(source="none"))
h0, a0 = b.simulate(base, 20000, 3, True)
for name, kw in (("wind +10mph over knee", dict(wind_mph=20, temp_f=60, precip_mm=0)), ("cold -10F under knee", dict(wind_mph=3, temp_f=40, precip_mm=0)), ("precip", dict(wind_mph=3, temp_f=60, precip_mm=1.0))):
    cond = b.GameConditions(WeatherContext(source="forecast", lead_h=24.0, roof="outdoors", **kw))
    h, a = b.simulate(cond, 20000, 3)
    ex = b.exposures(cond.weather, P["kappa"])
    print("simulated: %-24s d_total %+.2f  (kappa-scaled exposure wind/cold/precip = %.2f/%.2f/%.2f)" % (name, (h + a).mean() - (h0 + a0).mean(), *ex))
