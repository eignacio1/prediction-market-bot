"""W98.1 Part B: late-game (last 5 minutes of regulation) scoring table from the event store, with empty-net goals.

Per game: score margin at 5:00 and 2:00 left in the 3rd, goals by side in (5:00,2:00] and (2:00,0:00], and how many of
those were scored into an empty net (the conceding side's goalie flag is 0). Regulation only (period <= 3).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

W1, W2 = 300, 120   # seconds left: window 1 = (300,120], window 2 = (120,0]


def late_table(ev: pd.DataFrame) -> pd.DataFrame:
    g = ev[(ev["type"] == "goal") & (ev["period"] <= 3)].copy()
    g["home_goal"] = g["owner_is_home"].astype(bool)
    # the goalie flag on the event row is the state when the goal was scored; scoring side's opponent has goalie==0 => empty net
    g["en"] = np.where(g["home_goal"], g["away_goalie"] == 0, g["home_goalie"] == 0)
    g["abs_left"] = (3 - g["period"]) * 1200 + g["time_remaining_s"]   # seconds left in regulation
    rows = []
    for gid, d in g.groupby("game_id"):
        hl = d[d.home_goal]; al = d[~d.home_goal]
        def n(df, lo, hi, en=None):
            m = (df.abs_left <= hi) & (df.abs_left > lo)
            if en is not None: m &= df.en == en
            return int(m.sum())
        h5 = int((hl.abs_left > W1).sum()); a5 = int((al.abs_left > W1).sum())
        h2 = h5 + n(hl, W2, W1); a2 = a5 + n(al, W2, W1)
        rows.append(dict(game_id=gid, h_at5=h5, a_at5=a5, h_at2=h2, a_at2=a2,
                         h_w1=n(hl, W2, W1), a_w1=n(al, W2, W1), h_w2=n(hl, -1, W2), a_w2=n(al, -1, W2),
                         h_w2_en=n(hl, -1, W2, True), a_w2_en=n(al, -1, W2, True),
                         h_w1_en=n(hl, W2, W1, True), a_w1_en=n(al, W2, W1, True),
                         h_early=int((hl.abs_left > W1).sum()), a_early=int((al.abs_left > W1).sum()),
                         h_all=len(hl), a_all=len(al), en_all=int(d.en.sum())))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------------
# v2 simulation: 55:00 of base scoring, then two late windows whose goal rates depend on the score state (empty-net regime).
# Applies when: regulation scoring needs the end-of-game state (leader/trailer pull-the-goalie effects); it does not apply to
# playoff OT. Known answer: with all state multipliers == 1 and no late window mass moved, totals equal the base Poisson.
# ---------------------------------------------------------------------------------------------------------------------
WIN_MIN = (3.0, 2.0)   # minutes in window 1 (5:00->2:00) and window 2 (2:00->0:00)


def _state(d: np.ndarray) -> np.ndarray:
    """margin of the side (own - other) -> 0: down 2+, 1: down 1, 2: tied, 3: up 1, 4: up 2+."""
    return np.clip(d, -2, 2).astype(int) + 2


def fit_late(tab: pd.DataFrame, lam_h: np.ndarray, lam_a: np.ndarray) -> np.ndarray:
    """Goals per (rate-weighted) minute for each window x state, from training games only. Returns array (2, 5).
    Exposure for a side is minutes * lam_side / lam_bar, so team strength is held out of the state effect."""
    lam_bar = float(np.mean(np.r_[lam_h, lam_a]))
    num = np.zeros((2, 5)); den = np.zeros((2, 5))
    for w, (dh, gh, ga) in enumerate(((tab.h_at5 - tab.a_at5, tab.h_w1, tab.a_w1), (tab.h_at2 - tab.a_at2, tab.h_w2, tab.a_w2))):
        dh = dh.to_numpy()
        for d, g, lam in ((dh, gh.to_numpy(), lam_h), (-dh, ga.to_numpy(), lam_a)):
            s = _state(d)
            np.add.at(num[w], s, g)
            np.add.at(den[w], s, WIN_MIN[w] * lam / lam_bar)
    return num / np.maximum(den, 1e-9)


def simulate_v2(lam_h: float, lam_a: float, base: np.ndarray, lam_bar: float, k: float, p_home_ot: float, n: int, seed: int,
                tie_odds: float = 1.0, early_scale: float = 1.0):
    from prediction_market_bot.nhl_engine.goals import GoalSample
    rng = np.random.default_rng(seed)
    g = rng.gamma(k, 1.0 / k, size=n) if np.isfinite(k) else np.ones(n)
    h = rng.poisson(lam_h * g * early_scale * 55.0 / 60.0); a = rng.poisson(lam_a * g * early_scale * 55.0 / 60.0)
    # the 5:00-minute stretch before 55:00 is folded into the first 55 minutes' rate; late windows start at 5:00 left
    # so the first stage covers 0..55 and the late stage 55..60 (window 1 = 55..58, window 2 = 58..60).
    for w in (0, 1):
        sh = _state(h - a); sa = _state(a - h)
        h = h + rng.poisson(base[w][sh] * WIN_MIN[w] * lam_h / lam_bar)
        a = a + rng.poisson(base[w][sa] * WIN_MIN[w] * lam_a / lam_bar)
    if tie_odds != 1.0:
        wgt = np.where(h == a, tie_odds, 1.0)
        idx = rng.choice(n, size=n, p=wgt / wgt.sum()); h, a = h[idx], a[idx]
    tie = h == a
    hw = rng.random(n) < p_home_ot
    return GoalSample(h + (tie & hw), a + (tie & ~hw), h, a)


def early_scale(tab: pd.DataFrame) -> float:
    """Scale on the first-55-minute rate that keeps expected regulation goals equal to the base model's (late windows carry
    their measured share instead of the flat 5/60). From training games only."""
    tot = float((tab.h_all + tab.a_all).mean()); late = float((tab.h_w1 + tab.a_w1 + tab.h_w2 + tab.a_w2).mean())
    return (tot - late) / (tot * 55.0 / 60.0)


# ---------------------------------------------------------------------------------------------------------------------
# v3 (W182.4): the same three pieces (0-55, 55-58, 58-60) as exact score tables. The late rates follow the score goal by goal instead of the score at the
# start of the window, down or up three is its own state, and each side's 55-minute count is Binomial(n, mean / n): real counts are narrower than Poisson
# (variance 0.92 of the mean, 2022-23..2024-25). The two rates are re-solved per game so expected regulation goals and the winner price do not move.
# ---------------------------------------------------------------------------------------------------------------------
SIDE = 20                                          # regulation goals per side 0..19
STEP_S = 6                                         # seconds per step of the late chain


def _binomial(mean: np.ndarray, n: int) -> np.ndarray:
    """(games, SIDE) pmf: Binomial(n, mean / n), or Poisson when n is 0."""
    from math import lgamma
    k = np.arange(SIDE)
    mean = np.asarray(mean, float)[:, None]
    lf = np.array([lgamma(x + 1) for x in k])
    if not n:
        p = np.exp(k * np.log(mean) - mean - lf)
    else:
        q = mean / n
        ln = np.array([lgamma(n + 1) - lgamma(n - x + 1) if x <= n else -np.inf for x in k])
        p = np.exp(ln - lf + k * np.log(q) + np.maximum(n - k, 0) * np.log1p(-q))
    return p / p.sum(axis=1, keepdims=True)


def piece_tables(lh: np.ndarray, la: np.ndarray, params: dict) -> np.ndarray:
    """(games, SIDE, SIDE) regulation scores for rates (lh, la). ``params``: rates (2 windows x score states, goals over the side's expected goals for the
    time), share55 (share of regulation goals before 55:00), n (binomial size, 0 = Poisson), tie (weight on a tied regulation score)."""
    lh, la = np.atleast_1d(np.asarray(lh, float)), np.atleast_1d(np.asarray(la, float))
    base = np.asarray(params["rates"], float)
    clip = (base.shape[1] - 1) // 2
    i, j = np.indices((SIDE, SIDE))
    sh, sa = np.clip(i - j, -clip, clip) + clip, np.clip(j - i, -clip, clip) + clip
    # first piece: share55 of each side's expected goals
    t = _binomial(lh * params["share55"], params["n"])[:, :, None] * _binomial(la * params["share55"], params["n"])[:, None, :]
    for w, minutes in enumerate(WIN_MIN):
        ph = np.minimum(base[w][sh][None] * (lh[:, None, None] * STEP_S / 3600), 1.0)
        pa = np.minimum(base[w][sa][None] * (la[:, None, None] * STEP_S / 3600), 1.0)
        ph[:, -1, :] = 0.0
        pa[:, :, -1] = 0.0
        both, only_h, only_a = ph * pa, ph * (1 - pa), pa * (1 - ph)
        for _ in range(int(minutes * 60 / STEP_S)):
            x, y, z = t * only_h, t * only_a, t * both
            t = t - x - y - z
            t[:, 1:, :] += x[:, :-1, :]
            t[:, :, 1:] += y[:, :, :-1]
            t[:, 1:, 1:] += z[:, :-1, :-1]
    t[:, i == j] *= params["tie"]
    return t / t.sum(axis=(1, 2), keepdims=True)


def endgame_tables(lh: np.ndarray, la: np.ndarray, win: np.ndarray, p_home_ot: float, params: dict, iters: int = 4) -> np.ndarray:
    """``piece_tables`` with the two rates re-solved so each game's expected regulation goals are lh + la and its home win price is ``win``."""
    lh, la, win = (np.atleast_1d(np.asarray(v, float)) for v in (lh, la, win))
    i, j = np.indices((SIDE, SIDE))
    target = np.column_stack([lh + la, win])
    x = np.column_stack([np.log(lh + la), np.log(lh / la)])

    def run(x):
        total, share = np.exp(x[:, 0]), 1 / (1 + np.exp(-x[:, 1]))
        t = piece_tables(total * share, total * (1 - share), params)
        return t, np.column_stack([(t * (i + j)).sum(axis=(1, 2)), t[:, i > j].sum(axis=1) + p_home_ot * t[:, i == j].sum(axis=1)])

    jac = None
    for _ in range(iters):
        t, y = run(x)
        if jac is None:                             # one Jacobian is enough: the map is close to linear
            jac = np.stack([(run(x + 1e-3 * np.eye(2)[n])[1] - y) / 1e-3 for n in range(2)], axis=2)
        x = x - np.linalg.solve(jac, (y - target)[:, :, None])[:, :, 0]
    t, y = run(x)
    if np.abs(y - target).max() > 2e-3:
        raise ValueError(f"endgame_tables did not converge: {np.abs(y - target).max()}")
    return t


# Fit on 2022-23..2024-25 and judged once on 2025-26 (12_EXPLORATORY/nhl_182/endgame.py, endgame_fit.json). Rows: 55-58, 58-60; columns: down 3+ .. up 3+.
ENDGAME_PARAMS = dict(rates=((0.9920421149369176, 1.2735510871735696, 0.9740184781225899, 0.7523549887785377, 0.9152950062918409, 2.3895194907468738, 1.2520059150271068),
                             (0.8096830786215918, 1.6830968280762004, 1.8702094525787267, 0.6301286287404531, 5.630968900992103, 5.789030808422491, 0.9285898348934022)),
                      share55=0.8723143292167146, n=0, tie=1.098804)


def base_win(lam_h: float, lam_a: float, k: float, p_home_ot: float, tie_odds: float) -> float:
    """The home win price of the unmodified score model (``goals.simulate`` without sampling): shared-gamma counts with ``tie_odds`` on the tie."""
    from math import lgamma
    i, j = np.indices((SIDE, SIDE))
    lf = np.array([lgamma(x + 1) for x in range(SIDE)])
    if np.isfinite(k):
        lg = np.array([lgamma(k + x) for x in range(2 * SIDE)])
        logp = lg[i + j] - lgamma(k) - lf[i] - lf[j] + k * np.log(k / (k + lam_h + lam_a)) + i * np.log(lam_h / (k + lam_h + lam_a)) + j * np.log(lam_a / (k + lam_h + lam_a))
    else:
        logp = i * np.log(lam_h) - lam_h - lf[i] + j * np.log(lam_a) - lam_a - lf[j]
    t = np.exp(logp)
    t[i == j] *= tie_odds
    t /= t.sum()
    return float(t[i > j].sum() + p_home_ot * t[i == j].sum())


def simulate_endgame(lam_h: float, lam_a: float, k: float, p_home_ot: float, n: int, seed: int, tie_odds: float = 1.0):
    """``goals.simulate`` with the regulation score from the three-piece model (W182.4): the same expected regulation goals and winner price."""
    from prediction_market_bot.nhl_engine.goals import GoalSample
    t = endgame_tables(lam_h, lam_a, base_win(lam_h, lam_a, k, p_home_ot, tie_odds), p_home_ot, ENDGAME_PARAMS)[0]
    rng = np.random.default_rng(seed)
    h, a = np.divmod(rng.choice(SIDE * SIDE, size=n, p=t.ravel()), SIDE)
    tie = h == a
    hw = rng.random(n) < p_home_ot
    return GoalSample(h + (tie & hw), a + (tie & ~hw), h, a)
