"""What OUR NFL board already makes a player follow: raise one team's market points 10% (the other team unchanged) and read each stat's mean.
Elasticity = log(mean after / before) / log(1.10). Run: PYTHONPATH=src:tests python 12_EXPLORATORY/one_game_183/nudge_nfl.py"""
import numpy as np
from test_nfl_v3_players import DA, StandInDraws, ASOF, cond, roster

def run(home_pts, away_pts, seed):
    g = DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), home_pts - away_pts, home_pts + away_pts, "MIN", "ATL", roster(),
                          "g", ASOF, n=100000, seed=seed, contract_cls=StandInDraws)
    return {k: float(v.mean()) for k, v in g.players.items()}, float(g.home.mean())

if __name__ == "__main__":
    out, team = {}, []
    for base in (18.0, 23.0, 27.0):
        a, ha = run(base, 22.0, 7)
        b, hb = run(base * 1.10, 22.0, 7)
        team.append(np.log(hb / ha) / np.log(1.10))
        for k in a:
            if k[0] == "home" and a[k] > 0.05:
                out.setdefault(k, []).append(np.log(b[k] / a[k]) / np.log(1.10))
    print("team points elasticity", round(float(np.mean(team)), 2))
    stats = {}
    for (s, p, st), v in out.items():
        stats.setdefault(st, []).append(float(np.mean(v)))
        if p in ("p_rb_h", "p_qb_h", "p_wr1_h"):
            print(p, st, round(float(np.mean(v)), 3))
    print({k: round(float(np.median(v)), 3) for k, v in stats.items()})
