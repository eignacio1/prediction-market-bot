"""W161.4 item 4, NHL held-out report: base vs a layer version on games that tipped on/after 2026-01-20 (fitted before). Atlas (same jitter both sides), parlay-covariance error,
marginal Brier of skater legs (goals >= 1, assists >= 1, points >= 1, points >= 2), team goals identical check. Run: PYTHONPATH=src python3 report_nhl.py <nhl_all.pkl> <version> <out.json>"""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A, atlas_nhl as AH, fit_nhl as FN
from prediction_market_bot.nhl_engine import player_layer_v1 as PL

def run_atlas(games, data, v):
    units = []
    for gm in games:
        g = AH.with_layer(gm, data["league"], v)
        units += AH.game_units(gm, g, None, np.random.default_rng(gm["gid"] % 100000))
    return A.summarize(units, 1000)

def marginals(games, data, v):
    rows, same = [], True
    for gm in games:
        g0, g1 = AH.with_layer(gm, data["league"], "base"), AH.with_layer(gm, data["league"], v)
        same &= bool(np.array_equal(g0.home, g1.home) and np.array_equal(g0.away, g1.away))
        for side in ("home", "away"):
            real = gm["real_sk"][side]
            order = [s.pid for s in sorted(gm["skaters"][side], key=lambda s: -s.ev_share) if s.pid in real][:8]
            for pid in order:
                gl, a_ = real[pid]
                for stat, k, y in (("goals", 1, gl >= 1), ("assists", 1, a_ >= 1), ("points", 1, gl + a_ >= 1), ("points", 2, gl + a_ >= 2)):
                    p0, p1 = (float(np.mean(np.asarray(g.players[(side, pid, stat)]) >= k)) for g in (g0, g1))
                    c = lambda p: min(max(p, 1e-4), 1 - 1e-4)
                    rows.append((gm["gid"], f"{stat}>={k}", (c(p0) - float(y)) ** 2, (c(p1) - float(y)) ** 2))
    return rows, same

if __name__ == "__main__":
    import report_nba as RN
    data = pickle.load(open(sys.argv[1], "rb")); v = sys.argv[2]
    te = FN.split_games(data, "test")
    res = dict(version=v, n_games=len(te), cut=FN.CUT, atlas_base=run_atlas(te, data, "base"), **{f"atlas_{v}": run_atlas(te, data, v)})
    rows, same = marginals(te, data, v)
    res["marginals_brier_corrected_minus_base"] = {s: RN.paired(rows, s) for s in sorted({r[1] for r in rows})} | {"all": RN.paired(rows)}
    res["team_goals_identical"] = same
    safe_out(sys.argv[3]).write_text(json.dumps(res, indent=1, default=float))
    b, c = res["atlas_base"], res[f"atlas_{v}"]
    for k in b: print(f"{k:28s} real={b[k]['rho_real']:+.3f} base={b[k]['rho_draws']:+.3f} new={c[k]['rho_draws']:+.3f} | lifterr base={b[k].get('parlay_lift_err_c', float('nan')):+.2f} new={c[k].get('parlay_lift_err_c', float('nan')):+.2f}")
    print(json.dumps(res["marginals_brier_corrected_minus_base"], indent=1), same)
