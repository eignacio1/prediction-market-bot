"""W179.1 step 4 and the add-in: what is left between the joined margin and Kalshi's, 896 games of 2025-26.

Kalshi's margin is the ruler only. Every candidate is computed from dates, box inputs and results before the game. Sizes are the points
of the gap a candidate accounts for (RMS of the fitted part); t is clustered on date. The out-of-time column fits on the first half of the
dates and grades the drop in RMS gap on the second half.

Usage: python3 gap.py <cache with honest.pkl>"""
from __future__ import annotations

import json
import pickle
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
JOIN = HERE.parent
W_FORM, W_STAKES = 0.85, 0.851


def load(cache: str) -> pd.DataFrame:
    d = pd.read_csv(JOIN / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    d["key"], d["date"] = d.game_id.str.lstrip("0"), d.date.astype(str).str[:10]
    for name, folder in (("form", "nba_team_form"), ("stakes", "nba_season_stakes")):
        s = pd.read_csv(JOIN / folder / "shift.csv.gz", dtype={"game_id": str})
        d[name] = d.key.map(dict(zip(s.game_id.str.lstrip("0"), s.shift_margin))).fillna(0.0)
    d["joined"] = d.eng_margin + W_FORM * d.form + W_STAKES * d.stakes
    H = pickle.loads((Path(cache) / "honest.pkl").read_bytes())
    H.index = H.index.astype(str).str.lstrip("0")
    for c in ("d_exp_missing", "d_lineup_net", "h_exp_missing", "a_exp_missing"):
        d[c] = d.key.map(H[c]).fillna(0.0)
    return d.sort_values(["date", "key"]).reset_index(drop=True)


def srs(d: pd.DataFrame, lam: float, carry: float) -> np.ndarray:
    """Home-minus-away team rating from this season's margins before the date, ridge toward ``carry`` x last season's final rating."""
    out, prev = np.zeros(len(d)), {}
    for season in sorted(d.season.unique()):
        g = d[d.season == season]
        teams = sorted(set(g.home) | set(g.away))
        ix, n = {t: i for i, t in enumerate(teams)}, len(teams)
        prior = np.array([carry * prev.get(t, 0.0) for t in teams])
        A, b = lam * np.eye(n), lam * prior.copy()
        for day, day_games in g.groupby("date", sort=True):
            r = np.linalg.solve(A, b)
            for row in day_games.itertuples():
                out[row.Index] = r[ix[row.home]] - r[ix[row.away]]
            for row in day_games.itertuples():
                x = np.zeros(n)
                x[ix[row.home]], x[ix[row.away]] = 1.0, -1.0
                A += np.outer(x, x)
                b += x * (row.margin - 2.0)                  # 2 points of home court, taken out before rating
        prev = dict(zip(teams, np.linalg.solve(A, b)))
    return out


def context(d: pd.DataFrame) -> pd.DataFrame:
    last, played = {}, defaultdict(int)
    hb, ab, gp = [], [], []
    for r in d.itertuples():
        day = date.fromisoformat(r.date)
        for team, store in ((r.home, hb), (r.away, ab)):
            prev = last.get((r.season, team))
            store.append(1.0 if prev is not None and (day - prev).days == 1 else 0.0)
        gp.append((played[(r.season, r.home)] + played[(r.season, r.away)]) / 2.0)
        for team in (r.home, r.away):
            last[(r.season, team)] = day
            played[(r.season, team)] += 1
    d["home_b2b"], d["away_b2b"], d["played"] = hb, ab, gp
    return d


def ols(X: np.ndarray, y: np.ndarray, groups: np.ndarray):
    """Coefficients and date-clustered t values."""
    bread = np.linalg.pinv(X.T @ X)
    beta = bread @ X.T @ y
    e = y - X @ beta
    meat = np.zeros((X.shape[1], X.shape[1]))
    for g in np.unique(groups):
        s = X[groups == g].T @ e[groups == g]
        meat += np.outer(s, s)
    V = bread @ meat @ bread
    return beta, beta / np.sqrt(np.clip(np.diag(V), 1e-12, None))


def candidates(k: pd.DataFrame) -> dict:
    """name -> columns. Signs are toward the home team."""
    teams = sorted(set(k.home) | set(k.away))
    T = np.column_stack([(k.home == t).astype(float) - (k.away == t).astype(float) for t in teams])
    return {
        "team strength from this season's margins, minus our margin": (k.srs - k.joined).to_numpy()[:, None],
        "our margin's scale (size of favourite, signed)": k.joined.to_numpy()[:, None],
        "which team it is (one constant per team)": T,
        "who is out (expected minutes missing, lineup net)": k[["d_exp_missing", "d_lineup_net"]].to_numpy(),
        "back to back (each side)": k[["home_b2b", "away_b2b"]].to_numpy(),
        "time of season x our margin": (k.joined * (k.played - 40.0) / 40.0).to_numpy()[:, None],
        "home court (one constant)": np.ones((len(k), 1)),
    }


def rank(k: pd.DataFrame) -> list:
    gap = (k.kalshi_margin - k.joined).to_numpy()
    dates = np.array(sorted(k.date.unique()))
    early = (k.date < dates[len(dates) // 2]).to_numpy()
    out = []
    for name, x in candidates(k).items():
        X = np.column_stack([np.ones(len(k)), x]) if name != "home court (one constant)" else x
        beta, t = ols(X, gap, k.date.to_numpy())
        fit = X @ beta - (gap.mean() if X.shape[1] > 1 else 0.0)
        size = float(np.sqrt(np.mean(fit ** 2)))
        ridge = 5.0 if X.shape[1] > 10 else 0.0
        P = ridge * np.eye(X.shape[1])
        P[0, 0] = 0.0
        b0 = np.linalg.pinv(X[early].T @ X[early] + P) @ X[early].T @ gap[early]
        before = float(np.sqrt(np.mean(gap[~early] ** 2)))
        after = float(np.sqrt(np.mean((gap[~early] - X[~early] @ b0) ** 2)))
        rec = dict(name=name, size=round(size, 2), later_rms_before=round(before, 3), later_rms_after=round(after, 3),
                   later_drop=round(before - after, 3))
        if x.shape[1] == 1:
            rec.update(coef=round(float(beta[-1]), 3), t=round(float(t[-1]), 1))
        else:
            rec.update(t=round(float(np.max(np.abs(t[1:]))), 1))
        out.append(rec)
    return sorted(out, key=lambda r: -r["later_drop"])


def splits(k: pd.DataFrame) -> dict:
    k = k.assign(gap=k.kalshi_margin - k.joined, before=k.kalshi_margin - k.eng_margin, month=k.date.str[:7])
    rms = lambda s: round(float(np.sqrt(np.mean(s ** 2))), 2)
    table = lambda col: {str(key): dict(n=len(g), rms_before=rms(g.before), rms_after=rms(g.gap), mean=round(float(g.gap.mean()), 2))
                         for key, g in k.groupby(col)}
    k["out_side"] = np.select([k.d_exp_missing > 0.05, k.d_exp_missing < -0.05], ["home missing more", "away missing more"], "even")
    k["b2b"] = np.select([(k.home_b2b == 1) & (k.away_b2b == 0), (k.away_b2b == 1) & (k.home_b2b == 0),
                          (k.home_b2b == 1) & (k.away_b2b == 1)], ["home only", "away only", "both"], "neither")
    team = {t: round(float(pd.concat([k.gap[k.home == t], -k.gap[k.away == t]]).mean()), 2) for t in sorted(set(k.home))}
    # does the same team's miss repeat: this game's leftover against the two sides' last five
    hist, x = defaultdict(list), []
    for r in k.itertuples():
        f = lambda t: np.mean(hist[t][-5:]) if hist[t] else 0.0
        x.append(f(r.home) - f(r.away))
        hist[r.home].append(r.gap)
        hist[r.away].append(-r.gap)
    return dict(month=table("month"), who_out=table("out_side"), b2b=table("b2b"), team=dict(sorted(team.items(), key=lambda z: z[1])),
                same_team_last5_corr=round(float(np.corrcoef(x, k.gap)[0, 1]), 3))


def main(cache: str) -> None:
    d = context(load(cache))
    d["srs"] = srs(d, lam=10.0, carry=0.5)
    k = d[(d.season == 2026) & d.kalshi_margin.notna() & (d.date < "2026-11-01")].copy()
    res = dict(games=len(k), rms_engine=round(float(np.sqrt(np.mean((k.kalshi_margin - k.eng_margin) ** 2))), 3),
               rms_joined=round(float(np.sqrt(np.mean((k.kalshi_margin - k.joined) ** 2))), 3), ranked=rank(k), splits=splits(k))
    safe_out(HERE / "gap.json").write_text(json.dumps(res, indent=1))
    print(res["games"], res["rms_engine"], res["rms_joined"])
    print(pd.DataFrame(res["ranked"]).to_string(index=False))
    print(json.dumps(res["splits"]))


if __name__ == "__main__":
    main(sys.argv[1])
