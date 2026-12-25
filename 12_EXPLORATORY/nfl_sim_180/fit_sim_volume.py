"""W180.3: completions a team gets in the simulated game, as a + b x its spread + c x total (anchored draws), for each engine.
Writes "sim_completions" into the research v4_params.json (common.research_params). PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/fit_sim_volume.py"""
from __future__ import annotations

import json
import os

import numpy as np

import common as C
from common import safe_out
from prediction_market_bot.nfl_engine import board_v3 as B3
from prediction_market_bot.nfl_engine import draws_adapter as DA
from prediction_market_bot.nfl_engine import v3_players as VP
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext

N = 6000
cond = B3.GameConditions(WeatherContext(source="none"))
slots = (VP.TeamSlots(team="H"), VP.TeamSlots(team="A"))
res = {}
for name, on in (("v3", "off"), ("v4", "on")):
    os.environ["PM_NFL_SIM_V4"] = on
    X, y = [], []
    for line in (-10.0, -3.0, 0.0, 3.0, 10.0):
        for total in (38.0, 45.0, 52.0):
            hn, an = B3.simulate(cond, N, 11, neutral=True)
            hc, ac, tap = VP.simulate_with_players(cond, slots, N, 11)
            w, _, _ = DA.anchor_weights(hn, an, hc, ac, line, total)
            for side, m in ((0, line), (1, -line)):
                X.append((1.0, m, total))
                y.append(float(w @ tap["team"]["cmp"][side]))
            print(name, line, total, round(y[-2], 2), round(y[-1], 2), flush=True)
    coef = np.linalg.lstsq(np.array(X), np.array(y), rcond=None)[0]
    res[name] = [round(float(c), 5) for c in coef]
    print(name, res[name], "worst miss", round(float(np.abs(np.array(X) @ coef - np.array(y)).max()), 2), flush=True)
p = C.read_params()
p["sim_completions"] = res
out = safe_out(C.research_params())
out.write_text(json.dumps(p, separators=(",", ":")))
