"""SW-12: where the engine and Kalshi still disagree on the home margin (2025-26, an hour before tip). Descriptive."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

g = pickle.loads((HERE / "_games.pkl").read_bytes())      # written by engine_vs_kalshi.py
d = pd.read_pickle(HERE / "_rows.pkl")
w = d[(d.family == "winner") & (d.band == "T3")].copy()
w["home"] = [g[x]["home"] for x in w.game]
w["away"] = [g[x]["away"] for x in w.game]
w["h_mid"] = np.where(w.yes == w.home, w.mid, 1 - w.mid)
SD = 13.5
w["mk"] = norm.ppf(w.h_mid) * SD
w["act"] = [g[x]["hs"] - g[x]["aws"] for x in w.game]
for k in ("today", "who"):
    w[k] = [g[x][k][0] for x in w.game]
o = {"games": len(w)}
for k in ("today", "who", "mk"):
    b = np.polyfit(w[k], w.act, 1)
    o[k] = dict(sd=round(w[k].std(), 2), slope=round(b[0], 2), mae=round((w.act - w[k]).abs().mean(), 2), rmse=round(float(np.sqrt(((w.act - w[k]) ** 2).mean())), 2))
w["diff"] = w.mk - w.who
o["corr_who_mk"] = round(w.who.corr(w.mk), 3)
o["diff_sd"] = round(w["diff"].std(), 2)
# how much of the disagreement is a team-level view that Kalshi holds all along, and how much is that view drifting
teams = sorted(set(w.home) | set(w.away))
X = np.array([[(t == h) - (t == a) for t in teams] for h, a in zip(w.home, w.away)], float)
def r2(X, y, lam=1.0):
    y = y - y.mean()
    b = np.linalg.solve(X.T @ X + lam * np.eye(X.shape[1]), X.T @ y)
    return 1 - ((y - X @ b) ** 2).sum() / (y ** 2).sum(), b
o["diff_team_level_r2"], b = r2(X, w["diff"].to_numpy())
o["team_offsets"] = {t: round(v, 1) for t, v in sorted(zip(teams, b), key=lambda z: z[1])}
mo = w.date.str[:7].to_numpy()
Xm = np.concatenate([X * (mo == m)[:, None] for m in sorted(set(mo))], 1)
o["diff_team_month_r2"] = r2(Xm, w["diff"].to_numpy())[0]
o["by_month"] = {m: dict(n=int((mo == m).sum()), diff_sd=round(w["diff"][mo == m].std(), 2), who_sd=round(w.who[mo == m].std(), 2), mk_sd=round(w.mk[mo == m].std(), 2),
                         brier_who=round(((norm.cdf(w.who / SD) - (w.act > 0)) ** 2)[mo == m].mean(), 4), brier_mk=round(((w.h_mid - (w.act > 0)) ** 2)[mo == m].mean(), 4)) for m in sorted(set(mo))}
# what fixes it: stretch alone; the team's last 15 / 30 days of price disagreement carried forward (uses only earlier games)
s = np.polyfit(w.who, w.act, 1)
w = w.sort_values("date")
off, seen = [], {t: [] for t in teams}
for r in w.itertuples():
    f = lambda t: np.mean([v for dt, v in seen[t] if dt < r.date][-10:] or [0.0])
    off.append(f(r.home) - f(r.away))
    seen[r.home].append((r.date, r.diff)); seen[r.away].append((r.date, -r.diff))
w["lag"] = off
def fit(cols):
    n = len(w) // 2
    A = np.column_stack([np.ones(len(w))] + [w[c] for c in cols])
    c = np.linalg.lstsq(A[:n], w.act.to_numpy()[:n], rcond=None)[0]
    p = A[n:] @ c
    return round(float(np.sqrt(((w.act.to_numpy()[n:] - p) ** 2).mean())), 3), [round(float(v), 3) for v in c]
o["held_out_second_half_rmse"] = {k: fit(v) for k, v in dict(who=["who"], who_plus_lag=["who", "lag"], kalshi=["mk"], kalshi_plus_who=["mk", "who"]).items()}
safe_out(HERE / "gap_anatomy.json").write_text(json.dumps(o, indent=1, default=float))
print(json.dumps(o, default=float))
w["ad"] = w["diff"].abs()
print(w.sort_values("ad", ascending=False)[["game", "today", "who", "mk", "act"]].head(14).round(1).to_string())
