"""W186.1 step 4: where the miss on change games comes from. Reads _cache/{games,changes}.csv (change_data.py)."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
g = pd.read_csv(HERE / "_cache" / "games.csv")
c = pd.read_csv(HERE / "_cache" / "changes.csv")
rmse = lambda x: float(np.sqrt(np.mean(np.square(x))))
ch = g[g.changes > 0]
print(f"games {len(g)}, change games {len(ch)}, team changes {len(c)}, known {c.is_known.sum()}")
for name, s in (("all change games", ch), ("2024-26", ch[ch.season >= 2024]), ("with a known change", ch[ch.known_changes > 0]),
                ("no change", g[g.changes == 0])):
    print(f"{name:22s} n={len(s):4d} " + " ".join(f"{k} {rmse(s.y - s[k]):.3f}" for k in ("today", "known", "true", "close")))

c["err"] = c.sign * (c.y - c.today)             # positive = the changed team did better than we priced
c["err_true"] = c.sign * (c.y - c.true)
c["err_close"] = c.sign * (c.y - c.close)
c["drop"] = c.v_old - c.v_new
c["right"] = (c.named_today == c.new).astype(int)
c["exp"] = pd.cut(c.new_dropbacks, [-1, 0, 100, 500, 1500, 1e9], labels=["none", "1-100", "101-500", "501-1500", "1500+"])
c["public"] = pd.cut(c.lead_days.fillna(-99), [-100, -1, 0, 2, 5, 99], labels=["undated", "game day", "1-2 d", "3-5 d", "6+ d"])


def table(key):
    t = c.groupby(key, observed=True).agg(n=("err", "size"), named_right=("right", "mean"), lean_today=("err", "mean"),
                                          lean_true=("err_true", "mean"), lean_close=("err_close", "mean"), drop=("drop", "mean"))
    for k in ("err", "err_true", "err_close"):
        t[{"err": "miss_today", "err_true": "miss_true", "err_close": "miss_close"}[k]] = c.groupby(key, observed=True)[k].apply(rmse)
    print("\n", t.round(3).to_string())


for k in ("right", "public", "reason", "exp", "season"):
    table(k)
# team around him: what the changed team did against the close, and whether the close's gap to our true-starter price is one-sided
c["close_minus_true"] = c.sign * (c.close - c.true)
print("\nclose minus our true-starter price, changed team:", round(c.close_minus_true.mean(), 3), "sd", round(c.close_minus_true.std(), 2))
# slope of the remaining miss on the drop in worth (0 = the size is right)
for name, s in (("known", c[c.is_known == 1]), ("known 2018-23", c[(c.is_known == 1) & (c.season < 2024)])):
    x = s["drop"].to_numpy()
    res = (s.sign * (s.y - s.known)).to_numpy()
    X = np.c_[np.ones(len(x)), x]
    b = np.linalg.lstsq(X, res, rcond=None)[0]
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * np.var(res - X @ b))
    print(f"{name}: n={len(s)} residual = {b[0]:.2f} ({se[0]:.2f}) + {b[1]:.2f} ({se[1]:.2f}) x drop; drop mean {x.mean():.2f} sd {x.std():.2f}; flat lean {res.mean():.2f}")
