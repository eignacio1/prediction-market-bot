"""Before-the-tip check: milestone start vs official box tip (all games), then 20 games (seed 1731) printed for reading. No outcome read."""
import random
from datetime import datetime, timezone
import numpy as np, pandas as pd
import lib, run

G, _ = lib.games()
hist = lib.box()
official = {(g["day"], t): g["tip"] for t, gs in hist.items() for g in gs if g["home"]}
diff = {s: G[s]["start"] - official[(g["date"], g["home"])] for s, g in G.items() if (g["date"], g["home"]) in official}
d = np.array(list(diff.values())) / 60
print(f"matched {len(d)} of {len(G)}; start minus official tip, minutes: median {np.median(d):.0f}, later than tip+1: {(d > 1).sum()}, "
      f"later than tip+55: {(d > 55).sum()}, earlier than tip-60: {(d < -60).sum()}")
df = pd.read_csv(run.ROWS, usecols=["game", "ticker", "band", "family"])
last = df[df.band == "T3"]
c = run.candle_sets(set(last.ticker))
tk = dict(zip(last.game, last.ticker))
hm = lambda t: datetime.fromtimestamp(t, timezone.utc).strftime("%m-%d %H:%M")
for s in random.Random(lib.SEED).sample(sorted(set(tk) & set(diff)), 20):
    cut = G[s]["start"] - 3600
    ts = max(t for t, _b, _a in c[tk[s]] if t <= cut)
    tip = official[(G[s]["date"], G[s]["home"])]
    print(f"{s}  start {hm(G[s]['start'])}  official tip {hm(tip)}  last quote used {hm(ts)}  minutes before official tip {(tip - ts) / 60:.0f}")
late = [s for s, v in diff.items() if v > 55 * 60]
print("games whose 1 h quote could be after the official tip:", late)
