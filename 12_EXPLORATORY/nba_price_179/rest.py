"""W179.1 Amendment 2: the back-to-back term. Fitted and judged on results; Kalshi only grades. Usage: python3 rest.py <cache>"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import gap as G
from pathlib import Path  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

JUDGE = (2023, 2024, 2025)
FIT = (2023, 2024, 2025)


def total_frame(d: pd.DataFrame) -> pd.DataFrame:
    s = pd.read_csv(G.JOIN / "nba_team_form" / "shift.csv.gz", dtype={"game_id": str})
    d["form_t"] = d.key.map(dict(zip(s.game_id.str.lstrip("0"), s.shift_total))).fillna(0.0)
    d["joined_t"] = d.eng_total + 1.005 * d.form_t
    return d


def lstsq(X, y):
    return np.linalg.lstsq(X, y, rcond=None)[0]


def loso(d: pd.DataFrame, base: str, target: str, cols: list, seed: int = 20261224) -> dict:
    """Judge-season squared error with the term minus without it; each season's weights come from the other seasons of 2022-23..2025-26."""
    diffs, by = [], {}
    for s in JUDGE:
        tr, te = d[(d.season != s) & d.season.isin((2023, 2024, 2025, 2026))], d[d.season == s]
        beta = lstsq(tr[cols].to_numpy(), (tr[target] - tr[base]).to_numpy())
        e0 = (te[target] - te[base]).to_numpy()
        diff = (e0 - te[cols].to_numpy() @ beta) ** 2 - e0 ** 2
        diffs.append(pd.DataFrame(dict(date=te.date, v=diff)))
        by[s] = round(float(diff.mean()), 2)
    x = pd.concat(diffs)
    g = x.groupby("date").v.agg(["sum", "count"]).to_numpy()
    rng = np.random.default_rng(seed)
    boot = [(lambda i: g[i, 0].sum() / g[i, 1].sum())(rng.integers(0, len(g), len(g))) for _ in range(4000)]
    lo, hi = np.quantile(boot, [0.05, 0.95])
    return dict(dmse=round(float(x.v.mean()), 2), ci=[round(float(lo), 2), round(float(hi), 2)], by_season=by)


def interval(d: pd.DataFrame, base: str, target: str, cols: list, seed: int = 20261224) -> dict:
    """Weights on the judge seasons with 90% date-clustered bootstrap intervals."""
    tr = d[d.season.isin(FIT)]
    X, y = tr[cols].to_numpy(), (tr[target] - tr[base]).to_numpy()
    _, ix = np.unique(tr.date.to_numpy(), return_inverse=True)
    groups = [np.flatnonzero(ix == i) for i in range(ix.max() + 1)]
    rng = np.random.default_rng(seed)
    boot = []
    for _ in range(2000):
        rows = np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        boot.append(lstsq(X[rows], y[rows]))
    lo, hi = np.quantile(boot, [0.05, 0.95], axis=0)
    beta = lstsq(X, y)
    return {c: [round(float(beta[i]), 3), round(float(lo[i]), 3), round(float(hi[i]), 3)] for i, c in enumerate(cols)}


def ruler(d: pd.DataFrame, new: np.ndarray) -> float:
    k = (d.season == 2026) & d.kalshi_margin.notna() & (d.date < "2026-11-01")
    return round(float(np.sqrt(np.mean((new[k.to_numpy()] - d.kalshi_margin[k]) ** 2))), 3)


def main(cache: str) -> None:
    d = total_frame(G.context(G.load(cache)))
    d["srs_diff"] = G.srs(d, lam=10.0, carry=0.5) - d.joined
    d["stretch"] = d.joined
    out = {}
    for side, base, target in (("margin", "joined", "margin"), ("total", "joined_t", "total")):
        cols = ["home_b2b", "away_b2b"]
        w = interval(d, base, target, cols)
        out[side] = dict(weights=w, judge=loso(d, base, target, cols))
    beta = np.array([out["margin"]["weights"][c][0] for c in ("home_b2b", "away_b2b")])
    new = d.joined.to_numpy() + d[["home_b2b", "away_b2b"]].to_numpy() @ beta
    out["ruler_margin"] = dict(before=ruler(d, d.joined.to_numpy()), after=ruler(d, new))
    k = d[(d.season == 2026)]
    out["result_rmse_2025_26_printed"] = dict(before=round(float(np.sqrt(np.mean((k.margin - k.joined) ** 2))), 3),
                                              after=round(float(np.sqrt(np.mean((k.margin - new[d.season == 2026]) ** 2))), 3))
    for name, col in (("stretch", "stretch"), ("season_rating", "srs_diff")):
        w = interval(d, "joined", "margin", [col])
        v = d.joined.to_numpy() + w[col][0] * d[col].to_numpy()
        out[name] = dict(weights=w, judge=loso(d, "joined", "margin", [col]), ruler_after=ruler(d, v))
    safe_out(G.HERE / "rest.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1])
