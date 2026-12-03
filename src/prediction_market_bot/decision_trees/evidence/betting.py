"""W138.3: a betting-martingale e-process for a node's net being > 0 when the payoff is bounded and heavily skewed (a longshot
contract pays mostly zeros and, rarely, a large win). The Gaussian mixture e-process in sequential.py needs the look's mean to be
near normal with a usable variance; for a contract at all-in cost c that is false at few games (the mean is a handful of rare
wins). This one needs only that the payoff is BOUNDED, and no variance estimate.

Construction (test supermartingale by betting; Shafer & Vovk, "Game-Theoretic Probability", 2001/2019; Waudby-Smith & Ramdas,
"Estimating means of bounded random variables by betting", JRSSB 2024, Sec. 3-4 for the predictable plug-in bet): a game g at a
node holds rows i with all-in cost c_i in (0, 1) and payoff y_i in [0, 1], so net x_i = y_i - c_i lies in [-c_i, 1 - c_i]. With
s_g = sum_i x_i and B_g = sum_i c_i (the stake at risk in the game) let

    X_g = s_g / B_g          in [-1, +inf)   (return on stake; the loss side is bounded by -1, which is all the bet needs)
    K_k = prod_{looks j<=k} prod_{g in look j} (1 + lam_j X_g),     lam_j in [0, LAM_MAX], LAM_MAX < 1,

with lam_j fixed from games of looks BEFORE j (predictable). If every game's expected net given its row set is <= 0, then
E[1 + lam X_g | past] <= 1 and 1 + lam X_g >= 1 - lam > 0, so K is a non-negative supermartingale started at 1 and Ville's
inequality gives P(K ever >= 1/alpha) <= alpha: the same guarantee as sequential.py, for any bounded payoff, however skewed, at any
number of games per look. The null is "net <= 0 for the game's own row set" (the unit is the game, as everywhere in router v2:
rows of one game are one observation). Costs are known before the outcome, so B_g does not peek at y; c is read off the settled
net the way pipeline.null_row_sd does (c = 1 - x for a win, -x for a loss).

The bet (aGRAPA-style, shrunk): lam_j = clip( max(S1, 0) / max(S2, SQ), 0, LAM_MAX ) where over the node's earlier games
S1 = sum X_g, S2 = sum X_g^2 (the growth-optimal bet is mean / second moment) and SQ = sum of the second moment X_g would have
if its net were 0 (the pipeline's null floor: sds of rows of one game add). The SQ floor keeps a handful of lucky early wins from
sizing a large bet: until the data's own second moment exceeds the null's, the bet is the null-sized one.

When it applies: bounded payoffs per contract (every Kalshi binary), games as units, nets after the exact fee. When it doesn't:
a net that is not a contract payoff (use sequential.py), or games that are not independent of each other (neither process is
valid then). Never used on a look that has not settled.
"""
from __future__ import annotations

import math
from typing import Dict, Iterable, List, Tuple

LAM_MAX = 0.5  # < 1; also keeps 1 + lam X > 0 if a stake were mis-read by up to 2x


def cost_of(x: float) -> float:
    """All-in cost per contract read off the realised net (win: 1 - x, loss: -x), clamped like pipeline.null_row_sd."""
    c = 1.0 - x if x > 0 else -x
    return min(0.99, max(0.01, c))


def game_returns(nets_by_game: Dict[str, List[float]]) -> Dict[str, Tuple[float, float]]:
    """{game: [row nets]} -> {game: (X_g, q_g)}: return on stake, and its second moment under net = 0 (rows of a game fully
    correlated: the row sds sqrt(c(1-c)) add, then divide by the stake)."""
    out = {}
    for g, xs in nets_by_game.items():
        b = sum(cost_of(x) for x in xs)
        sd = sum(math.sqrt(cost_of(x) * (1.0 - cost_of(x))) for x in xs)
        out[g] = (sum(xs) / b, (sd / b) ** 2)
    return out


def bet_fraction(s1: float, s2: float, sq: float, lam_max: float = LAM_MAX) -> float:
    den = max(s2, sq)
    if s1 <= 0.0 or den <= 0.0:
        return 0.0
    return min(lam_max, s1 / den)


def log_wealth(lam: float, xs: Iterable[float]) -> float:
    """sum_g log(1 + lam X_g). X_g >= -1 up to a mis-read stake; lam <= LAM_MAX keeps the argument positive down to X = -2."""
    return sum(math.log1p(lam * x) for x in xs)


def update(stats: List[float], xs: List[float], qs: List[float]) -> None:
    """stats = [S1, S2, SQ, games]; fold in a look's games AFTER its increment was scored."""
    stats[0] += sum(xs)
    stats[1] += sum(x * x for x in xs)
    stats[2] += sum(qs)
    stats[3] += len(xs)


def increment(stats: List[float], returns: Dict[str, Tuple[float, float]], lam_max: float = LAM_MAX) -> float:
    """log E for one look at one node: the bet is set from `stats` (games before this look), then applied to this look's games.
    Does not mutate `stats`; the caller calls update() once the look is scored."""
    lam = bet_fraction(stats[0], stats[1], stats[2], lam_max)
    return log_wealth(lam, (x for x, _ in returns.values()))
