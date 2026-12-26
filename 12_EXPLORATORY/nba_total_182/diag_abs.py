import numpy as np

from data import ROOT, load
from minutes import oracle, players
from walk import rmse, run, totals

g = load(ROOT)
dev = [2018, 2019, 2020, 2021, 2022]
x = totals(g, run(g, dev))
x = x[x.st.astype(str) == "2"].copy()
share, gone = oracle(g, players(ROOT))
g["gone"] = [gone.get((a, b), np.nan) for a, b in zip(g.game_id, g.team_tricode)]
x = x.join(g.groupby("game_id").gone.sum(), on="game_id")
x["miss"] = x.y - x["T"]
x["pm"] = 2 * (x.ps - x.pa) * x.eff / 100
x["em"] = x.miss - x.pm
import pandas as pd
print(x.groupby(pd.cut(x.gone, [-1, 0, 25, 50, 80, 500])).agg(n=("miss", "size"), lean=("miss", "mean"), rmse=("miss", rmse),
      poss=("pm", "mean"), eff=("em", "mean")).round(2).to_string())
