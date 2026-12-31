"""NBA engine joint with a shared latent (W113.3, B-086): same-player and teammate legs priced from one draw.

W110.4 measured the props layer (``props.py``) wrong where legs share a player: points x threes realised covariance +0.091
vs engine +0.005, teammates' points negative where realised is positive. Cause: each player's other stats were drawn
independently of the player's points, and teammates split a fixed team total with no common cause.

Here one game draw (team points T, margin from the engine's own ``simulate``) gets, per team, these shared latents:
  * pace   = T / mean team points   (every rate stat scales with it)
  * blowout = how far |margin| exceeds a threshold: starters lose minutes, the bench and the "rest" bucket gain them
  * minutes  M_i = mpg_i * exp(s_min * e_i) * blowout factor   (e_i a player-night draw)
  * form     u_i, a player-night draw shared by the player's usage weight, his three-point rate and his assist rate
Points are a multinomial split of T with weights rate_i * M_i * exp(s_use * u_i) (+ a rest bucket), so a usage shift lowers a
teammate's points while a common minutes cut lifts nobody's. Threes are Binomial(points // 3, q_i * exp(s3 * u_i)), so threes are
part of points. Rebounds and assists are negative-binomial around rate * M_i * pace^beta (assists also load on form).

When it applies: pre-game, with per-player trailing means and minutes (point-in-time) and the engine's team points draws.
When it does not: it does not decide who plays (the caller passes expected minutes, 0 for out) and rebounds/assists carry no
team-total cap (a leg never needs one). The team's points, hence moneyline / spread / total / team total, are the engine's
own draws and are returned unchanged: this module only adds the player layer.
"""
from __future__ import annotations

import copy
import json
import os
from dataclasses import dataclass, replace
from typing import Mapping, Sequence

import numpy as np

STATS = ("points", "rebounds", "assists", "threes")

TRIM_SWITCH = "PM_NBA_TRIM_CENTRE"


def trim_centred() -> bool:
    """W187.1 (default OFF). On: the board's NBA draw keeps each player's average minutes at what his price used, so a blowout still
    moves minutes from starters to the bench game by game but no longer takes about 1.5 points off every star."""
    return os.environ.get(TRIM_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


FLOOR_SWITCH = "PM_NBA_THREE_FLOOR"


def three_floor_on() -> bool:
    """W187.1 (default OFF). On: the board's NBA draw keeps each player's made-threes average at his rate. Threes are drawn from
    whole threes of points scored (points // 3), which ran them about 0.14 a game low on 2021-22 to 2024-25."""
    return os.environ.get(FLOOR_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


SOLVE_SWITCH = "PM_NBA_SOLVE_POINTS"


def solve_points_on() -> bool:
    """W188.4 (default OFF). On: in a team-game with room, the board's NBA draw gives each named player a weight under which his drawn
    mean points equal his price, the team's points still adding to the drawn total. Sharing one total by weights otherwise cuts a
    star when the players' prices nearly fill it. A team whose prices plus the bench's floor exceed the total is left as it was."""
    return os.environ.get(SOLVE_SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def _solve_tilt(T: np.ndarray, w: np.ndarray, w_rest: np.ndarray, target: np.ndarray, rounds: int = 30) -> np.ndarray:
    """(k,) multipliers on the (n, k) weights ``w`` so that mean(T * share) equals ``target``; no random number is consumed. Each
    round moves every player by target / got, then the named group's common scale by its odds against the rest bucket."""
    tm, want = float(T.mean()), float(target.sum())
    tilt = np.ones(len(target))
    for _ in range(rounds):
        wk = w * tilt
        got = (T[:, None] * (wk / (wk.sum(axis=1) + w_rest)[:, None])).mean(axis=0)
        if np.abs(got - target).max() < 0.02:
            break
        tilt *= target / np.maximum(got, 1e-9)
        named = (w * tilt).sum(axis=1)
        scale = 1.0
        for _ in range(3):
            g = float((T * scale * named / (scale * named + w_rest)).mean())
            scale *= (want / (tm - want)) / (g / max(tm - g, 1e-9))
        tilt *= scale
    return tilt


MINUTES_STAMP = "minutes_priced_drawn"


def minutes_stamp(sides: Mapping) -> str:
    """JSON {"side:player code": [minutes the price used, mean minutes drawn]} for ``sides`` = {side: (names, roster, draws)}.
    With the points solve on (W188.4) each list also carries [priced points, mean points drawn, 1 if the team-game was solved]."""
    from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname
    out, points = {}, solve_points_on()
    for side, (names, ros, d) in sides.items():
        for i, (n, m, x) in enumerate(zip(names, ros.mpg, d.minutes.mean(axis=0))):
            row = [round(float(m), 2), round(float(x), 2)]
            if points:
                row += [round(float(ros.mu["points"][i]), 2), round(float(d.stat["points"][:, i].mean()), 2), int(d.solved)]
            out[f"{side}:{_initial(n)}{_norm_surname(n)}"] = row
    return json.dumps(out, sort_keys=True, separators=(",", ":"))


@dataclass(frozen=True)
class JointParams:
    """Latent scales. Defaults are the values fitted on the 2024-25 season (random search, 200 games after the first 60, 70 draws of params; see 12_EXPLORATORY/sgp_correlation/fit_joint.py and fit_joint_2024-25.json)."""
    blow_thresh: float = 4       # |margin| above which starters start to sit
    blow_k: float = 0.19502           # fraction of starter minutes lost at a 23+ point margin
    s_min: float = 0.10618            # sd of log minutes (foul trouble, rotation)
    s_use: float = 0.2832            # sd of log usage weight (player-night form)
    s_three: float = 0.23287          # loading of form on the three-point share of the player's points
    s_reb: float = 0.06697             # loading of form on rebounds (fitted; 0 = rebounds follow minutes and pace only)
    s_ast: float = 0.02839            # loading of form on assists
    rest_floor: float = 0.03       # least share of team points left to players outside the modelled roster
    beta_reb: float = -0.16905        # elasticity of rebounds to the game's pace (T / mean T)
    beta_ast: float = 0.0
    r_reb: float = 14.0            # negative-binomial dispersion (var = m + m^2 / r)
    r_ast: float = 12.0
    max_min: float = 42.0
    # W114.4 team pool (default 0 = off: the 2024-25 fit, fit_joint_2024-25_w114.json, did not improve held-out teammate legs; see RESULT_W114_4.md): one usage pool per team per game (the shares sum to the team's possessions used).
    s_pool: float = 0.0             # sd of the team-level log weight of the non-modelled bucket: when the bench/rest takes less, every named teammate scores more
    s_tmin: float = 0.0             # sd of a team-level log-minutes shock shared by all named players (game script, rotation)
    gamma_ast: float = 0.0          # elasticity of a player's assists to his teammates' made shots (team points less his own, vs expectation)
    gamma_reb: float = 0.0          # elasticity of rebounds to the game's misses (opponent points below expectation -> more misses)
    # W161.4 copula: None = off (the default; no random number is consumed, output bit-identical). (r_pr, r_pa, r_ra) = target Gaussian-copula (normal-score) correlations of a
    # player's (points, rebounds), (points, assists), (rebounds, assists). Each player's rebound and assist draws are REORDERED across draws to follow a latent with that
    # correlation (Iman-Conover): every marginal is exactly unchanged, points / threes / team scores are never touched.
    cop: tuple | None = None
    # W167.5 level corrections, all off by default (off = no random number consumed, output bit-identical).
    # blow_center: the blowout minutes factor (and the rest bucket's) is divided by its own mean over the draws, so expected minutes equal the caller's trailing minutes,
    # which already contain the average blowout. avail: the points split draws each teammate in or out with ``JointRoster.p_play``; a player's own draws are always
    # conditional on playing. three_floor: threes are Binomial(points // 3, q), so q is rescaled by mean(points / 3) / mean(points // 3) to keep the player's three rate.
    blow_center: bool = False
    avail: bool = False
    three_floor: bool = False
    # W188.4 (default off = bit-identical): solve the points weights to the players' prices where the team has room. Not applied with
    # ``avail`` or a ``usage`` tilt, whose target is not the roster mean.
    solve_points: bool = False


@dataclass(frozen=True)
class JointRoster:
    """Expected per-game stats and minutes of each modelled player (same order everywhere)."""
    players: tuple[str, ...]
    mpg: Sequence[float]
    mu: Mapping[str, Sequence[float]]      # per-game means for points / rebounds / assists / threes
    team_mean_pts: float
    usage: Sequence[float] | None = None   # multiplicative tilt on a player's scoring weight (a lineup / usage-shift factor); 1 = none
    p_play: Sequence[float] | None = None  # pre-game probability each player plays (``play_probability``); read only when JointParams.avail


@dataclass(frozen=True)
class JointDraws:
    """(n, k) integer draws per stat for the k players, the (n,) rest-bucket points, and the shared latents."""
    players: tuple[str, ...]
    stat: dict
    rest_points: np.ndarray
    minutes: np.ndarray
    pace: np.ndarray
    solved: bool = False   # W188.4: the points weights were solved to the prices


def _rates(roster: JointRoster):
    mpg = np.maximum(np.asarray(roster.mpg, float), 1.0)
    return mpg, {s: np.maximum(np.asarray(roster.mu[s], float), 1e-6) / mpg for s in STATS}


def _split(total: np.ndarray, w: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Exact multinomial(total_t, w_t / sum w_t) per row by sequential binomials; (n, k) with column order of ``w``."""
    n, k = w.shape
    out = np.zeros((n, k), dtype=np.int64)
    remaining = np.asarray(total, np.int64).copy()
    rem_w = w.sum(axis=1)
    for j in range(k - 1):
        p = np.clip(w[:, j] / np.maximum(rem_w, 1e-12), 0.0, 1.0)
        x = rng.binomial(remaining, p)
        out[:, j] = x
        remaining = remaining - x
        rem_w = rem_w - w[:, j]
    out[:, k - 1] = remaining
    return out


def _nb(mean: np.ndarray, r: float, rng: np.random.Generator) -> np.ndarray:
    lam = rng.gamma(r, np.maximum(mean, 1e-9) / r)
    return rng.poisson(lam).astype(np.int64)


def simulate_team(team_pts: np.ndarray, margin_abs: np.ndarray, roster: JointRoster, rng: np.random.Generator,
                  p: JointParams = JointParams(), opp_pts: np.ndarray | None = None, opp_mean_pts: float | None = None) -> JointDraws:
    """Player stats for one team from the engine's draws of the team's points and the game's |margin|.

    W114.4: the team is ONE usage pool. Points are a multinomial split of T over the named players plus a rest bucket, so the shares
    sum to T; a team-level latent moves the rest bucket's weight (``s_pool``) and the named players' minutes together (``s_tmin``),
    which gives teammates positive covariance the fixed split alone cannot. Assists load on the teammates' made shots (T less the
    player's own points, ``gamma_ast``); rebounds load on the game's misses, proxied by the opponent scoring below its mean
    (``gamma_reb``, needs ``opp_pts``)."""
    twin = copy.deepcopy(rng) if p.solve_points else None      # W188.4: the same stream, for the unsolved rebounds and assists
    T = np.asarray(team_pts, np.int64)
    n, k = len(T), len(roster.players)
    mpg, rate = _rates(roster)
    pace = np.maximum(T, 1) / roster.team_mean_pts
    blow = np.clip((np.asarray(margin_abs, float) - p.blow_thresh) / 15.0, 0.0, 1.0)            # (n,)
    starter = np.clip((mpg - 20.0) / 12.0, -1.0, 1.0)                                          # +1 starter, -1 deep bench
    fac = 1.0 - p.blow_k * blow[:, None] * starter[None, :]                                    # (n, k)
    rest_fac = 1.0 + 2.0 * p.blow_k * blow
    if p.blow_center:
        fac, rest_fac = fac / fac.mean(axis=0), rest_fac / rest_fac.mean()
    e = rng.standard_normal((n, k))
    u = rng.standard_normal((n, k))
    z_min = rng.standard_normal((n, 1))
    z_pool = rng.standard_normal(n)
    minutes = np.clip(mpg[None, :] * np.exp(p.s_min * e - 0.5 * p.s_min ** 2 + p.s_tmin * z_min - 0.5 * p.s_tmin ** 2) * fac,
                      0.0, p.max_min)
    tilt = np.ones(k) if roster.usage is None else np.asarray(roster.usage, float)
    w_pts = (rate["points"] * tilt)[None, :] * minutes * np.exp(p.s_use * u - 0.5 * p.s_use ** 2)
    pp = None if not p.avail or roster.p_play is None else np.clip(np.asarray(roster.p_play, float), 0.0, 1.0)
    named = rate["points"] * mpg if pp is None else rate["points"] * mpg * pp
    uncovered = max(roster.team_mean_pts - float(named.sum()), p.rest_floor * roster.team_mean_pts)
    solved = False
    w_rest = uncovered * rest_fac * np.exp(p.s_pool * z_pool - 0.5 * p.s_pool ** 2)           # bench soaks up blowouts; team-level pool shock
    if pp is None:
        if p.solve_points and roster.usage is None and named.sum() <= (1.0 - p.rest_floor) * T.mean():
            w_pts = w_pts * _solve_tilt(T, w_pts, w_rest, named)
            solved = True
        parts = _split(T, np.hstack([w_pts, w_rest[:, None]]), rng)
        pts, rest = parts[:, :k], parts[:, k]
    else:
        arng = np.random.default_rng([int(T.sum()) & 0xFFFFFFFF, 167])
        here = arng.random((n, k)) < pp[None, :]
        w_here = w_pts * here
        parts = _split(T, np.hstack([w_here, w_rest[:, None]]), rng)
        pts, rest = parts[:, :k], parts[:, k]
        # a player's own marginal is conditional on his playing: where he was drawn out, draw his share against the teammates who are in
        denom = w_here.sum(axis=1) + w_rest
        alone = arng.binomial(T[:, None], w_pts / (w_pts + denom[:, None]))
        pts = np.where(here, pts, alone)
    q = np.clip(3.0 * rate["threes"] / np.maximum(rate["points"], 1e-6), 0.0, 0.9)             # share of a player's points from threes
    q_n = np.clip(q[None, :] * np.exp(p.s_three * u - 0.5 * p.s_three ** 2), 0.0, 0.95)
    if p.three_floor:
        lift = (pts / 3.0).mean(axis=0) / np.maximum((pts // 3).mean(axis=0), 1e-9)
        q_n = np.clip(q_n * lift[None, :], 0.0, 0.95)
    threes = rng.binomial(pts // 3, q_n)
    miss = np.ones((n, 1))
    if opp_pts is not None and p.gamma_reb:
        miss = (np.maximum(np.asarray(opp_pts, float), 1.0) / float(opp_mean_pts or np.mean(opp_pts)))[:, None] ** (-p.gamma_reb)
    own = np.maximum(T[:, None] - pts, 1.0) / np.maximum(roster.team_mean_pts - (rate["points"] * mpg)[None, :], 1.0)   # teammates' makes vs expectation
    makes = own ** p.gamma_ast
    reb = _nb(rate["rebounds"][None, :] * minutes * pace[:, None] ** p.beta_reb * miss * np.exp(p.s_reb * u - 0.5 * p.s_reb ** 2), p.r_reb, rng)
    ast = _nb(rate["assists"][None, :] * minutes * pace[:, None] ** p.beta_ast * makes * np.exp(p.s_ast * u - 0.5 * p.s_ast ** 2),
              p.r_ast, rng)
    if p.cop is not None:
        # its own stream (seeded by the draws themselves): the shared ``rng`` is not advanced, so every other draw is identical to the base layer's
        reb, ast = _cross_stat_copula(pts, reb, ast, p.cop, np.random.default_rng([int(T.sum()) & 0xFFFFFFFF, 161]))
    if solved and p.cop is None:
        # a different split of points consumes the stream differently: take rebounds and assists, and leave ``rng``, as with the switch off
        off = simulate_team(team_pts, margin_abs, roster, twin, replace(p, solve_points=False), opp_pts, opp_mean_pts)
        reb, ast = off.stat["rebounds"], off.stat["assists"]
        rng.bit_generator.state = twin.bit_generator.state
    return JointDraws(roster.players, {"points": pts, "rebounds": reb, "assists": ast, "threes": threes}, rest, minutes, pace, solved)


def _cross_stat_copula(pts: np.ndarray, reb: np.ndarray, ast: np.ndarray, cop: tuple, rng: np.random.Generator):
    """Reorder each player's rebound and assist draws so that (points, rebounds, assists) follow a Gaussian copula with correlations ``cop`` = (r_pr, r_pa, r_ra), points
    kept as drawn. Marginals are exactly preserved (a permutation of the same values per player). The (rebounds, assists) latent is drawn conditionally on points' own
    normal scores, so the points' link to the team's total and margin is untouched."""
    from scipy.special import ndtri
    a, b, c = cop
    cov = np.array([[1 - a * a, c - a * b], [c - a * b, 1 - b * b]])
    if np.linalg.eigvalsh(cov)[0] < -1e-12:
        raise ValueError(f"copula correlations {cop} are not a valid correlation matrix")
    L = np.linalg.cholesky(cov + 1e-12 * np.eye(2))
    n, k = pts.shape
    out_r, out_a = np.empty_like(reb), np.empty_like(ast)
    for j in range(k):
        order = np.lexsort((rng.random(n), pts[:, j]))                 # ranks of points, ties broken at random
        zp = np.empty(n)
        zp[order] = ndtri((np.arange(n) + 0.5) / n)
        e = rng.standard_normal((n, 2))
        zr = a * zp + L[0, 0] * e[:, 0]
        za = b * zp + L[1, 0] * e[:, 0] + L[1, 1] * e[:, 1]
        for src, z, dst in ((reb[:, j], zr, out_r), (ast[:, j], za, out_a)):
            rk = np.empty(n, dtype=np.int64)
            rk[np.argsort(z, kind="stable")] = np.arange(n)
            dst[:, j] = np.sort(src)[rk]
    return out_r, out_a


def price_game(home_pts: np.ndarray, away_pts: np.ndarray, home: JointRoster, away: JointRoster,
               strikes: Mapping[str, Sequence[int]], seed: int = 0, p: JointParams = JointParams()):
    """{stat: {player: {strike: P(stat >= strike)}}} for both rosters, drawn jointly with the engine's team scores."""
    rng = np.random.default_rng(seed)
    margin_abs = np.abs(np.asarray(home_pts, float) - np.asarray(away_pts, float))
    out: dict = {s: {} for s in STATS}
    for roster, pts in ((home, home_pts), (away, away_pts)):
        opp, opp_roster = (away_pts, away) if roster is home else (home_pts, home)
        d = simulate_team(pts, margin_abs, roster, rng, p, opp_pts=opp, opp_mean_pts=opp_roster.team_mean_pts)
        for stat in STATS:
            for i, name in enumerate(roster.players):
                out[stat][name] = {int(kk): float((np.sum(d.stat[stat][:, i] >= kk) + 0.5) / (len(pts) + 1.0))
                                   for kk in strikes[stat]}
    return out


def with_params(**kw) -> JointParams:
    return replace(JointParams(), **kw)


# ---------------------------------------------------------------- versioned dependence corrections (W161.4)
# "base" is the W113.3 fit and stays the default everywhere. A correction is a COMPLETE parameter set selectable by id; team scores, means and every game-line /
# team-total price are untouched by construction (only this player layer reads the params).
# w161_4_nba_a: copula on each player's (points, rebounds, assists), ``cop`` targets calibrated on 2025-26 games that tipped before 2026-02-11 ET (130 sampled games,
# 1,500 draws; targets iterated until the draws' jittered normal-score correlations equal the realised ones), held out 2026-02-11 .. 2026-04-12. A first attempt that moved the
# latent scales (s_min, s_use, ...) closed the same gaps but WORSENED every stat's marginal Brier by +0.002..+0.006 (held out, intervals excluding 0): closed in the report,
# parked for R&D. The copula permutes values, so marginals are identical by construction. Report: 12_EXPLORATORY/joint_structure/RESULT_W161_4.md (fit_cop.py).
VERSIONS: dict = {
    "base": JointParams(),
    "w161_4_nba_a": JointParams(cop=(0.2728, 0.1653, 0.2066)),
    # W167.5: the three level corrections, selected on tips before 2026-04-02; needs JointRoster.p_play (12_EXPLORATORY/nba_props_shape/RESULT_W167_5.md)
    "w167_5_nba_a": JointParams(blow_center=True, avail=True, three_floor=True),
}
DEFAULT_VERSION = "base"


# W167.5: P(a rotation player plays | consecutive team games he has just missed: 0, 1, 2, 3 or more). Fitted on 2025-26 games before 2026-03-20
# (12_EXPLORATORY/nba_props_shape/w167_5.py fit). A box-score stand-in for an injury report: no point-in-time report is stored for 2025-26.
PLAY_RATE_BY_MISSED: tuple = (0.9165, 0.5323, 0.3367, 0.1494)


def play_probability(missed_streak: int) -> float:
    return PLAY_RATE_BY_MISSED[min(max(int(missed_streak), 0), len(PLAY_RATE_BY_MISSED) - 1)]


def params_for(version: str = DEFAULT_VERSION) -> JointParams:
    if version not in VERSIONS:
        raise KeyError(f"unknown joint_version {version!r}; known: {sorted(VERSIONS)}")
    return VERSIONS[version]
