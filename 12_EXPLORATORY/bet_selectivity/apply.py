"""W173.7 steps 4 and 5: bets-per-game limits for the two best rules, then the recommended rule on the real 113 from
stored fit statistics. Run after run.py base: PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/apply.py"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path
from statistics import NormalDist

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import bet_rules as br  # noqa: E402
import run  # noqa: E402
import sim  # noqa: E402

MODES = ("all", "game1", "family1", "game2")
NIGHT_GAMES = 16  # NBA + NFL + NHL games a night, 11-06 to 12-22 (753 games, rows.parquet)
REAL_BETS_A_NIGHT = 462  # W173.5: what the serving map's 113 leaves bet
DRAWS = 25


def stored():
    d = json.loads((HERE.parent / "retro_route" / "results.json").read_text())["route"]
    return {tuple(x["leaf"]): x for x in d["leaves"]}


def one_slate(args):
    """Fit a rule on one draw of the slate, bet it on a fresh draw of the same slate, net per night of 16 games."""
    seed, rules = args
    books, skel = sim.Books(), sim.skeleton()
    s = sim.Slate(books, seed, skel)
    keys, fr, fg = skel[0], skel[1], skel[2]
    groups = [(k[0], k[1]) for k in keys]
    armable = np.flatnonzero((fr >= br.MIN_ROWS) & (fg >= br.MIN_GAMES))
    rng = np.random.default_rng(10_000 + seed)
    planted = {int(i): int(rng.integers(0, 2)) for i in rng.choice(armable, size=run.N_PLANT, replace=False)}
    real = stored()
    arm_of = np.array([sim.ARMS.index(real[k]["arm"]) if k in real and real[k]["arm"] != "NO_BET" else -1 for k in keys])
    per_leaf = s.bets()
    out = {"per_leaf": per_leaf, "real_slate_bets": float(sum(per_leaf[i, a] for i, a in enumerate(arm_of) if a >= 0)),
           "nights": {(w, r, m): [] for w in ("fair", "plus2") for r in rules for m in MODES},
           "bets": {(w, r, m): [] for w in ("fair", "plus2") for r in rules for m in MODES}}
    for world in ("fair", "plus2"):
        p = s.p_true(planted if world == "plus2" else None, run.WORLDS[world])
        for d in range(DRAWS):
            fit = s.nets(s.outcomes(s.draw(rng, 1), p))
            st = [br.clustered_stats(x[0], s.leaf, s.game, s.n_leaf, s.n_game) for x in fit]
            mean, se, n, g = (np.stack(v, axis=1) for v in zip(*st))
            live = s.nets(s.outcomes(s.draw(rng, 1), p))
            night = rng.permutation(s.n_game) % max(1, s.n_game // NIGHT_GAMES)
            n_night = int(night.max()) + 1
            out["n_night"] = n_night
            for r in rules:
                arm, pri = br.apply_rule(r, mean, se, n, g, groups)
                a = arm[s.leaf]
                rows = np.flatnonzero(a >= 0)
                side = s.sides[a[rows], rows]
                rows, side = rows[side != 0], side[side != 0]
                order = np.argsort(-pri[s.leaf[rows]], kind="stable")
                rows, side = rows[order], side[order]
                _, first = np.unique(s.contract[rows] * 3 + side, return_index=True)  # one bet per (contract, side)
                first.sort()
                rows = rows[first]
                bets = [{"game": int(s.game[i]), "family": str(s.family[i]), "priority": float(pri[s.leaf[i]]),
                         "net": float(live[a[i]][0, i])} for i in rows]
                for m in MODES:
                    kept = br.cap_bets(bets, m)
                    pnl = np.zeros(n_night)
                    for b in kept:
                        pnl[night[b["game"]]] += b["net"]
                    out["nights"][(world, r, m)].extend(pnl.tolist())
                    out["bets"][(world, r, m)].append(len(kept) / n_night)
    return out


def apply_real(rule, se_table, z_alpha, slate_bets, scale):
    """The rule on the stored fit means and counts, with each leaf-arm's SE from the fair-market maps."""
    real = stored()
    keys = [tuple(r["leaf"]) for r in se_table]
    shape = (len(keys), len(sim.ARMS))
    mean, se, n, g = np.full(shape, np.nan), np.full(shape, np.nan), np.zeros(shape), np.zeros(shape)
    for i, k in enumerate(keys):
        x = real[k]
        for a, name in enumerate(sim.ARMS):
            if name in x["fit"]:
                mean[i, a], n[i, a] = x["fit"][name]
                g[i, a] = x["fit_games"]  # games per arm are not stored; the leaf's games
                v = se_table[i]["se"][a]
                se[i, a] = np.nan if v is None else v
    groups = [(k[0], k[1]) for k in keys]
    arm, _ = br.apply_rule(rule, np.nan_to_num(mean), se, n, g, groups)
    old = np.array([sim.ARMS.index(real[k]["arm"]) if real[k]["arm"] != "NO_BET" else -1 for k in keys])
    passed = [i for i in np.flatnonzero(arm >= 0)]
    need = []
    usable = (n >= br.MIN_ROWS) & (g >= br.RULES[rule][2]) & ~np.isnan(se) & ~np.isnan(mean)
    tested, arms_each = int(usable.any(1).sum()), float(usable.sum(1)[usable.any(1)].mean())
    if br.RULES[rule][0] == "bh":  # the bar a lone true leaf must clear: the first BH step, p times the arms tried
        z_alpha = NormalDist().inv_cdf(1 - br.RULES[rule][1] / (tested * round(arms_each)))
    for i in np.flatnonzero(old >= 0):
        a = old[i]
        if not np.isnan(se[i, a]):
            need.append((br.games_needed(se[i, a], g[i, a], z_alpha), g[i, a], keys[i][0]))
    by_sport = {sp: float(np.median([x[0] for x in need if x[2] == sp])) for sp in sorted({x[2] for x in need})}
    return {
        "tested": tested, "z_alpha": z_alpha,
        "real_113": int((old >= 0).sum()), "pass": len(passed),
        "pass_among_113": int(sum(old[i] >= 0 and arm[i] == old[i] for i in passed)),
        "bets_a_night": float(sum(slate_bets[i, arm[i]] for i in passed) * scale),
        "leaves": ["|".join(map(str, keys[i])) + " " + sim.ARMS[arm[i]] for i in passed],
        "games_needed_median": float(np.median([x[0] for x in need])),
        "games_needed_p25_p75": [float(np.quantile([x[0] for x in need], q)) for q in (0.25, 0.75)],
        "games_needed_by_sport": by_sport,
        "games_have_median": float(np.median([x[1] for x in need])),
        "leaves_with_enough": int(sum(x[1] >= x[0] for x in need)),
    }


if __name__ == "__main__":
    base = json.loads((HERE / "out_base.json").read_text())
    order = br.rank_rules(base["select"])
    two = order[:2]
    with Pool(6) as pool:
        res = pool.map(one_slate, [(i, two) for i in range(run.SLATES)])
    slate_bets = np.mean([r["per_leaf"] for r in res], axis=0)
    real_bets = float(np.mean([r["real_slate_bets"] for r in res]))
    scale = REAL_BETS_A_NIGHT / real_bets  # sim bets per slate -> the serving map's measured bets a night
    caps = {}
    for key in res[0]["nights"]:
        w, r, m = key
        pnl = np.concatenate([r_["nights"][key] for r_ in res])
        count = float(np.mean([x for r_ in res for x in r_["bets"][key]]))
        # "all" keeps the sim's repeated quotes of one strike, so it is scaled to the serving map's measured bets a night
        # (per slate x scale = per night, so per sim night x nights x scale). The caps count one bet each and are not scaled.
        k = scale * res[0]["n_night"] if m == "all" else 1.0
        caps["|".join(key)] = {"bets_a_night": count * k, "mean_net": float(pnl.mean() * k),
                               "p01_net": float(np.quantile(pnl, 0.01) * k), "nights": len(pnl)}
    se_table = json.loads((HERE / "null_se.json").read_text())
    z = {r: NormalDist().inv_cdf(br.RULES[r][1]) if br.RULES[r][0] in ("own", "pool") else 1.2816 for r in br.RULES}
    applied = {r: apply_real(r, se_table, z[r], slate_bets, scale) for r in br.RULES}
    out = {"order": order, "scale": scale, "real_slate_bets": real_bets, "caps": caps, "applied": applied}
    safe_out(HERE / "out_apply.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({"order": order, "scale": scale, "real_slate_bets": real_bets, "caps": caps}, indent=1))
    for r in order:
        print(r, {k: v for k, v in applied[r].items() if k != "leaves"})
