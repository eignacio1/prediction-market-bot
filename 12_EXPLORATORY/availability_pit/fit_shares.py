"""W168.4: fit SHARE_LAMBDA (player_layer): the share of an absent player's targets / carries that reaches teammates, by position.

    python3 12_EXPLORATORY/availability_pit/fit_shares.py --cache <dir with w2019..w2026.parquet>

Data before the scored set only: 2019-2025 and 2026 weeks 1-9 (the scored games start in week 10). An absence is a player who would be
priced (>= MIN_PRIOR games, last game <= MAX_WEEKS_STALE weeks ago, same season) with no stat row for his team that week. Per teammate
position q:  y = c_q * own_recent + sum_p lambda[p][q] * V_p * share, V_p = vacated recent volume of absent position p, discounted by
FRESH_DECAY ** games already missed; share = the teammate's own recent volume over that of his position group. lambda >= 0 (NNLS).
Holdout: fit 2019-2024, score 2025."""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import nnls

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL  # noqa: E402

POS = ("QB", "RB", "WR", "TE")
KINDS = ("targets", "carries")
# positions whose absence vacates a real volume of that kind; the others (a QB's targets, a receiver's carries) are near zero and fit noise
SOURCES = {"targets": ("RB", "WR", "TE"), "carries": ("QB", "RB")}


def rows(cache: Path) -> pd.DataFrame:
    d = PL.load_week_stats(cache, range(2019, 2027), PL.RUNTIME_COLS)
    d = d[(d.season < 2026) | (d.week <= 9)]
    d = PL.add_usage(d)
    d["n_after"] = d.groupby("player_id").cumcount() + 1
    d["pos"] = d.position_group.fillna("NA")
    out = []
    for season, s in d.groupby("season"):
        on_field = {w: set(g.player_id) for w, g in s.groupby("week")}
        for team, t in s.groupby("team"):
            weeks = sorted(t.week.unique())
            seen: dict = {}                           # pid -> (last row for this team, appearances this season)
            for w in weeks:
                game = t[t.week == w]
                here = {r.player_id: r for r in game.itertuples()}
                prior = {p: r for p, r in seen.items() if w - r.week <= PL.MAX_WEEKS_STALE}
                priced = lambda r: r.n >= PL.MIN_PRIOR
                absent = [r for p, r in prior.items() if p not in on_field[w] and priced(r)]
                present = [(here[p], r) for p, r in prior.items() if p in here and priced(r)]
                for k in KINDS:
                    vac = {q: 0.0 for q in POS}
                    for r in absent:
                        if r.pos in SOURCES[k]:
                            missed = sum(r.week < x < w for x in weeks)
                            vac[r.pos] += getattr(r, "u_" + k) * PL.FRESH_DECAY ** missed
                    group: dict = {}
                    for _, r in present:
                        group[r.pos] = group.get(r.pos, 0.0) + getattr(r, "u_" + k)
                    for now, r in present:
                        if r.pos not in POS or group[r.pos] <= 0:
                            continue
                        share = getattr(r, "u_" + k) / group[r.pos]
                        out.append(dict(season=season, week=w, team=team, kind=k, pos=r.pos, y=float(getattr(now, k) or 0),
                                        own=getattr(r, "u_" + k), any_absent=sum(vac.values()) > 0,
                                        **{"x_" + q: vac[q] * share for q in POS}))
                for p, now in here.items():
                    seen[p] = Row(now)                # usage after this game; n = career games so far
    return pd.DataFrame(out)


class Row:
    """A player's state after his last game for the team."""
    def __init__(self, now):
        self.week, self.pos, self.n = now.week, now.pos, now.n_after
        self.u_targets, self.u_carries = now.post_u_targets, now.post_u_carries


def fit(x: pd.DataFrame) -> tuple:
    lam, c = {k: {p: {} for p in POS} for k in KINDS}, {}
    for (k, q), g in x.groupby(["kind", "pos"]):
        coef, _ = nnls(g[["own"] + ["x_" + p for p in SOURCES[k]]].to_numpy(float), g.y.to_numpy(float))
        c[(k, q)] = float(coef[0])
        for p, v in zip(SOURCES[k], coef[1:]):
            lam[k][p][q] = round(float(v), 3)
    return lam, c


def mse(x: pd.DataFrame, lam: dict, c: dict) -> float:
    pred = np.array([c[(r.kind, r.pos)] * r.own + sum(lam[r.kind][p].get(r.pos, 0.0) * getattr(r, "x_" + p) for p in POS)
                     for r in x.itertuples()])
    return float(np.mean((x.y.to_numpy() - pred) ** 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", type=Path, required=True)
    a = ap.parse_args()
    x = rows(a.cache)
    lam, c = fit(x)
    tr, te = x[x.season <= 2024], x[x.season == 2025]
    lam_tr, c_tr = fit(tr)
    none = {k: {p: {} for p in POS} for k in KINDS}
    full = {k: {p: {p: 1.0} for p in POS} for k in KINDS}          # all of it, same position (the w167_3 amount, undiscounted shares)
    hold = {}
    for k in KINDS:
        t = te[(te.kind == k) & te.any_absent]
        hold[k] = dict(n=len(t), no_transfer=mse(t, none, c_tr), fitted=mse(t, lam_tr, c_tr), all_same_position=mse(t, full, c_tr))
    absent = x[x.any_absent].drop_duplicates(["season", "week", "team", "kind"]).groupby("kind").size().to_dict()
    res = dict(rows=len(x), team_games_with_absence=absent, lambda_=lam, own_coef={f"{k}:{q}": round(v, 3) for (k, q), v in c.items()},
               holdout_2025_mse=hold)
    safe_out("availability_pit/fit_shares.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


if __name__ == "__main__":
    main()
