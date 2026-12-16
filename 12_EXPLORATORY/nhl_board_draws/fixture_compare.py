"""W160.4: the engine's draws vs the frozen EXP-036 ladder at the SAME (lam_h, lam_a). Fixtures only; prints a table; no verdict, no outcomes read.
What differs: the score distribution's shape (shared-gamma negative binomial + tie-odds tilt vs bivariate Poisson), nothing else.
EXP-036 here is the RAW ladder (no Platt calibration, no total_scale): the calibration is a fit on EXP-036's own rates and does not transfer to fixtures."""
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.c3_forecasting.nhl_pregame import Ladder, joint_pmf
from prediction_market_bot.nhl_engine import board_draws_v1 as B
from prediction_market_bot.nhl_engine.model import Fitted

ROOT = Path(__file__).resolve().parents[2]
art = json.loads((ROOT / "models" / "nhl_pregame_v1.json").read_text())
C, K, TIE_ODDS = art["bivariate_c"], 40.0, 1.0
T = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
row = pd.DataFrame([dict(game_id=1, sec5_h=3000., f5_h=2.4, f5_a=2.2, a5_h=2.2, a5_a=2.4, lg_f5_h=2.3, ppt_h=300., ppt_a=300., sht_h=300., sht_a=300.,
                         pp_h=7., pp_a=6.5, pk_h=6.5, pk_a=7., lg_pp_h=6.8, rest_h=2., rest_a=2., gs_h=0., gs_a=0.)])
print(f"EXP-036 bivariate_c={C}; engine k={K}, tie_odds={TIE_ODDS}, p_home_ot=0.52 = pt, n=400000 draws, seed 1")
print(f"{'lam_h':>5} {'lam_a':>5} | {'ML eng':>7} {'ML 036':>7} | {'PL1.5 e':>7} {'PL1.5 036':>9} | {'PL2.5 e':>7} {'PL2.5 036':>9} | {'T5.5 e':>6} {'T5.5 036':>8} | {'T6.5 e':>6} {'T6.5 036':>8}")
for lh, la in [(3.1, 2.7), (2.6, 2.6), (3.6, 2.4), (2.9, 3.2), (2.2, 2.0)]:
    lad = Ladder(joint_pmf(lh, la, C), 0.52)
    d = B.emit_game_draws(Fitted(np.zeros(7), K, 0.52, TIE_ODDS), row, game_id="fx", as_of=T, features_as_of=T, n=400000, seed=1, rates=(lh, la))
    p = B.price_draws(d)
    print(f"{lh:5.1f} {la:5.1f} | {p['moneyline_home']:7.4f} {lad.p_home_win():7.4f} | {p['home_wins_by_over'][1.5]:7.4f} {lad.p_win_by_over('home', 1.5):9.4f} | "
          f"{p['home_wins_by_over'][2.5]:7.4f} {lad.p_win_by_over('home', 2.5):9.4f} | {p['total_over'][5.5]:6.4f} {lad.p_total_over(5.5):8.4f} | {p['total_over'][6.5]:6.4f} {lad.p_total_over(6.5):8.4f}")
