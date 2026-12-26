"""Step 7: ten saved week-16 games treated as playoff games (neutral site, no ties), priced on the games and at our margin.
  PYTHONPATH=src python playoff_check.py   (reads _cache/draws, written by replay.py)"""
import json
from pathlib import Path

import numpy as np

from prediction_market_bot.board_draws import own_centre as OC
from prediction_market_bot.board_draws import producers as PR
from prediction_market_bot.board_draws import store
from prediction_market_bot.nfl_engine import game_rating as GR

HERE = Path(__file__).resolve().parent
hfa = {(g["home"], g["away"]): wk["state"]["hfa"] for wk in GR.load()["weeks"] for g in wk["games"]}
NFL = {"LAR": "LA", "JAC": "JAX"}
codes = sorted({c for k in hfa for c in k} | set(NFL), key=len, reverse=True)
done = 0
for f in sorted((HERE / "_cache" / "draws" / "nfl").glob("*.npz")):
    d = store.load(HERE / "_cache" / "draws", "nfl:" + f.stem)
    teams = f.stem[7:]
    away = next(c for c in codes if teams.startswith(c))
    home = teams[len(away):]
    edge = hfa[(NFL.get(home, home), NFL.get(away, away))]
    p = PR._no_tie(d)
    margin, total = OC.our_margin(d) - edge, OC.market_total(d)
    rw = OC.reweight(p, margin, total)
    win = np.asarray(p.home, int) > np.asarray(p.away, int)
    print(f"{f.stem}: ties before {int((d.home == d.away).sum())}, after {int((p.home == p.away).sum())}; our margin {margin:+.2f} "
          f"(home edge {edge:.2f} removed); home wins {win.mean():.3f} on the games, {float(rw['w'][win].sum()):.3f} at our margin; ESS {rw['ess']:.0f}")
    done += 1
    if done == 10:
        break
