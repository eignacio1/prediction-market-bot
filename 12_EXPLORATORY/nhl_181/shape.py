"""W181.3 shape: fit the two links on 2022-23..2024-25, judge them once on 2025-26. Regulation goals only, frozen-style engine rates fit on 2022-24.

    python3 shape.py fit          # finds LINK and PERIOD_TILT on the fit seasons
    python3 shape.py judge OUT    # 2025-26, shipped draws against linked draws: the four links and the prices that move
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "joint_structure"), str(HERE.parent), str(HERE.parents[1] / "src")]
from _fence import safe_out  # noqa: E402
import atlas_lib as A  # noqa: E402
import nhl_inputs as NI  # noqa: E402
from prediction_market_bot.nhl_engine import goals, model as M, board_draws_v1 as BD  # noqa: E402

N_DRAWS = 4000
PAIRS = ("home_away", "p12", "p13", "p23")


def data():
    import os
    fr, _, _, pgoals = NI.build_frame(os.environ["NHL_EVENTS_DIR"])
    fr = fr[(fr.game_type == 2) & fr.reg_h.notna() & fr.home_score.notna()].sort_values(["start", "game_id"]).reset_index(drop=True)
    tr = fr[fr.season < NI.TEST].reset_index(drop=True)
    m = M.fit(tr, tr.reg_h.to_numpy(), tr.reg_a.to_numpy(), (tr.home_score > tr.away_score).to_numpy())
    pg = pgoals.reindex(columns=[1, 2, 3], fill_value=0)
    real = {(g, ih): pg.loc[(g, ih)].to_numpy() if (g, ih) in pg.index else np.zeros(3) for g in fr.game_id for ih in (True, False)}
    shares = BD.fit_period_shares([real[(g, ih)] for g in tr.game_id for ih in (True, False)])
    lh, la = m.rates(fr)
    games = [dict(gid=int(r.game_id), season=int(r.season), lh=float(lh[i]), la=float(la[i]), rh=int(r.reg_h), ra=int(r.reg_a),
                  ph=real[(r.game_id, True)], pa=real[(r.game_id, False)]) for i, r in enumerate(fr.itertuples())]
    return m, shares, games


def units(m, shares, game, link, tilt, n=N_DRAWS):
    seed = game["gid"] % 1_000_000
    s = goals.simulate(game["lh"], game["la"], m.k, m.p_home_ot, n, seed, m.tie_odds, link=link)
    rng = np.random.default_rng(seed + 7)
    rl = lambda x: max(1, int(round(float(x.mean()))))
    out = [A.make_unit("home_away", game["gid"], s.reg_home, s.reg_away, game["rh"], game["ra"], s.reg_home >= rl(s.reg_home),
                       s.reg_away >= rl(s.reg_away), rng)]
    for side, reg, real in (("h", s.reg_home, game["ph"]), ("a", s.reg_away, game["pa"])):
        if tilt is None:
            v = np.random.default_rng(seed + (side == "a") + 11).multinomial(reg.astype(np.int64), shares)
        else:
            v = goals.split_periods_linked(reg, shares, tilt, seed + (side == "a") + 11)
        for name, a, b in (("p12", 0, 1), ("p13", 0, 2), ("p23", 1, 2)):
            out.append(A.make_unit(name, game["gid"], v[:, a], v[:, b], real[a], real[b], v[:, a] >= 1, v[:, b] >= 1, rng, key=side))
    return [u for u in out if u]


def measure(m, shares, games, link, tilt, n_boot=1):
    u = [x for g in games for x in units(m, shares, g, link, tilt)]
    return A.summarize(u, n_boot)


def fit():
    """One parameter for home / away (secant), three for the periods (one finite-difference Jacobian, two Newton steps). The two do not touch:
    the link leaves each side's goal counts alone and the period split reads only those counts. Every second fit-season game, 4000 draws."""
    m, shares, games = data()
    games = [g for g in games if g["season"] < NI.TEST][::2]
    print("fit games (every second)", len(games), "shares", shares, flush=True)
    base = measure(m, shares, games, 0.0, None)
    real = {k: base[k]["rho_real"] for k in PAIRS}
    print("realised", real, "\nshipped ", {k: base[k]["rho_draws"] for k in PAIRS}, flush=True)
    y0 = base["home_away"]["rho_draws"]
    y1 = measure(m, shares, games, -0.03, None)["home_away"]["rho_draws"]
    link = -0.03 * (real["home_away"] - y0) / (y1 - y0)
    print("link", link, "from", y0, y1, flush=True)
    at = lambda t: np.array([measure(m, shares, games, 0.0, tuple(t))[k]["rho_draws"] for k in PAIRS[1:]])
    target = np.array([real[k] for k in PAIRS[1:]])
    tilt = np.zeros(3)
    z = at(tilt)
    h = 0.02
    jac = np.column_stack([(at(tilt + h * e) - z) / h for e in np.eye(3)])
    print("jacobian", jac.round(3).tolist(), flush=True)
    for step in range(2):
        tilt = tilt + np.linalg.lstsq(jac, target - z, rcond=0.15)[0]
        z = at(tilt)
        print(step, "tilt", tilt.round(5).tolist(), "->", z.round(4).tolist(), "target", target.round(4).tolist(), flush=True)
    now = measure(m, shares, games, float(link), tuple(tilt))
    print("fitted", {k: now[k]["rho_draws"] for k in PAIRS}, flush=True)
    out = dict(link=round(float(link), 5), tilt=[round(float(x), 5) for x in tilt], realised=real)
    print(json.dumps(out))
    safe_out(HERE / "shape_fit.json").write_text(json.dumps(out, indent=1))


def judge(path):
    m, shares, games = data()
    games = [g for g in games if g["season"] == NI.TEST]
    f = json.loads((HERE / "shape_fit.json").read_text())
    res = dict(n_games=len(games), link=f["link"], tilt=f["tilt"], shipped=measure(m, shares, games, 0.0, None, 1000),
               linked=measure(m, shares, games, f["link"], tuple(f["tilt"]), 1000))
    moved = {}
    for g in games[::10]:
        seed = g["gid"] % 1_000_000
        a, b = (goals.simulate(g["lh"], g["la"], m.k, m.p_home_ot, 20000, seed, m.tie_odds, link=x) for x in (0.0, f["link"]))
        row = dict(moneyline=goals.p_moneyline_home(b) - goals.p_moneyline_home(a),
                   total_over_6_5=goals.p_total_over(b, 6.5) - goals.p_total_over(a, 6.5),
                   total_over_4_5=goals.p_total_over(b, 4.5) - goals.p_total_over(a, 4.5),
                   margin_over_1_5=goals.p_home_wins_by_over(b, 1.5) - goals.p_home_wins_by_over(a, 1.5),
                   home_over_2_5=goals.p_team_total_over(b, "home", 2.5) - goals.p_team_total_over(a, "home", 2.5),
                   away_over_2_5=goals.p_team_total_over(b, "away", 2.5) - goals.p_team_total_over(a, "away", 2.5))
        for k, v in row.items():
            moved.setdefault(k, []).append(v)
    res["price_moves"] = {k: dict(mean_c=100 * float(np.mean(v)), mean_abs_c=100 * float(np.mean(np.abs(v)))) for k, v in moved.items()}
    safe_out(Path(path).resolve()).write_text(json.dumps(res, indent=1, default=float))
    for k in PAIRS:
        x, y = res["shipped"][k], res["linked"][k]
        print(k, f"real {x['rho_real']:+.3f} [{x['rho_real_lo90']:+.3f},{x['rho_real_hi90']:+.3f}] shipped {x['rho_draws']:+.3f} linked {y['rho_draws']:+.3f}")
    print(res["price_moves"])


if __name__ == "__main__":
    fit() if sys.argv[1] == "fit" else judge(sys.argv[2])
