"""NFL board v3 (W136.3, EXP-NFLD1-001): a play-by-play game simulation whose DRAWS are conditioned on forecast weather and matchup.

board_v2 is an empirical kernel plus a tilt: it has no plays, so weather and matchup could only enter the trees as categorical splits
(filters.py / nfl_splits.py). This module simulates each half drive by drive, play by play (down, distance, field position, clock, score):
  * pass / run choice is a fitted logit on game state AND on weather and the offence-vs-defence matchup crosses;
  * sack, interception, completion, fumble probabilities and the yardage banks move with the same inputs
    (wind and cold and precipitation exposure; the pass / rush / pressure crosses of MatchupBook, point in time);
  * the market's own spread and total are then the medians of the result (same tilt as v2), so the game's CENTRE stays the market's.
Two runs on common random numbers -- NEUTRAL (no weather, league-average matchup) and CONDITIONED -- share every uniform draw. The
anchor tilt (a, b) is solved on the neutral draws and applied, per draw, to the conditioned draws; so the weather / matchup SHIFT survives the
anchoring instead of being erased by it. Output is a board_v2.Board: every price method is the same.

As-of rules: weather must be a FORECAST (assert_priceable); realised weather trains the coefficients only (fit_params.py) and is scaled
by kappa (realised-on-forecast slope) before use. Matchup crosses are supplied by the caller from MatchupBook, which sees earlier games only.
Limitations (stated, not hidden): overtime is a coin plus a 3 or 7 (not played out), penalties are no-plays that move the ball only, no end-of-half timeout / two-minute logic, no 2-point attempts, no coach-specific fourth-down or late-game clock management, no
down-and-distance-specific yardage, kick returns folded into the start-of-drive bank. $0 data only; numpy only; chunked for memory.
W180.3 (12_EXPLORATORY/nfl_sim_180/RESULT_W180_3.md): the list above still describes the default simulation. A played-out ending
(class V4: late clock, fourth downs, two-point tries, overtime) is in this file for research and runs only when ``v4=`` is passed; it
missed its bar. What PM_NFL_SIM_V4 turns on is a fitted correction on the winning margin (correct_margins) plus the team catch volume.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import numpy as np

from prediction_market_bot.nfl_engine.board_v2 import Board, Library, _tilt, price_board
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext, assert_priceable, is_indoor

PARAMS_PATH = Path(__file__).with_name("v3_params.json")
HALF_S = 1800.0
STEPS = 130            # fixed plays per half: the same uniform stream feeds neutral and conditioned runs
CHUNK = 5000           # draws per chunk (peak memory)
LAMBDA_MAX = 0.6


V4_PATH = Path(__file__).with_name("v4_params.json")
V4_PARTS = ("clock", "fourth", "two", "ot")
# W180.3 state buckets, shared with the fit (12_EXPLORATORY/nfl_sim_180/fit_v4.py)
D_EDGES = np.array([-17, -12, -9, -8, -7, -4, -3, -1, 0, 2, 3, 6, 7, 8, 11, 16])    # offence lead -> 17 buckets
D4_EDGES = np.array([-9, -4, -1, 0, 3, 8])                                          # offence lead -> 7 groups
TB_EDGES = np.array([40, 120, 300])                                                 # 4th-quarter seconds left -> 4 buckets
YL_EDGES = np.array([5, 20, 30, 37, 45, 55])                                        # yards to goal -> 7 buckets
TOGO_EDGES = np.array([1, 2, 4, 7])                                                 # yards to go -> 5 buckets
EC_EDGES = np.array([8, 20, 40])                                                    # seconds left in a half: kick now
LATE_S = 600.0
OT_S, OT_PLAYOFF_S = 600.0, 900.0


def nfl_sim_v4_on() -> bool:
    """W180.3 switch, default OFF: the fitted winning-margin correction (correct_margins) and the team catch volume (v3_players.py).
    It does NOT turn on the played-out ending (class V4): those play rules missed the bar and run only when ``v4=`` is passed."""
    return os.environ.get("PM_NFL_SIM_V4", "off").strip().lower() in ("1", "true", "on", "yes")


class V4:
    """The fitted ending tables as arrays. ``parts`` switches causes on one at a time (the ablation)."""

    def __init__(self, T: dict, parts: tuple = V4_PARTS, playoff: bool = False):
        self.parts, self.playoff = frozenset(parts), playoff
        for k in ("kneel", "passp", "dtq", "act", "endfg", "two"):
            setattr(self, k, np.asarray(T[k], float))
        self.p_two, self.p_xp = float(T["p_two"]), float(T["p_xp"])


_V4: Optional[dict] = None


def sim_completions() -> Optional[list]:
    """[a, b, c]: completions a team gets in the simulated game = a + b x its spread + c x total (W180.3, fit_sim_volume.py)."""
    return (v4_tables().get("sim_completions") or {}).get("v3")


def margin_factor(m: np.ndarray, factors) -> np.ndarray:
    """The correction multiplier for each draw's final margin: ``factors[k]`` for |margin| k, the last entry for everything bigger."""
    f = np.asarray(factors, float)
    return f[np.minimum(np.abs(m), len(f) - 1).astype(int)]


def correct_margins(w: np.ndarray, m: np.ndarray, t: np.ndarray, line: float, total: float, factors) -> np.ndarray:
    """Weights with each winning margin re-weighted to how often it happens in life, then re-centred on (line, total)."""
    q = w * margin_factor(m, factors)
    return _tilt(q / q.sum(), m, t, line, total)[0]


def v4_tables() -> dict:
    global _V4
    if _V4 is None:
        _V4 = json.loads(V4_PATH.read_text())
    return _V4


def nfl_engine_v3_on() -> bool:
    """Default OFF. Shadow only: orders follow v1 / router v2 whatever this says."""
    return os.environ.get("PM_NFL_ENGINE_V3", "off").strip().lower() == "on"


_P: Optional[dict] = None


def params() -> dict:
    global _P
    if _P is None:
        _P = json.loads(PARAMS_PATH.read_text())
    return _P


@dataclass(frozen=True)
class SideCross:
    """Matchup crosses for ONE offence against the opposing defence (MatchupBook.cross, natural units per play)."""
    xp: float = 0.0     # pass EPA/play excess
    xr: float = 0.0     # rush success excess
    xk: float = 0.0     # pressure excess


@dataclass(frozen=True)
class GameConditions:
    weather: WeatherContext
    home: SideCross = SideCross()      # home offence vs away defence
    away: SideCross = SideCross()
    min_lead_h: float = 12.0


def exposures(ctx: WeatherContext, kappa: dict, min_lead_h: float = 12.0) -> tuple[float, float, float]:
    """Forecast -> (wind_ex, cold_ex, precip) scaled by kappa. Realised or too-late weather raises; 'none' and indoor give zeros."""
    if ctx.source == "none":
        return 0.0, 0.0, 0.0
    assert_priceable(ctx, min_lead_h)          # raises on realised weather and on a forecast issued too close to kickoff
    if is_indoor(ctx.roof):
        return 0.0, 0.0, 0.0
    w = max((ctx.wind_mph or 0.0) - 10.0, 0.0) / 10.0
    c = max(50.0 - (ctx.temp_f if ctx.temp_f is not None else 50.0), 0.0) / 10.0
    p = 1.0 if (ctx.precip_mm or 0.0) >= 0.3 else 0.0
    return w * kappa["wind"], c * kappa["cold"], p * kappa["precip"]


def _tilted_cdf(bank: np.ndarray, delta: float) -> np.ndarray:
    """CDF over equal-weight quantile points after an exponential tilt whose mean shift is ``delta`` (bisection on lambda)."""
    n = len(bank)
    if abs(delta) < 1e-9:
        return np.cumsum(np.full(n, 1.0 / n))
    y = bank - bank.mean()
    lo, hi = -LAMBDA_MAX, LAMBDA_MAX
    for _ in range(40):
        lam = 0.5 * (lo + hi)
        e = np.exp(np.clip(lam * y, -30, 30))
        mean = float((e * bank).sum() / e.sum()) - float(bank.mean())
        if mean < delta:
            lo = lam
        else:
            hi = lam
    e = np.exp(np.clip(0.5 * (lo + hi) * y, -30, 30))
    c = np.cumsum(e / e.sum())
    c[-1] = 1.0
    return c


class _Side:
    """Per-offence play probabilities and tilted banks for one condition set (neutral or conditioned)."""

    def __init__(self, P: dict, wex: tuple[float, float, float], cr: SideCross):
        w, c, p = wex
        self.w, self.c, self.p = w, c, p
        xp10, xr5, xr10, xk10 = cr.xp * 10, cr.xr * 5, cr.xr * 10, cr.xk * 10
        self.pass_ctx = np.array([w, c, p, xp10, xr5])
        base = np.array([1.0, w, c, p, xp10, xk10])
        self.p_sack = _sig(np.dot(P["b_sack"], base))
        self.p_int = _sig(np.dot(P["b_int"], base))
        self.p_cmp = _sig(np.dot(P["b_cmp"], base))
        self.p_fum = _sig(np.dot(P["b_fum"], [1.0, w, c, p]))
        sc, sr = P["shift_cmp"], P["shift_run"]
        self.cdf_cmp = _tilted_cdf(np.asarray(P["bank_cmp"], float), sc[0] * w + sc[1] * c + sc[2] * p + sc[3] * xp10)
        self.cdf_run = _tilted_cdf(np.asarray(P["bank_run"], float), sr[0] * w + sr[1] * c + sr[2] * p + sr[3] * xr10)


def _sig(z: float) -> float:
    return float(1.0 / (1.0 + np.exp(-np.clip(z, -30, 30))))


def _pick(cdf: np.ndarray, bank: np.ndarray, u: np.ndarray) -> np.ndarray:
    return bank[np.minimum(np.searchsorted(cdf, u), len(bank) - 1)]


def _pick_q(bank: np.ndarray, u: np.ndarray) -> np.ndarray:
    return bank[np.minimum((u * len(bank)).astype(int), len(bank) - 1)]


def _simulate_chunk(P: dict, sides: tuple[_Side, _Side], n: int, rng: np.random.Generator, tap=None, probe=None, v4: Optional[V4] = None,
                    rng4: Optional[np.random.Generator] = None) -> np.ndarray:
    """Both halves for ``n`` draws; returns int array (2, n) of (home, away) points. Consumes a fixed number of uniforms.
    ``tap`` (W160.5, default None): a read-only observer called once per step with the play outcome arrays; it draws from its OWN rng,
    so scores are identical with and without it (nfl_engine/v3_players.PlayerTap)."""
    bank_cmp, bank_run = np.asarray(P["bank_cmp"], float), np.asarray(P["bank_run"], float)
    bank_sack, bank_punt, bank_start, bank_pen = (np.asarray(P[k], float) for k in ("bank_sack", "bank_punt", "bank_start", "bank_pen"))
    clk = {k: np.asarray(v, float) for k, v in P["clock"].items()}
    bp = np.asarray(P["beta_pass"], float)
    fgb = np.asarray(P["fg_beta"], float)
    p_xp = P["p_xp"]
    idx = np.arange(n)
    score = np.zeros((2, n), dtype=np.int16)
    # per-side scalar tables indexed by possession
    pass_ctx = np.stack([s.pass_ctx for s in sides])           # (2, 5)
    p_sack = np.array([s.p_sack for s in sides]); p_int = np.array([s.p_int for s in sides])
    p_cmp = np.array([s.p_cmp for s in sides]); p_fum = np.array([s.p_fum for s in sides])
    use = v4.parts if v4 is not None else frozenset()
    periods = [0, 1]
    if "ot" in use:
        periods += [2, 3, 4, 5] if v4.playoff else [2]
    first_ot = None
    for period in periods:
        half = min(period, 1)
        ot = period >= 2
        if ot and not (score[0] == score[1]).any():
            break
        u0 = rng.random(n) if not ot else rng4.random(n)
        poss = ((u0 < 0.5) ^ (half == 1)).astype(np.int8)     # coin toss, then the other team receives the second half
        if ot:
            clock = np.where(score[0] == score[1], OT_PLAYOFF_S if v4.playoff else OT_S, 0.0)
            yl = _pick_q(bank_start, rng4.random(n))
            if period == 2:
                had = np.zeros((2, n), dtype=bool)              # has each side had its possession
                first_ot = score[0] == score[1]
        else:
            clock = np.full(n, HALF_S)
            yl = _pick_q(bank_start, rng.random(n))
        down = np.ones(n, dtype=np.int8)
        togo = np.full(n, 10.0)
        for _ in range(STEPS):
            U = (rng4 if ot else rng).random((n, 10))
            V = rng4.random((n, 4)) if use else None
            alive = clock > 0
            if not alive.any():
                continue
            if probe is not None:                        # W180.3: a read-only look at the state before the play
                probe(half=half, clock=clock, score=score, poss=poss)
            diff = np.where(poss == 0, score[0] - score[1], score[1] - score[0]).astype(float)
            fourth = down == 4
            go = fourth & (togo <= 2.0) & (yl <= 55.0)
            fgm = fourth & ~go & (yl <= 37.0)
            punt = fourth & ~go & ~fgm
            late4 = ((period == 1) & (clock <= LATE_S)) | (ot & (diff < 0))    # a late state: the clock, or a chasing OT side
            if "fourth" in use:
                dg = np.searchsorted(D4_EDGES, diff)
                tb = np.searchsorted(TB_EDGES, np.minimum(clock, LATE_S))
                sit = np.where(late4, 1 + tb * 7 + dg, 0)
                pa = v4.act[sit, np.searchsorted(YL_EDGES, yl), np.searchsorted(TOGO_EDGES, togo)]   # (n, 2): go, field goal
                go = fourth & (V[:, 0] < pa[:, 0])
                fgm = fourth & ~go & (V[:, 0] < pa[:, 0] + pa[:, 1])
                punt = fourth & ~go & ~fgm
                ec = (clock <= EC_EDGES[-1]) & ~fourth & (yl <= 45.0)   # the clock is running out: kick on any down
                now = ec & (V[:, 1] < v4.endfg[half, np.minimum(np.searchsorted(EC_EDGES, clock), 2), dg])
                fgm = fgm | now
                fourth_or_kick = fourth | now
            else:
                fourth_or_kick = fourth
            snap = alive & (~fourth_or_kick | go)
            pen = snap & (U[:, 9] < P["p_pen"])           # a penalty no-play: ball moves, the down repeats, nothing else happens
            scr = snap & ~pen
            # ---- pass probability
            late = ((half == 1) & (clock <= 900.0)).astype(float)
            dc = np.clip(diff, -21, 21) / 10.0
            lty = np.log(np.maximum(togo, 1.0))
            pc = pass_ctx[poss]
            z = (bp[0] + bp[1] * (down == 2) + bp[2] * (down == 3) + bp[3] * (down == 4) + bp[4] * lty + bp[5] * (down == 3) * lty
                 + bp[6] * yl / 100.0 + bp[7] * dc + bp[8] * late + bp[9] * late * dc
                 + bp[10] * pc[:, 0] + bp[11] * pc[:, 1] + bp[12] * pc[:, 2] + bp[13] * pc[:, 3] + bp[14] * pc[:, 4])
            kneel = np.zeros(n, dtype=bool)
            if "clock" in use:
                db = np.searchsorted(D_EDGES, diff)
                tbc = np.searchsorted(TB_EDGES, np.minimum(clock, LATE_S))
                lw = period >= 1                                # the fourth quarter, and overtime (same clock pressure)
                inwin = (clock <= LATE_S) if lw else np.zeros(n, dtype=bool)
                q = np.clip(v4.passp[tbc, db], 0.005, 0.995)
                wx = bp[10] * pc[:, 0] + bp[11] * pc[:, 1] + bp[12] * pc[:, 2] + bp[13] * pc[:, 3] + bp[14] * pc[:, 4]
                z = np.where(inwin, np.log(q / (1.0 - q)) + wx, z)
                kneel = inwin & scr & (V[:, 2] < v4.kneel[tbc, db])
            is_pass = (U[:, 0] < 1.0 / (1.0 + np.exp(-np.clip(z, -30, 30)))) & ~kneel
            sack = is_pass & (U[:, 1] < p_sack[poss])
            intc = is_pass & ~sack & (U[:, 2] < p_int[poss])
            cmp_ = is_pass & ~sack & ~intc & (U[:, 3] < p_cmp[poss])
            fum = ~is_pass & ~kneel & (U[:, 2] < p_fum[poss])
            yds = np.zeros(n)
            for s in (0, 1):
                m = poss == s
                ym = _pick(sides[s].cdf_cmp, bank_cmp, U[:, 4])
                yr = _pick(sides[s].cdf_run, bank_run, U[:, 4])
                yds = np.where(m & cmp_, ym, yds)
                yds = np.where(m & ~is_pass, yr, yds)
            yds = np.where(sack, _pick_q(bank_sack, U[:, 4]), yds)
            yds = np.where(kneel, -1.0, yds)
            dt = np.where(sack, _pick_q(clk["sack"], U[:, 5]), np.where(cmp_, _pick_q(clk["pass_cmp"], U[:, 5]),
                          np.where(is_pass, _pick_q(clk["pass_inc"], U[:, 5]), _pick_q(clk["run"], U[:, 5]))))
            if "clock" in use:
                kind = np.where(kneel, 4, np.where(sack, 3, np.where(cmp_, 0, np.where(is_pass, 1, 2))))
                nq = v4.dtq.shape[-1]
                dt = np.where(inwin, v4.dtq[tbc, db, kind, np.minimum((U[:, 5] * nq).astype(int), nq - 1)], dt)
            dt = np.where(scr, dt, np.where(pen, _pick_q(clk["pen"], U[:, 5]), 12.0))
            ypen = _pick_q(bank_pen, U[:, 4])
            # ---- scrimmage result
            ynew = yl - yds
            td = scr & ~intc & ~fum & (ynew <= 0)
            first = scr & ~intc & ~fum & ~td & (yds >= togo)
            turnover = scr & (intc | fum)
            fail4 = scr & fourth & ~td & ~first & ~turnover
            pen_first = pen & (ypen >= togo)
            pen_yl = np.clip(yl - ypen, 1.0, 99.0)
            # ---- kicks
            dist = yl + 17.0
            pfg = 1.0 / (1.0 + np.exp(-np.clip(fgb[0] + fgb[1] * dist / 10 + fgb[2] * (dist / 10) ** 2, -30, 30)))
            fg_made = alive & fgm & (U[:, 6] < pfg)
            fg_miss = alive & fgm & ~fg_made
            net = _pick_q(bank_punt, U[:, 6])
            punted = alive & punt
            pts = np.where(td, 6 + (U[:, 7] < p_xp), 0) + np.where(fg_made, 3, 0)
            if "two" in use:
                after = np.clip(diff + 6, -17, 17).astype(int) + 17
                two = td & (V[:, 3] < v4.two[((period == 1) & (clock <= 900.0) | ot).astype(int), after])
                pts = np.where(two, 6 + 2 * (U[:, 7] < v4.p_two), np.where(td, 6 + (U[:, 7] < v4.p_xp), pts))
            if ot:                                             # a touchdown that wins it ends the game: no try
                pts = np.where(td & had[1 - poss, idx] & (diff + 6 > 0), 6, pts)
            ai = alive
            score[poss[ai], idx[ai]] += pts[ai].astype(np.int16)
            if tap is not None:
                tap(poss=poss, scr=scr & ~kneel, is_pass=is_pass, sack=sack, cmp_=cmp_, intc=intc, td=td, yds=yds, yl=yl)
            # ---- next state
            flip = turnover | fail4 | fg_miss | punted
            kick = td | fg_made
            opp_turn = np.clip(100.0 - np.maximum(ynew, 1.0), 1.0, 99.0)          # turnover / downs: ball at the spot
            opp_punt = np.where(yl - net <= 0, 80.0, np.clip(100.0 - (yl - net), 1.0, 99.0))   # touchback at the 20
            opp_fg = np.clip(100.0 - (yl + 7.0), 1.0, 99.0)                         # missed kick: spot of the kick
            opp_yl = np.where(punted, opp_punt, np.where(fg_miss, opp_fg, opp_turn))
            start = _pick_q(bank_start, U[:, 8])
            new_poss = np.where(flip | kick, 1 - poss, poss).astype(np.int8)
            new_yl = np.where(kick, start, np.where(flip, opp_yl, ynew))
            cont = alive & ~flip & ~kick
            ndown = np.where(pen, np.where(pen_first, 1, down), np.where(first, 1, down + 1))
            ntogo = np.where(pen, np.where(pen_first, np.minimum(10.0, pen_yl), togo - ypen),
                             np.where(first, np.minimum(10.0, np.maximum(ynew, 1.0)), togo - yds))
            ynew = np.where(pen, pen_yl, ynew)
            down = np.where(alive & (flip | kick), 1, np.where(cont, ndown, down)).astype(np.int8)
            togo = np.where(alive & (flip | kick), 10.0, np.where(cont, ntogo, togo))
            yl = np.where(alive, new_yl, yl)
            poss = np.where(alive, new_poss, poss).astype(np.int8)
            clock = np.where(alive, clock - dt, clock)
            if ot:
                ended = alive & (flip | kick)
                had[(1 - new_poss)[ended], idx[ended]] = True      # new_poss is the other side after a change
                clock = np.where(had[0] & had[1] & (score[0] != score[1]), 0.0, clock)
    return score


def simulate(cond: GameConditions, n: int = 20000, seed: int = 20261201, neutral: bool = False, P: Optional[dict] = None,
             tap_factory=None, taps: Optional[list] = None, v4: Optional[V4] = None) -> tuple[np.ndarray, np.ndarray]:
    """(home points, away points) per draw. ``neutral`` zeroes weather and matchup; the same seed gives the same uniforms either way."""
    P = P or params()
    if neutral:
        sides = (_Side(P, (0.0, 0.0, 0.0), SideCross()), _Side(P, (0.0, 0.0, 0.0), SideCross()))
    else:
        wex = exposures(cond.weather, P["kappa"], cond.min_lead_h)
        sides = (_Side(P, wex, cond.home), _Side(P, wex, cond.away))
    rng = np.random.default_rng(seed)
    rng4 = np.random.default_rng([seed, 1803]) if v4 is not None else None     # its own stream: v3's is untouched
    hs, as_ = [], []
    done = 0
    while done < n:
        k = min(CHUNK, n - done)
        tap = tap_factory(k, done) if tap_factory is not None else None
        sc = _simulate_chunk(P, sides, k, rng, tap, v4=v4, rng4=rng4)
        if tap is not None and taps is not None:
            taps.append(tap)
        hs.append(sc[0].astype(np.int16)); as_.append(sc[1].astype(np.int16))
        done += k
    h, a = np.concatenate(hs), np.concatenate(as_)
    return (h, a) if v4 is not None and "ot" in v4.parts else _overtime(h, a, seed)


OT_TIE = 0.07           # share of overtime games that stay tied (nflverse 2011-2025 regular season, about 7%)
OT_FG = 0.55            # share of decided overtimes won by a field goal (3); the rest by a touchdown (7)


def _overtime(h: np.ndarray, a: np.ndarray, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """A tied regulation draw is an overtime: a coin picks the winner and the winning margin (3 or 7); 7% stay tied.
    The coin stream depends on (seed, n) only, so neutral and conditioned runs share it (common random numbers)."""
    r = np.random.default_rng(seed + 1)
    u_tie, u_side, u_pts = r.random(len(h)), r.random(len(h)), r.random(len(h))
    ot = (h == a) & (u_tie >= OT_TIE)
    pts = np.where(u_pts < OT_FG, 3, 7).astype(h.dtype)
    return np.where(ot & (u_side < 0.5), h + pts, h), np.where(ot & (u_side >= 0.5), a + pts, a)


@dataclass
class V3Result:
    board: Board                 # conditioned, anchored to the market's own spread / total
    neutral_board: Board         # neutral draws, same anchor (the matched control)
    a: float
    b: float
    d_total: float               # mean total, conditioned minus neutral, on the anchored weights
    d_margin: float
    n: int


def _collapse(m: np.ndarray, t: np.ndarray, w: np.ndarray) -> Board:
    pairs = np.stack([m, t], axis=1)
    uniq, inv = np.unique(pairs, axis=0, return_inverse=True)
    wu = np.bincount(inv.ravel(), weights=w, minlength=len(uniq))
    keep = wu > 1e-15
    p = wu[keep] / wu[keep].sum()
    ess = float(w.sum() ** 2 / (w ** 2).sum())
    return Board(uniq[keep, 0], uniq[keep, 1].astype(int), p, ess)


def price_board_v3(cond: GameConditions, line: float, total: float, n: int = 20000, seed: int = 20261201) -> V3Result:
    """Joint distribution for a game with market main spread ``line`` (home-favoured positive) and total ``total``."""
    hn, an = simulate(cond, n, seed, neutral=True)
    hc, ac = simulate(cond, n, seed, neutral=False)
    mn, tn = (hn - an).astype(int), (hn + an).astype(int)
    mc, tc = (hc - ac).astype(int), (hc + ac).astype(int)
    pairs = np.stack([mn, tn], axis=1)
    uniq, cnt = np.unique(pairs, axis=0, return_counts=True)
    _, a, b = _tilt(cnt / cnt.sum(), uniq[:, 0].astype(float), uniq[:, 1].astype(float), line, total)
    x = a * mn + b * tn
    w = np.exp(x - x.max())
    w /= w.sum()
    board_c, board_n = _collapse(mc, tc, w), _collapse(mn, tn, w)
    return V3Result(board_c, board_n, float(a), float(b), board_c.mean_total() - board_n.mean_total(),
                    board_c.mean_margin() - board_n.mean_margin(), n)


def price_game(lib: Library, line: float, total: float, cond: Optional[GameConditions] = None) -> Board:
    """The one entry point a consumer calls. Flag OFF (default), or no conditions given: board_v2's own price_board, untouched
    (byte-identical output). Flag ON with conditions: the v3 conditioned board. v3 is an INPUT to the trees; orders follow v1."""
    if cond is None or not nfl_engine_v3_on():
        return price_board(lib, line, total)
    return price_board_v3(cond, line, total).board
