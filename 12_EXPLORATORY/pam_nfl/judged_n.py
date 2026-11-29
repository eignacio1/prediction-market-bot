"""H-DEPTH-PAM-6 judged n (W133.3). PRICES ONLY: no settlement, no outcome, no model_p is read. The row-level payoff
variance and the within-QB-game ICC come from simulating one yardage per QB-game from that game's own monotone price
ladder (the payoff step function is what makes rows in one ladder correlated); rows_per_game is counted from the ladder.
Usage: PYTHONPATH=src python3 12_EXPLORATORY/pam_nfl/judged_n.py [snap_dir]"""
import glob, json, sys
import numpy as np
from prediction_market_bot.quant import variance as V, costs as C

SNAP = sys.argv[1] if len(sys.argv) > 1 else "/Users/earlignacio/PredictionMarketEvidence/data/exp_output/PREGAME_SHADOW_PASSYDS"
SLOT, BAND, SEED, NSIM = "pre2h", (0.10, 0.90), 20261129, 400
EFFECTS = (0.02, 0.03, 0.05)          # net $/contract the leaf's arm must clear zero by (named; the grid is the pre-registration)
N_LEAVES = 12                          # 4 primary archetypes x 3 opponent terciles (QB-BAL folded into its nearest primary)
ALPHA, POWER = 0.05, 0.80

rows = {}
for f in sorted(glob.glob(f"{SNAP}/snap_*.jsonl")):
    for l in open(f):
        r = json.loads(l)
        if r.get("slot") != SLOT or not r.get("two_sided") or not (BAND[0] <= r["mid"] <= BAND[1]):
            continue
        rows.setdefault((r["event_ticker"], r["qb"]), {})[r["strike"]] = r   # last snapshot of a strike wins
games = {k: sorted(v.values(), key=lambda r: r["strike"]) for k, v in rows.items() if len(v) >= 3}
rng = np.random.default_rng(SEED)
y, g = [], []
for gi, (k, lad) in enumerate(games.items()):
    strikes = np.array([r["strike"] for r in lad])
    p = np.minimum.accumulate(np.array([r["mid"] for r in lad]))           # P(yds > strike), forced monotone
    u = rng.random(NSIM)
    for s in range(NSIM):
        yes = u[s] < p                                                       # one yardage per simulated game
        for r, w, pm in zip(lad, yes, p):
            side_yes = pm >= 0.5                                             # RIDE = buy the market-favoured side
            ask = r["yes_ask"] if side_yes else r["no_ask"]
            half = max(r["spread"], 0.01) / 2
            win = w if side_yes else (not w)
            y.append(float(win) - ask - C.fee_per_contract("KXNFLPASSYDS", ask, "taker", "prelive"))
            g.append((gi, s))
y = np.array(y)
cl = [f"{a}-{b}" for a, b in g]
rpg = len(y) / (len(games) * NSIM)
rho = V.icc(list(y), cl)
sd = float(y.std())
out = {"slot": SLOT, "band": BAND, "qb_games_with_ladder_so_far": len(games), "rows_per_qb_game": round(rpg, 2),
       "row_net_sd": round(sd, 4), "icc_within_qb_game": round(rho, 3), "alpha": ALPHA, "power": POWER, "leaves": N_LEAVES, "per_leaf": {}}
for e in EFFECTS:
    n = V.games_needed(sd, rpg, rho, e, alpha=ALPHA, power=POWER)
    out["per_leaf"][str(e)] = {"qb_games_per_leaf": round(n, 0), "qb_games_all_leaves": round(n * N_LEAVES, 0)}
print(json.dumps(out, indent=1))
