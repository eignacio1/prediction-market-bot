"""W161.4 STRETCH: same-night cross-game dependence. For two DIFFERENT games on the same ET date, the PIT normal scores of their outcomes (home margin, total) inside each game's
own draws should be uncorrelated (expected ~0): that is what multigame pricing (product of per-game joints) assumes. Pairs of games on one date, date-clustered bootstrap.
NBA: 2025-26 admissible games; NHL: 2025-26 regulation goals (total). Run: PYTHONPATH=src python3 stretch_crossgame.py <nba cache> <nhl cache> <out.json>"""
import json, pickle, sys, zoneinfo
import pandas as pd
from collections import defaultdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A
from prediction_market_bot.nba_engine import board_draws_nba as B


def pair_corr(by_date, n_boot=1000, seed=3):
    dates = sorted(by_date)
    S = []
    for d in dates:
        v = np.array(by_date[d])           # (games, 2): z_margin, z_total
        s = np.zeros(11)
        for i in range(len(v)):
            for j in range(i + 1, len(v)):
                for a, b in ((0, 0), (1, 1), (0, 1), (1, 0)):
                    pass
                x, y = v[i], v[j]
                s += [1, x[0] + y[0], x[0] ** 2 + y[0] ** 2, x[0] * y[0], x[1] + y[1], x[1] ** 2 + y[1] ** 2, x[1] * y[1], x[0] * y[1] + x[1] * y[0], 0, 0, 0]
        S.append(s)
    S = np.array(S)
    rng = np.random.default_rng(seed)
    cnt = np.vstack([np.ones(len(S)), rng.multinomial(len(S), np.full(len(S), 1 / len(S)), size=n_boot)])
    T = cnt @ S
    n = T[:, 0]
    # pooled over unordered pairs, both orders: corr of (z_i, z_j) with zero-mean unit-variance z (PITs): E[z_i z_j]
    m_margin = T[:, 3] / n
    m_total = T[:, 6] / n
    m_cross = T[:, 7] / (2 * n)
    f = lambda x: [float(x[0]), float(np.percentile(x[1:], 5)), float(np.percentile(x[1:], 95))]
    return dict(n_date_pairs=int(n[0]), n_dates=len(dates), corr_margin_margin=f(m_margin), corr_total_total=f(m_total), corr_margin_total_cross=f(m_cross))


if __name__ == "__main__":
    nba = pickle.load(open(sys.argv[1], "rb"))
    by = defaultdict(list)
    for gm in nba["games"]:
        g = B.build_game_draws(gm["inp"], nba["model"])
        rng = np.random.default_rng(gm["gid"] % 99991)
        h, a = np.asarray(g.home, float), np.asarray(g.away, float)
        by[gm["inp"].tip_utc.astimezone(zoneinfo.ZoneInfo("America/New_York")).date().isoformat()].append(
            [A.pit_z(h - a, gm["home_pts"] - gm["away_pts"], rng), A.pit_z(h + a, gm["home_pts"] + gm["away_pts"], rng)])
    out = {"nba": pair_corr(by)}
    nhl = pickle.load(open(sys.argv[2], "rb"))
    by = defaultdict(list)
    for gm in nhl["games"]:
        d = gm["d0"]
        rng = np.random.default_rng(gm["gid"] % 99991)
        ot = d.periods["OT"]
        rh, ra = np.asarray(d.home, float) - np.asarray(ot[0], float), np.asarray(d.away, float) - np.asarray(ot[1], float)
        by[pd.Timestamp(gm["tip"]).tz_convert("America/New_York").date().isoformat()].append([A.pit_z(rh - ra, gm["real_reg"]["home"] - gm["real_reg"]["away"], rng), A.pit_z(rh + ra, gm["real_reg"]["home"] + gm["real_reg"]["away"], rng)])
    out["nhl"] = pair_corr(by)
    safe_out(sys.argv[3]).write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
