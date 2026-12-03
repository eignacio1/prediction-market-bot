"""W138.3 synthetic check of the betting e-process against the Gaussian e-process router v2 uses today (sequential.py with the
binary-null variance floor and the running posterior as prior), on a lottery payoff: one row per game at all-in cost c, win
probability c + delta (true net = delta). delta = 0 is the null (Type I: P(e ever >= 10) must be <= 0.10); delta > 0 is power.
Synthetic only: no logged row is read. Run: PYTHONPATH=src python3 12_EXPLORATORY/pot_of_gold_evidence/validity_sim.py > validity_sim_out.txt"""
import math
import random

from prediction_market_bot.decision_trees.evidence import betting as B
from prediction_market_bot.decision_trees.evidence import pipeline as P
from prediction_market_bot.decision_trees.evidence import sequential as S

NEED = math.log(10)


def run(c, games_per_look, looks, sims, seed, delta=0.0):
    rng = random.Random(seed)
    hit_b = hit_g = 0
    for _ in range(sims):
        st = [0.0, 0.0, 0.0, 0]
        le_b = mx_b = le_g = mx_g = 0.0
        m, v = 0.0, 0.10 ** 2
        for _k in range(looks):
            nets = {f"g{g}": [(1 - c) if rng.random() < c + delta else -c] for g in range(games_per_look)}
            rets = B.game_returns(nets)
            le_b += B.increment(st, rets)
            mx_b = max(mx_b, le_b)
            B.update(st, [x for x, _ in rets.values()], [q for _, q in rets.values()])
            flat = [(sum(x), len(x)) for x in nets.values()]
            n = sum(k for _, k in flat)
            mean = sum(s for s, _ in flat) / n
            g = len(flat)
            se2 = g / (g - 1) * sum((s - mean * k) ** 2 for s, k in flat) / n ** 2
            se2 = max(se2, sum(sum(P.null_row_sd(x) for x in xs) ** 2 for xs in nets.values()) / n ** 2)
            le_g += S.log_e_increment(mean, se2, m, v)
            mx_g = max(mx_g, le_g)
            p = 1 / v + 1 / se2
            m, v = (m / v + mean / se2) / p, 1 / p
        hit_b += mx_b >= NEED
        hit_g += mx_g >= NEED
    return hit_b / sims, hit_g / sims


if __name__ == "__main__":
    print("cost 0.09, 26 weekly looks, 800 sims per cell; P(e ever >= 10); Type I bound 0.10 at true net 0")
    for delta in (0.0, 0.02, 0.04, 0.08):
        for gpl in (10, 39):
            b, g = run(0.09, gpl, 26, 800, 3, delta)
            print(f"true net {delta:+.2f}  games/look {gpl:>2}  betting {b:.3f}  gaussian {g:.3f}")
