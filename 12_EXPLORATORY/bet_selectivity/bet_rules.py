"""W173.7: the evidence bar for arming a leaf, on per-arm (mean, game-clustered SE, rows, games). Pure; no I/O. SPEC.md."""
from statistics import NormalDist

import numpy as np

from prediction_market_bot.quant.inference import benjamini_hochberg
from prediction_market_bot.quant.variance import partial_pool

MIN_ROWS, MIN_GAMES = 60, 20
RULES = {  # name: (kind, level, min_games)
    "TODAY": ("mean", None, 20), "G50": ("mean", None, 50), "G100": ("mean", None, 100),
    "P80": ("pool", 0.80, 20), "P90": ("pool", 0.90, 20), "P95": ("pool", 0.95, 20), "P80G50": ("pool", 0.80, 50),
    "C90": ("own", 0.90, 20), "BH10": ("bh", 0.10, 20),
}
TIE_ORDER = np.array([0, 3, 2, 1])  # equal scores: RIDE, MOMENTUM, MODEL_FADE, FADE, as `route`'s max over (mean, name)
_Z = NormalDist().inv_cdf


def clustered_stats(x, leaf, game, n_leaf, n_game):
    """Per-leaf mean, game-clustered SE, rows, games of x (NaN = the arm takes no position on that row). Same CR1
    estimator as variance.clustered_mean, vectorised over leaves."""
    ok = ~np.isnan(x)
    x, leaf, game = x[ok], leaf[ok], game[ok]
    n = np.bincount(leaf, minlength=n_leaf).astype(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        mean = np.bincount(leaf, x, n_leaf) / n
        key = leaf * n_game + game
        resid = np.bincount(key, x - mean[leaf], n_leaf * n_game).reshape(n_leaf, n_game)
        g = (np.bincount(key, minlength=n_leaf * n_game).reshape(n_leaf, n_game) > 0).sum(1).astype(float)
        se = np.sqrt((resid ** 2).sum(1) * g / (g - 1.0)) / n
    return mean, se, n, g


def bounds(mean, se, level, groups=None, usable=None):
    """One-sided lower bound per (leaf, arm). groups: per leaf a pooling label (sport, market type); arms are never
    pooled together. usable: bool (leaf, arm). Without groups the bound is unpooled."""
    lo = np.full(mean.shape, -np.inf)
    z = _Z(level)
    if groups is None:
        lo[usable] = mean[usable] - z * se[usable]
        return lo
    for a in range(mean.shape[1]):
        for gr in sorted(set(groups)):
            ids = [i for i in range(len(groups)) if groups[i] == gr and usable[i, a]]
            if len(ids) == 1:
                i = ids[0]
                lo[i, a] = mean[i, a] - z * se[i, a]
            elif ids:
                out = partial_pool({i: (mean[i, a], max(se[i, a], 1e-4)) for i in ids}, level=2 * level - 1)
                for c in out["cells"]:
                    lo[c["cell"], a] = c["lo"]
    return lo


def apply_rule(name, mean, se, n, games, groups):
    """(arm index per leaf, or -1; priority per leaf = the figure the rule armed on). Arrays are (leaf, arm)."""
    kind, level, min_games = RULES[name]
    usable = (n >= MIN_ROWS) & (games >= min_games) & ~np.isnan(se) & ~np.isnan(mean)
    if kind == "mean":
        score = np.where(usable, mean, -np.inf)
    elif kind == "own":
        score = bounds(mean, se, level, usable=usable)
    elif kind == "pool":
        score = bounds(mean, se, level, groups=groups, usable=usable)
    else:  # bh: the leaf's best t among its arms, p multiplied by the arms tried
        t = np.where(usable, mean / np.maximum(se, 1e-4), -np.inf)
        best = t.argmax(1)
        ids = np.flatnonzero(usable.any(1))
        nd = NormalDist()
        p = [min(1.0, (1.0 - nd.cdf(float(t[i, best[i]]))) * int(usable[i].sum())) for i in ids]
        keep = benjamini_hochberg(p, q=level) if len(ids) else []
        arm = np.full(len(mean), -1)
        pri = np.zeros(len(mean))
        for i, k in zip(ids, keep):
            if k and mean[i, best[i]] > 0:
                arm[i], pri[i] = best[i], t[i, best[i]]
        return arm, pri
    best = TIE_ORDER[np.round(score[:, TIE_ORDER], 12).argmax(1)]
    top = score[np.arange(len(score)), best]
    return np.where(top > 0, best, -1), np.where(top > 0, top, 0.0)


def games_needed(se, games, z_alpha, effect=0.02, power=0.80):
    """Games a leaf needs for a true `effect` to clear a one-sided bar at z_alpha with the given power, from its SE at
    `games` games (SE scales as 1/sqrt(games))."""
    return games * (se * (z_alpha + _Z(power)) / effect) ** 2


def cap_bets(bets, mode):
    """bets: dicts with game, family, priority. mode: all | game1 | family1 | game2. Highest priority kept first."""
    if mode == "all":
        return list(bets)
    limit = {"game1": 1, "family1": 1, "game2": 2}[mode]
    used, out = {}, []
    for b in sorted(bets, key=lambda b: -b["priority"]):
        key = (b["game"], b["family"]) if mode == "family1" else b["game"]
        if used.get(key, 0) < limit:
            used[key] = used.get(key, 0) + 1
            out.append(b)
    return out


def rank_rules(summary):
    """summary: {world: {rule: {S, S_mcse, false_mean, armed_mean}}}. Best first by S averaged over plus2/plus4; rules within
    one Monte Carlo SE of the leader are ordered by the lower false-arm count (fair world + planted). SPEC score."""
    S = {r: (summary["plus2"][r]["S"] + summary["plus4"][r]["S"]) / 2 for r in summary["plus2"]}
    se = {r: (summary["plus2"][r]["S_mcse"] + summary["plus4"][r]["S_mcse"]) / 2 for r in S}
    false = {r: sum(summary[w][r]["false_mean"] for w in summary) / len(summary) for r in S}
    left, out = sorted(S, key=lambda r: -S[r]), []
    while left:
        lead = left[0]
        band = [r for r in left if S[lead] - S[r] <= se[lead]]
        first = min(band, key=lambda r: (false[r], -S[r]))
        out.append(first)
        left = [r for r in left if r != first]
    return out
