"""W161.4 item 3, NBA: fit a versioned correction of the player layer's shared latents on TRAIN dates only (tip < 2026-02-11 ET), report on held-out dates.
Targets: the atlas' normal-score correlations (pts x 3pm, pts x reb, pts x ast, reb x ast, teammates' points, player pts x team pts) and, as a guard,
the spread of every stat's PIT (var of z = 1 means the marginal's width is right). Only joint.JointParams scales move; team scores / means are untouched,
so moneyline / spread / totals / team totals are byte-identical by construction. Run: PYTHONPATH=src python3 fit_nba.py <cache.pkl> <out.json> [n_train] [n_eval]"""
import json, pickle, sys, time
from dataclasses import replace, asdict
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A
from prediction_market_bot.nba_engine import board_draws_nba as B, joint as J

STATS = J.STATS
PAIRS = {"pts_x_3pm": ("points", "threes"), "pts_x_reb": ("points", "rebounds"), "pts_x_ast": ("points", "assists"), "reb_x_ast": ("rebounds", "assists")}
BOUNDS = dict(s_min=(0.03, 0.4), s_use=(0.1, 0.5), s_three=(0.05, 0.5), s_reb=(0.0, 0.4), s_ast=(0.0, 0.4), s_pool=(0.0, 0.25), s_tmin=(0.0, 0.2), gamma_ast=(0.0, 0.6), gamma_reb=(0.0, 0.6), blow_k=(0.05, 0.4))


def prep(data, n_games, split, n_draws, seed=0):
    """Fix everything but the player layer: team draws and rosters per game, once."""
    gs = [g for g in data["games"] if g["split"] == split and len(g["real"]) >= 6]
    rng = np.random.default_rng(seed)
    if n_games and len(gs) > n_games:
        gs = [gs[i] for i in sorted(rng.choice(len(gs), n_games, replace=False))]
    model = replace(data["model"], n_draws=n_draws)
    out = []
    for gm in gs:
        g = B.build_game_draws(gm["inp"], model)
        m, t, _, _ = B.team_means(model, gm["inp"].means)
        out.append(dict(gm=gm, h=np.asarray(g.home), a=np.asarray(g.away), m=m, t=t))
    return out, model


def simulate(pg, params, seed):
    inp = pg["gm"]["inp"]
    h, a, m, t = pg["h"], pg["a"], pg["m"], pg["t"]
    margin_abs = np.abs(h - a)
    rng = np.random.default_rng(seed + 1)
    ros_h = replace(inp.home_roster, team_mean_pts=(t + m) / 2.0)
    ros_a = replace(inp.away_roster, team_mean_pts=(t - m) / 2.0)
    out = {}
    for side, ros, pts, opp, opp_ros, names in (("home", ros_h, h, a, ros_a, inp.home_names), ("away", ros_a, a, h, ros_h, inp.away_names)):
        out[side] = (names, J.simulate_team(pts, margin_abs, ros, rng, params, opp_pts=opp, opp_mean_pts=opp_ros.team_mean_pts))
    return out


def codes(name):
    from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname
    return _initial(name) + _norm_surname(name)


def evaluate(pgs, params, seed=11):
    """-> (stats per pair {rho_draws, rho_real, n}, z variance per stat, per-pair loss ingredients). Pooled, like the atlas."""
    acc = {k: dict(zx=[], zy=[], rho=[]) for k in list(PAIRS) + ["teammates_pts", "player_pts_x_team_pts"]}
    zs = {s: [] for s in STATS}
    br = {s: [] for s in STATS}                       # leg-level Brier at the report's lines (points +-4, rest +-1 around the rounded mean of THESE draws)
    for k, pg in enumerate(pgs):
        rng = np.random.default_rng(seed + k)
        sim = simulate(pg, params, seed + k)
        gm = pg["gm"]
        for side in ("home", "away"):
            names, d = sim[side]
            own = pg["h"] if side == "home" else pg["a"]
            own_pts = gm["home_pts"] if side == "home" else gm["away_pts"]
            idx = {codes(n): i for i, n in enumerate(names)}
            ns, z, played = {}, {}, []
            for c, r in ((c, gm["real"][(s, c)]) for (s, c) in gm["real"] if s == side):
                i = idx.get(c)
                if i is None:
                    continue
                played.append(c)
                for s in STATS:
                    x = d.stat[s][:, i].astype(float)
                    k0 = int(round(x.mean()))
                    for o in ((-4, 0, 4) if s == "points" else (-1, 0, 1)):
                        kk = max(1, k0 + o)
                        br[s].append((min(max(float(np.mean(x >= kk)), 1e-4), 1 - 1e-4) - float(r[s] >= kk)) ** 2)
                    ns[(c, s)] = A.nscore(x, None, rng)
                    z[(c, s)] = A.pit_z(x, r[s], rng)
                    zs[s].append(z[(c, s)])
                ns[(c, "team")] = A.nscore(own, None, rng)
                z[(c, "team")] = A.pit_z(own, own_pts, rng)
                for pair, (sa, sb) in PAIRS.items():
                    acc[pair]["zx"].append(z[(c, sa)]); acc[pair]["zy"].append(z[(c, sb)]); acc[pair]["rho"].append(A.wcorr(ns[(c, sa)], ns[(c, sb)]))
                acc["player_pts_x_team_pts"]["zx"].append(z[(c, "points")]); acc["player_pts_x_team_pts"]["zy"].append(z[(c, "team")])
                acc["player_pts_x_team_pts"]["rho"].append(A.wcorr(ns[(c, "points")], ns[(c, "team")]))
            for i1, c1 in enumerate(played):
                for c2 in played[i1 + 1:]:
                    acc["teammates_pts"]["zx"].append(z[(c1, "points")]); acc["teammates_pts"]["zy"].append(z[(c2, "points")])
                    acc["teammates_pts"]["rho"].append(A.wcorr(ns[(c1, "points")], ns[(c2, "points")]))
    res = {}
    for k, v in acc.items():
        zx, zy = np.array(v["zx"]), np.array(v["zy"])
        res[k] = dict(n=len(zx), real=float(np.corrcoef(zx, zy)[0, 1]), draws=float(np.nanmean(v["rho"])))
    return res, {s: float(np.var(v)) for s, v in zs.items()}, {s: float(np.mean(v)) for s, v in br.items()}


W_BRIER = 25.0     # a +0.001 Brier on a stat costs 0.025: about the whole dependence gap of a pair, so marginals are a constraint, not a trade


def loss(res, zv, br=None, br0=None):
    l = sum((r["draws"] - r["real"]) ** 2 for r in res.values()) + 0.5 * sum((v - 1.0) ** 2 for v in zv.values())
    if br is not None:
        l += W_BRIER * float(np.mean([max(0.0, br[s] - br0[s]) for s in br]))
    return l


def search(pgs, base, n_rand=40, n_local=40, seed=3, log=print):
    rng = np.random.default_rng(seed)
    free = list(BOUNDS)
    r0, z0, br0 = evaluate(pgs, base)
    best_p, best = base, loss(r0, z0, br0, br0)
    log(f"base loss {best:.5f}")
    for it in range(n_rand + n_local):
        if it < n_rand:
            kw = {k: float(rng.uniform(*BOUNDS[k])) for k in free}
        else:
            sc = 0.5 * (1 - (it - n_rand) / n_local) + 0.1
            kw = {k: float(np.clip(getattr(best_p, k) + rng.normal(0, sc * 0.5 * (BOUNDS[k][1] - BOUNDS[k][0]) * 0.3), *BOUNDS[k])) for k in free}
        p = replace(base, **kw)
        r, zv, br = evaluate(pgs, p)
        l = loss(r, zv, br, br0)
        if l < best:
            best, best_p = l, p
            log(f"it {it}: loss {l:.5f} dBrier {np.mean([br[s]-br0[s] for s in br]):+.5f} " + " ".join(f"{k}={getattr(p, k):.3f}" for k in free))
    return best_p, best


if __name__ == "__main__":
    data = pickle.load(open(sys.argv[1], "rb"))
    n_train = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    t0 = time.time()
    train, _ = prep(data, n_train, "train", 1500)
    print("prepared", len(train), time.time() - t0, flush=True)
    base = J.JointParams()
    best, l = search(train, base, log=lambda s: print(s, flush=True))
    out = dict(params={k: getattr(best, k) for k in asdict(best)}, train_loss=l, n_train_games=len(train), seconds=time.time() - t0)
    json.dump(out, open(safe_out(sys.argv[2]), "w"), indent=1)
    print(json.dumps(out, indent=1))
