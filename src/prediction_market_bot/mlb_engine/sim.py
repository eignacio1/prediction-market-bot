"""W126.3 Part B stage 4: one MLB game simulation whose draws price the whole board (ADR-0073).

Applies: plate-appearance by plate-appearance play of a game for N draws at once. Each draw cycles the nine-man lineups,
samples every PA from the `pa_model` probabilities (opposing starter until his sampled batters-faced limit, then the
relief corps), moves runners with the fixed transition table below, ends a half-inning at three outs, skips the bottom of
the 9th when the home side leads, stops a bottom-9th-or-later half-inning on a walk-off, starts extra innings with the
automatic runner on second, and breaks a tie after 15 innings with a coin flip worth one run. Team runs and every batter's
hits come from the SAME draw index, so moneyline, run line, total, team totals and batter props share one dependence
structure that is an output, never an input (`quant/sgp.py`).
W160.3 adds, on the SAME draw index and with NO new random draw (every earlier output is bit-identical): per-batter strikeouts
`ks`, total bases `tb` (1B 1, 2B 2, 3B 3, HR 4), home runs `hrs`, RBI `rbi` (every run the model scores is driven in by the
batter at the plate; the automatic runner on second in extras counts, the 15-inning coin-flip run does not), plate appearances
`pa_slot`, the opposing starter's strikeouts / batters faced `starter_ks` / `starter_bf`, and the score after five innings
`runs_f5`. Bullpen fatigue (`pen_u`, `P_tired`, see `bullpen.py`) swaps a relief PA to the tired-arm rates with probability
`pen_u[bat_side]`; with `pen_u=None` no extra draw is made. Park enters through the PA probabilities (`pa_model.apply_park`), not here.
Does not apply: pinch hitters / defensive changes, steals, wild pitches, errors beyond a plain out, batter fatigue. Park is a
multiplier on the PA classes handed in. RBI is credited on every scoring play (the model has no error or double-play run), so a
real-scorer RBI count on a double-play run would differ.
Runner advancement constants are fixed priors from the usual league rates, set before the held-out look.
"""
from __future__ import annotations

from typing import Dict

import numpy as np

K_, BB_, S_, D_, T_, HR_, OUT_ = range(7)
P_SECOND_SCORES_ON_SINGLE = 0.60
P_FIRST_SCORES_ON_DOUBLE = 0.40
P_THIRD_SCORES_ON_OUT = 0.30     # sac fly / ground-out RBI with fewer than two outs
P_DOUBLE_PLAY = 0.12             # in-play out with a runner on first and fewer than two outs
BF_SD = 4.5
BF_MIN, BF_MAX = 9, 32
MAX_INNINGS = 15
_TB = np.array([0, 0, 1, 2, 3, 4, 0], np.int64)   # total bases by PA class (K, BB, 1B, 2B, 3B, HR, OUT)


def simulate(P: np.ndarray, bf_mean: np.ndarray, n: int, seed: int = 0, pen_u=None, P_tired=None) -> Dict[str, np.ndarray]:
    """P[bat_side, ptype, slot, class] (bat_side 0 = away bats, ptype 0 = starter / 1 = relief); bf_mean[bat_side] is the
    opposing starter's expected batters faced. Returns arrays over n draws: home_runs, away_runs, hits (n, 2, 9), innings."""
    rng = np.random.default_rng(seed)
    cum = np.cumsum(P, axis=-1)
    cum[..., -1] = 1.0
    if pen_u is not None:                      # W160.3-A bullpen fatigue: pen_u[bat_side] = P(a relief PA is handled by a tired arm)
        cum_t = np.cumsum(np.asarray(P_tired, float), axis=-1)
        cum_t[..., -1] = 1.0
        pen_u = np.asarray(pen_u, float)
    bf_lim = np.clip(np.rint(rng.normal(bf_mean[None, :], BF_SD, size=(n, 2))), BF_MIN, BF_MAX).astype(np.int64)
    ptr = np.zeros((n, 2), np.int64)         # next batter slot, per batting side
    pas = np.zeros((n, 2), np.int64)         # PA so far, per batting side (limits the opposing starter)
    runs = np.zeros((n, 2), np.int64)
    hits = np.zeros((n, 2, 9), np.int64)
    done = np.zeros(n, bool)
    inn_played = np.zeros(n, np.int64)
    away_runs_9 = np.zeros(n, np.int64)
    ks = np.zeros((n, 2, 9), np.int64)
    tb = np.zeros((n, 2, 9), np.int64)
    hrs = np.zeros((n, 2, 9), np.int64)
    rbi = np.zeros((n, 2, 9), np.int64)
    pa_slot = np.zeros((n, 2, 9), np.int64)
    starter_ks = np.zeros((n, 2), np.int64)      # [:, s] = strikeouts by batting side s against the opposing starter
    starter_bf = np.zeros((n, 2), np.int64)
    runs_f5 = np.zeros((n, 2), np.int64)
    ar = np.arange(n)
    for inn in range(1, MAX_INNINGS + 1):
        for s in (0, 1):                               # 0 = away bats (top), 1 = home bats (bottom)
            live = ~done
            if s == 1 and inn >= 9:                    # bottom of 9th+: home already ahead -> game over after the top
                end = live & (runs[:, 1] > runs[:, 0])
                done |= end
                live = ~done
            if not live.any():
                continue
            inn_played[live] = inn
            outs = np.zeros(n, np.int64)
            outs[~live] = 3
            b1 = np.zeros(n, bool)
            b2 = np.full(n, inn >= 10) & live          # automatic runner on second in extras
            b3 = np.zeros(n, bool)
            while True:
                act = outs < 3
                if not act.any():
                    break
                slot = ptr[:, s]
                ptype = (pas[:, s] >= bf_lim[:, s]).astype(np.int64)
                u = rng.random(n)
                cu = cum[s][ptype, slot]
                if pen_u is not None:
                    tired = (ptype == 1) & (rng.random(n) < pen_u[s])
                    cu = np.where(tired[:, None], cum_t[s][ptype, slot], cu)
                cls = (u[:, None] > cu).sum(1)
                cls = np.minimum(cls, OUT_)
                m = act
                add = np.zeros(n, np.int64)
                n1, n2, n3 = b1.copy(), b2.copy(), b3.copy()
                dp_u, adv_u, adv2_u = rng.random(n), rng.random(n), rng.random(n)
                # strikeout
                k = m & (cls == K_)
                outs[k] += 1
                # in-play out
                o = m & (cls == OUT_)
                dp = o & b1 & (outs < 2) & (dp_u < P_DOUBLE_PLAY)
                sac = o & ~dp & b3 & (outs < 2) & (adv_u < P_THIRD_SCORES_ON_OUT)
                outs[o] += 1
                outs[dp] += 1
                add[sac] += 1
                n3[sac] = False
                n1[dp] = False
                # walk
                w = m & (cls == BB_)
                add[w & b1 & b2 & b3] += 1
                n3[w] = (b3 | (b1 & b2))[w]
                n2[w] = (b2 | b1)[w]
                n1[w] = True
                # single
                s1 = m & (cls == S_)
                sc2 = s1 & b2 & (adv2_u < P_SECOND_SCORES_ON_SINGLE)
                add[s1 & b3] += 1
                add[sc2] += 1
                n3[s1] = (b2 & ~sc2)[s1]
                n2[s1] = b1[s1]
                n1[s1] = True
                # double
                d2 = m & (cls == D_)
                sc1 = d2 & b1 & (adv2_u < P_FIRST_SCORES_ON_DOUBLE)
                add[d2] += (b3.astype(np.int64) + b2.astype(np.int64))[d2]
                add[sc1] += 1
                n3[d2] = (b1 & ~sc1)[d2]
                n2[d2] = True
                n1[d2] = False
                # triple
                t3 = m & (cls == T_)
                add[t3] += (b1.astype(np.int64) + b2.astype(np.int64) + b3.astype(np.int64))[t3]
                n3[t3], n2[t3], n1[t3] = True, False, False
                # home run
                h = m & (cls == HR_)
                add[h] += (b1.astype(np.int64) + b2.astype(np.int64) + b3.astype(np.int64))[h] + 1
                n1[h] = n2[h] = n3[h] = False
                hit = m & (cls >= S_) & (cls <= HR_)
                hits[ar[hit], s, slot[hit]] += 1
                pa_slot[ar[m], s, slot[m]] += 1
                ks[ar[k], s, slot[k]] += 1
                tb[ar[hit], s, slot[hit]] += _TB[cls[hit]]
                hrs[ar[h], s, slot[h]] += 1
                rbi[ar[m], s, slot[m]] += add[m]
                st = m & (ptype == 0)
                starter_bf[:, s] += st
                starter_ks[:, s] += st & k
                runs[:, s] += add
                b1, b2, b3 = np.where(m, n1, b1), np.where(m, n2, b2), np.where(m, n3, b3)
                ptr[m, s] = (slot[m] + 1) % 9
                pas[m, s] += 1
                if s == 1 and inn >= 9:                # walk-off: the half-inning ends the moment the home side leads
                    outs[m & (runs[:, 1] > runs[:, 0])] = 3
        if inn == 5:
            runs_f5 = runs.copy()                # both halves of the 5th are over (no game ends before the 9th)
        if inn == 9:
            away_runs_9 = runs[:, 0].copy()      # the away side always bats a full 9th: exact regulation runs
        if inn >= 9:
            tied = (~done) & (runs[:, 0] == runs[:, 1])
            done |= (~done) & ~tied
    tie = runs[:, 0] == runs[:, 1]                     # still level after 15 innings: coin flip worth one run
    flip = rng.random(n) < 0.5
    runs[tie & flip, 1] += 1
    runs[tie & ~flip, 0] += 1
    return {"away_runs": runs[:, 0], "home_runs": runs[:, 1], "hits": hits, "innings": inn_played, "tie_break": tie, "away_runs_9": away_runs_9,
            "ks": ks, "tb": tb, "hrs": hrs, "rbi": rbi, "pa_slot": pa_slot, "starter_ks": starter_ks, "starter_bf": starter_bf,
            "runs_f5": runs_f5}
