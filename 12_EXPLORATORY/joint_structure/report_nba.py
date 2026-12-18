"""W161.4 item 4, NBA held-out report: base vs a correction id, on games that tipped 2026-02-11 ET .. before 2026-11-06T01:03Z (the correction was fitted before 2026-02-11).
(a) atlas pairs, (b) parlay-lift error in cents of a 2-leg same-game parlay, (c) marginal Brier of single player legs (points +-4, rest +-1 around the rounded draws mean), paired and
game-clustered, (d) identity check: team-score draws byte-identical, so moneyline / spread / total / team total cannot move.
Run: PYTHONPATH=src python3 report_nba.py <cache.pkl> <version> <out.json> [--anchor]"""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_nba as AN, atlas_lib as A
from prediction_market_bot.board_draws import price as PR  # noqa: F401  (pricer is what the legs below read)
from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J


def marginal_rows(data, version, split, use_anchor):
    rows, same = [], True
    for gm in data["games"]:
        if gm["split"] != split:
            continue
        g0 = B.build_game_draws(gm["inp"], data["model"])
        g1 = B.build_game_draws(gm["inp"], data["model"], version)
        same &= bool(np.array_equal(g0.home, g1.home) and np.array_equal(g0.away, g1.away))
        w, _ = AN.anchor_weights(g1, gm["inp"], use_anchor)
        for (side, c), r in gm["real"].items():
            for stat in J.STATS:
                d0, d1 = (np.asarray(g.players[(side, c, stat)], float) for g in (g0, g1))
                k0 = int(round(d0.mean()))
                for o in ((-4, 0, 4) if stat == "points" else (-1, 0, 1)):
                    k = max(1, k0 + o)
                    y = float(r[stat] >= k)
                    p0, p1 = float(np.mean(d0 >= k)), float(np.average(d1 >= k, weights=w))
                    p0, p1 = min(max(p0, 1e-4), 1 - 1e-4), min(max(p1, 1e-4), 1 - 1e-4)
                    rows.append((gm["gid"], stat, (p0 - y) ** 2, (p1 - y) ** 2))
    return rows, same


def paired(rows, stat=None):
    by = {}
    for gid, s, b0, b1 in rows:
        if stat is None or s == stat:
            by.setdefault(gid, []).append(b1 - b0)
    keys = list(by)
    sums = np.array([[sum(by[k]), len(by[k])] for k in keys])
    rng = np.random.default_rng(5)
    cnt = rng.multinomial(len(keys), np.full(len(keys), 1 / len(keys)), size=1000)
    bs = (cnt @ sums[:, 0]) / (cnt @ sums[:, 1])
    return dict(n_legs=int(sums[:, 1].sum()), n_games=len(keys), brier_diff=float(sums[:, 0].sum() / sums[:, 1].sum()), lo90=float(np.percentile(bs, 5)), hi90=float(np.percentile(bs, 95)))


if __name__ == "__main__":
    data = pickle.load(open(sys.argv[1], "rb"))
    version, out = sys.argv[2], sys.argv[3]
    anchor = "--anchor" in sys.argv
    res = dict(version=version, split="test", anchored=anchor)
    for v in ("base", version):
        r, _ = AN.run(data, v, "test", anchor)
        res[f"atlas_{v}"] = r
    rows, same = marginal_rows(data, version, "test", anchor)
    res["marginals_brier_corrected_minus_base"] = {s: paired(rows, s) for s in J.STATS}
    res["marginals_brier_corrected_minus_base"]["all"] = paired(rows)
    res["team_scores_identical"] = same
    safe_out(out).write_text(json.dumps(res, indent=1, default=float))
    ps = res["atlas_base"]["pairs"]; pc = res[f"atlas_{version}"]["pairs"]
    for k in ps:
        print(f"{k:28s} real {ps[k]['rho_real']:+.3f} | draws base {ps[k]['rho_draws']:+.3f} new {pc[k]['rho_draws']:+.3f} | lift err c base {ps[k].get('parlay_lift_err_c', float('nan')):+.2f} new {pc[k].get('parlay_lift_err_c', float('nan')):+.2f}")
    print(json.dumps(res["marginals_brier_corrected_minus_base"], indent=1), same)
