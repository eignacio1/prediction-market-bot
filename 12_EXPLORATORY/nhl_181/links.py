"""W181.3: the links a hockey combo with a player leg rests on, 2025-26, realised against the draws of the wired layer (role_alone plus the young-player
prior), shipped team goals (link 0) and linked team goals. Atlas method (normal scores, game-clustered 90%); team goals are regulation, as in atlas_nhl.

    python3 links.py CACHE OUT.json N_DRAWS LINK
"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import shape as S  # noqa: E402
import players as P  # noqa: E402
import atlas_lib as A  # noqa: E402

ARM = {"rookie": 1}
KIND = {"teammates_pts": "teammates", "opponents_pts": "opponents"}           # every other pair below is "skater_team"


def main(cache, out, n, link):
    n, link = int(n), float(link)
    m, _, games = S.data()
    meta = {g["gid"]: g for g in games if g["season"] == 2025}
    logs, box = P.E.load(cache)
    tables, start = P.history_tables()
    bios = P.bio()
    groups = {}
    for y in range(2021, 2027):
        b = P.pd.read_parquet(f"{P.E.STORE}/box_players_{y}.parquet", columns=["player_id", "group"])
        groups.update(zip(b.player_id.astype(int), b["group"]))
    priors = P.position_priors(box[box.season >= 2024], 2025)
    rook = P.rookie_priors(tables, bios, groups, 2025)
    ctx = (tables, bios, start, rook)
    units = {"shipped": [], "linked": []}
    recs = pickle.load(open(f"{cache}/inputs_2025.pkl", "rb"))
    used = 0
    for rec in recs:
        g = meta.get(rec["gid"])
        if g is None:
            continue
        used += 1
        rec["priors"] = priors
        prepared = {}
        for side in ("home", "away"):
            sd = dict(rec["sides"][side])
            sk, extra = P.transform(rec, sd, ARM, ctx)
            sd["skaters"] = sk
            prepared[side] = (dict(rec, sides={**rec["sides"], side: sd}), sd, extra)
        for label, x in (("shipped", 0.0), ("linked", link)):
            s = S.goals.simulate(g["lh"], g["la"], m.k, m.p_home_ot, n, g["gid"] % 1_000_000, m.tie_odds, link=x)
            reg = {"home": s.reg_home, "away": s.reg_away}
            final = {"home": s.home, "away": s.away}
            real_reg = {"home": g["rh"], "away": g["ra"]}
            in_game = np.random.default_rng(g["gid"]).random(n) >= (rec["p_so"] or 0.33)
            pts, gls, real, order = {}, {}, {}, {}
            for side in ("home", "away"):
                rec2, sd, _ = prepared[side]
                goals = {side: (reg[side], ((final[side] > reg[side]) & in_game).astype(int))}
                sk, al, _ = P.run_side_arm(rec2, side, dict(P.ROLE_ALONE), ARM, logs, goals, n, rook, prepared[side][2], groups)
                real[side] = {int(z.pid): sd["actual"][int(z.pid)] for z in sk if int(z.pid) in sd["actual"]}
                order[side] = [z.pid for z in sorted(sk, key=lambda z: -z.ev_share) if int(z.pid) in real[side]][:8]
                for p in order[side]:
                    gls[side, p], pts[side, p] = al[p]["goals"], al[p]["goals"] + al[p]["assists"]
            rng = np.random.default_rng(g["gid"] % 100000)
            rl = lambda v: max(1, int(round(float(v.mean()))))
            u = units[label]

            def add(pair, xd, yd, xr, yr, key, lx=None, ly=None):
                unit = A.make_unit(pair, g["gid"], xd, yd, xr, yr, xd >= 1 if lx is None else lx, yd >= rl(yd) if ly is None else ly, rng, key=key)
                if unit:
                    u.append(unit)

            total, rtotal = reg["home"] + reg["away"], g["rh"] + g["ra"]
            for side, other in (("home", "away"), ("away", "home")):
                margin, rmargin = final[side] - final[other], 1 if (g["rh"] > g["ra"]) == (side == "home") else 0
                for p in order[side]:
                    a = real[side][int(p)]
                    xp, xg = pts[side, p], gls[side, p]
                    rp, rg_ = a["goals"] + a["assists"], a["goals"]
                    k = f"{side}:{p}"
                    add("skater_pts_x_team_goals", xp, reg[side], rp, real_reg[side], k)
                    add("skater_goals_x_team_goals", xg, reg[side], rg_, real_reg[side], k)
                    add("skater_pts_x_opp_goals", xp, reg[other], rp, real_reg[other], k)
                    add("skater_goals_x_opp_goals", xg, reg[other], rg_, real_reg[other], k)
                    add("skater_pts_x_total", xp, total, rp, rtotal, k)
                    add("skater_goals_x_total", xg, total, rg_, rtotal, k)
                    if g["rh"] != g["ra"]:                   # regulation decisions only: the store's overtime winner is not in this frame
                        keep = reg[side] != reg[other]
                        add("skater_pts_x_reg_win", xp[keep], (margin[keep] > 0).astype(int), rp, rmargin, k)
                for i, p1 in enumerate(order[side]):
                    for p2 in order[side][i + 1:]:
                        a, b = real[side][int(p1)], real[side][int(p2)]
                        add("teammates_pts", pts[side, p1], pts[side, p2], a["goals"] + a["assists"], b["goals"] + b["assists"],
                            f"{side}:{p1}|{p2}", ly=pts[side, p2] >= 1)
            for p1 in order["home"][:6]:
                for p2 in order["away"][:6]:
                    a, b = real["home"][int(p1)], real["away"][int(p2)]
                    add("opponents_pts", pts["home", p1], pts["away", p2], a["goals"] + a["assists"], b["goals"] + b["assists"],
                        f"{p1}|{p2}", ly=pts["away", p2] >= 1)
        if used % 200 == 0:
            print(used, flush=True)
    res = dict(n_games=used, n_draws=n, link=link, arm=ARM, **{k: A.summarize(v, 1000) for k, v in units.items()})
    S.safe_out(Path(out).resolve()).write_text(json.dumps(res, indent=1, default=float))
    for pair, y in res["linked"].items():
        x = res["shipped"][pair]
        inside = y["rho_real_lo90"] <= y["rho_draws"] <= y["rho_real_hi90"]
        print(f"{pair}: real {y['rho_real']:+.3f} [{y['rho_real_lo90']:+.3f},{y['rho_real_hi90']:+.3f}] shipped {x['rho_draws']:+.3f} "
              f"linked {y['rho_draws']:+.3f} {'inside' if inside else 'OUTSIDE'}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
