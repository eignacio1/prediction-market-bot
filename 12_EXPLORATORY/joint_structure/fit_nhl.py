"""W161.4 item 3, NHL: fit s_share (player_layer_v1.LAYER_VERSIONS) on games that tipped before 2026-01-20 only; objective = squared normal-score gap over the three skater pairs
(points x team goals, goals x team goals, teammates' points), same jitter on both sides. Run: PYTHONPATH=src python3 fit_nhl.py <nhl_all.pkl> <out.json> [n_games]"""
import json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A, atlas_nhl as AH
from prediction_market_bot.nhl_engine import player_layer_v1 as PL
CUT = "2026-01-20"
PAIRS = ("skater_pts_x_team_goals", "skater_goals_x_team_goals", "teammates_pts")


def split_games(data, which):
    return [g for g in data["games"] if (g["tip"][:10] < CUT) == (which == "train")]


def eval_s(games, lg, s, version_params=None):
    PL.LAYER_VERSIONS["_probe"] = {"s_share": s}
    units = []
    for gm in games:
        g = AH.with_layer(gm, lg, "_probe")
        units += [u for u in AH.game_units(gm, g, None, np.random.default_rng(gm["gid"] % 100000)) if u["pair"] in PAIRS]
    res = A.summarize(units, 200)
    del PL.LAYER_VERSIONS["_probe"]
    return {k: (v["rho_draws"], v["rho_real"]) for k, v in res.items()}


if __name__ == "__main__":
    data = pickle.load(open(sys.argv[1], "rb"))
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 350
    tr = split_games(data, "train")
    rng = np.random.default_rng(1)
    tr = [tr[i] for i in sorted(rng.choice(len(tr), min(n, len(tr)), replace=False))]
    out = {}
    for s in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        r = eval_s(tr, data["league"], s)
        l = sum((d - re) ** 2 for d, re in r.values())
        out[s] = dict(loss=l, pairs=r)
        print(s, round(l, 5), {k: (round(a, 3), round(b, 3)) for k, (a, b) in r.items()}, flush=True)
    best = min(out, key=lambda k: out[k]["loss"])
    # refine around the best
    for s in (best - 0.1, best + 0.1):
        if s > 0:
            r = eval_s(tr, data["league"], s)
            l = sum((d - re) ** 2 for d, re in r.values())
            out[s] = dict(loss=l, pairs=r)
            print(s, round(l, 5), flush=True)
    best = min(out, key=lambda k: out[k]["loss"])
    json.dump(dict(best_s_share=best, grid={str(k): v for k, v in out.items()}, n_train_games=len(tr), cut=CUT), open(safe_out(sys.argv[2]), "w"), indent=1)
    print("best", best)
