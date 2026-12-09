#!/usr/bin/env python3
"""W154.4: the power table for the first pooled forward test (H-POOLED-1, draft). Local analysis, NOT a box job, no ledger read.

Inputs are committed files only: the v1 map's held-out family tables (12_EXPLORATORY/retro_route/results.json, W110.5: pre-freeze, never a
forward row), games per week from STEPBACK_W150_1.md's box read of 2026-12-05 (NFL 14.5, NBA 45.5, NHL 51.5), the per-game sd of a leaf
(median 0.298 over the 83 recorded looks, STEPBACK_W150_1), the season ends in leaf-map / earned_leaf (NFL 2027-01-10) and STEPBACK (NBA 04-12, NHL 04-17).
No forward row of any test in COMMON_RULES_W154 rule 3 is read or computed here.

Design: one-sided alpha 0.05, 80% power, K=5 looks at equal game-count steps, Lan-DeMets O'Brien-Fleming-type spending a(t) = 2(1 - Phi(z_.025/sqrt t)).
Boundaries by Monte Carlo (1,000,000 paths, seed 20261209); expect +-0.01 on a boundary. n_max is the n at which a true effect of DELTA_DESIGN is
crossed by the last look with probability 0.80. The detectable net at look k is the smallest true net per contract crossed by look k with probability 0.80.
STEPBACK_W150_1's convention (about 2.5 x sd / sqrt(n)) is printed beside it as the fixed-sample number.
"""
import json
import math
import os
from datetime import date, timedelta
from statistics import NormalDist

import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ND = NormalDist()
SEED = 20261209
N_PATHS = 1_000_000
K = 5
ALPHA = 0.05
POWER = 0.80
DELTA_DESIGN = 0.03            # net per contract after costs the test is powered for (stated, router v2's stated effects are +0.02 / +0.05)
F_ASSUMED = date(2026, 12, 14) # the first Monday after a 12-09 draft could be approved; the real F is the approval date, rounded up to a Monday
GAMES_PER_WEEK = {"NFL": 14.5, "NBA": 45.5, "NHL": 51.5}               # STEPBACK_W150_1 s.2 (box read 2026-12-05)
SEASON_END = {"NFL": date(2027, 1, 10), "NBA": date(2027, 4, 12), "NHL": date(2027, 4, 17)}
LEAF_SD_MEDIAN, LEAF_SD_Q1, LEAF_SD_Q3 = 0.298, 0.22, 0.37             # STEPBACK_W150_1 s.1 (83 recorded looks)
Z90 = 1.6449


def games_by(d, sports):
    """Expected pooled games started from F_ASSUMED through date d (a constant weekly rate per sport until its season end)."""
    tot = 0.0
    for s in sports:
        days = max(0, (min(d, SEASON_END[s]) - F_ASSUMED).days)
        tot += GAMES_PER_WEEK[s] / 7.0 * days
    return tot


def date_of(n, sports):
    """First date on which expected pooled games reach n, or None if the sports' seasons end first."""
    last = max(SEASON_END[s] for s in sports)
    if games_by(last, sports) < n:
        return None
    lo, hi = F_ASSUMED, last
    while (hi - lo).days > 0:
        mid = lo + timedelta(days=(hi - lo).days // 2)
        if games_by(mid, sports) >= n:
            hi = mid
        else:
            lo = mid + timedelta(days=1)
    return hi


def look_tuesday(d):
    """PREREG rule (W155.3): a look is read on the first Tuesday on or after the day n is reached (10:00 UTC)."""
    return None if d is None else d + timedelta(days=(1 - d.weekday()) % 7)


def spend(t):
    return min(ALPHA, 2.0 * (1.0 - ND.cdf(ND.inv_cdf(1 - ALPHA / 2) / math.sqrt(t))))


def boundaries(rng):
    """Standardised OBF-type upper boundaries c_1..c_K at information fractions t_k = k/K, by Monte Carlo under H0."""
    t = [(k + 1) / K for k in range(K)]
    inc = rng.standard_normal((N_PATHS, K)).astype(np.float32)
    S = np.cumsum(inc, axis=1)                                          # unit-variance steps: S_k ~ N(0, k)
    Z = S / np.sqrt(np.arange(1, K + 1, dtype=np.float32))
    alive = np.ones(N_PATHS, dtype=bool)
    cs, prev = [], 0.0
    for k in range(K):
        a_k = spend(t[k]) - prev
        prev = spend(t[k])
        zk = Z[alive, k]
        c = float(np.quantile(zk, 1.0 - a_k * N_PATHS / alive.sum())) if a_k > 0 else 9.0
        cs.append(c)
        alive &= ~(Z[:, k] >= c)
    return t, cs, Z


def cum_cross(Z, cs, psi, upto):
    """P(cross by look `upto`) when the standardised drift is psi*sqrt(t_k) (psi = theta*sqrt(n_max))."""
    t = np.array([(k + 1) / K for k in range(K)], dtype=np.float32)
    hit = np.zeros(Z.shape[0], dtype=bool)
    for k in range(upto + 1):
        hit |= (Z[:, k] + np.float32(psi) * np.sqrt(t[k])) >= cs[k]
    return float(hit.mean())


def solve(fn, lo=0.0, hi=12.0, target=POWER):
    for _ in range(45):
        mid = (lo + hi) / 2
        if fn(mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def family_sd(results):
    """Per-game sd of a family x arm held-out mean from its 90% bootstrap interval: se = (hi - lo) / (2 x 1.6449), sd = se x sqrt(games)."""
    out = {}
    for fam, arms in results["reference_heldout_all_rows"].items():
        for arm, s in arms.items():
            out[(fam, arm)] = {"mean": s["mean"], "games": s["games"], "sd": ((s["hi"] - s["lo"]) / (2 * Z90)) * math.sqrt(s["games"])}
    return out


def main():
    results = json.load(open(os.path.join(ROOT, "12_EXPLORATORY", "retro_route", "results.json")))
    fs = family_sd(results)
    rng = np.random.default_rng(SEED)
    t, cs, Z = boundaries(rng)
    psi_design = solve(lambda p: cum_cross(Z, cs, p, K - 1))                  # standardised drift at the last look for 80% power
    obf_factor = (psi_design / (ND.inv_cdf(1 - ALPHA) + ND.inv_cdf(POWER))) ** 2
    # per look: the standardised drift (at that look) for 80% cumulative crossing by that look
    psi_k = [solve(lambda p, k=k: cum_cross(Z, cs, p, k)) for k in range(K)]   # drift expressed as theta*sqrt(n_max)
    cands = {}
    # ---- A: arm rule pooled across leaves: MODEL_FADE on the handicap-line families (NFL_SPREAD, NBA_SPREAD, NHL_PUCK_LINE)
    A_fam = {"NFL": "NFL|NFL_SPREAD", "NBA": "NBA|NBA_SPREAD", "NHL": "NHL|NHL_PUCK_LINE"}
    wA = {s: GAMES_PER_WEEK[s] for s in A_fam}
    sdA = math.sqrt(sum(wA[s] * fs[(A_fam[s], "MODEL_FADE")]["sd"] ** 2 for s in A_fam) / sum(wA.values()))
    gA = {s: fs[(A_fam[s], "MODEL_FADE")] for s in A_fam}
    effA = sum(gA[s]["mean"] * gA[s]["games"] for s in A_fam) / sum(gA[s]["games"] for s in A_fam)
    cands["A"] = {"name": "MODEL_FADE pooled across leaves, handicap-line families", "sports": sorted(A_fam), "sd": sdA,
                  "backward_heldout": {s: {"mean": round(gA[s]["mean"], 4), "games": gA[s]["games"], "sd": round(gA[s]["sd"], 3)} for s in A_fam},
                  "backward_pooled_mean_games_weighted": round(effA, 4)}
    # ---- B: applied market-state split: RIDE the favourite (>= .65) after a down-move, pooled across every non-moneyline family and sport
    nonml = [f for (f, a) in fs if a == "RIDE" and "MONEYLINE" not in f and f.split("|")[0] in GAMES_PER_WEEK]
    sdB_lo = math.sqrt(sum(fs[(f, "RIDE")]["sd"] ** 2 * fs[(f, "RIDE")]["games"] for f in nonml) / sum(fs[(f, "RIDE")]["games"] for f in nonml))
    cands["B"] = {"name": "RIDE the favourite after a down-move (market-state split), pooled across families and sports", "sports": sorted(GAMES_PER_WEEK),
                  "sd": LEAF_SD_MEDIAN, "sd_low": sdB_lo, "sd_high": LEAF_SD_Q3,
                  "backward_heldout": "none per row state: the v1 map's fit table (in-sample) has RIDE | down, fav >= .65 at -0.010 net on 8,673 rows vs -0.004 flat"}
    # ---- C: the first-row ('na') no-bet split: not powered as a test, kept in the table for the record
    cands["C"] = {"name": "no bet on the first shadow row of a ticker ('na' move bin), pooled", "sports": sorted(GAMES_PER_WEEK), "sd": LEAF_SD_MEDIAN,
                  "backward_heldout": "fit table only: RIDE -0.060, FADE -0.099 per contract in 'na' leaves vs about -0.005 / -0.029 elsewhere (a wide opening spread, not a routing finding)"}
    table = {}
    for key, c in cands.items():
        sports = tuple(c["sports"])
        sd = c["sd"]
        th = DELTA_DESIGN / sd
        n_max = int(math.ceil((psi_design / th) ** 2))
        looks = []
        for k in range(K):
            n_k = int(math.ceil(n_max * t[k]))
            dk = psi_k[k] / math.sqrt(n_max) * sd                               # = theta_k * sd, theta_k = psi_k / sqrt(n_max)
            d_fix = 2.485 * sd / math.sqrt(n_k)
            looks.append({"look": k + 1, "info_fraction": t[k], "boundary_z": round(cs[k], 3), "n_games": n_k,
                          "date": (look_tuesday(date_of(n_k, sports)).isoformat() if date_of(n_k, sports) else None), "reach_date": (date_of(n_k, sports).isoformat() if date_of(n_k, sports) else None), "detectable_net_80pct_by_this_look": round(dk, 4),
                          "fixed_sample_2.485_sd_over_sqrt_n": round(d_fix, 4)})
        n_season = int(games_by(max(SEASON_END[s] for s in sports), sports))
        d_season = 2.485 * sd / math.sqrt(n_season)
        # P(cross by the decision date) under true effects (the pre-registered modal outcome)
        pc = {}
        for eff in (0.0, 0.01, 0.0233, 0.03, 0.05):
            pc[str(eff)] = round(cum_cross(Z, cs, (eff / sd) * math.sqrt(n_max), K - 1), 3)
        row = {"name": c["name"], "sports": list(sports), "sd_per_game": round(sd, 3), "games_per_week_pooled": round(sum(GAMES_PER_WEEK[s] for s in sports), 1),
               "design_effect": DELTA_DESIGN, "n_max_games": n_max, "decision_date_expected": (look_tuesday(date_of(n_max, sports)).isoformat() if date_of(n_max, sports) else None),
               "games_through_season_end": n_season, "detectable_net_at_season_end_fixed_n": round(d_season, 4), "looks": looks,
               "p_cross_by_decision_date_given_true_net": pc, "notes": {k: v for k, v in c.items() if k in ("backward_heldout", "backward_pooled_mean_games_weighted", "sd_low", "sd_high")}}
        if key == "B":
            for tag, sdx in (("sd_low", c["sd_low"]), ("sd_high", c["sd_high"])):
                nm = int(math.ceil((psi_design * sdx / DELTA_DESIGN) ** 2))
                row["notes"][tag + "_n_max"] = nm
                row["notes"][tag + "_decision_date"] = date_of(nm, sports).isoformat() if date_of(nm, sports) else None
        table[key] = row
    doc = {"as_of": "2026-12-09", "seed": SEED, "paths": N_PATHS, "looks_K": K, "alpha_one_sided": ALPHA, "power": POWER, "spending": "Lan-DeMets OBF-type, a(t)=2(1-Phi(z_.025/sqrt t))",
           "boundaries_z": [round(c, 3) for c in cs], "psi_design": round(psi_design, 4), "n_inflation_vs_fixed": round(obf_factor, 3),
           "F_assumed": F_ASSUMED.isoformat(), "games_per_week": GAMES_PER_WEEK, "season_end": {k: v.isoformat() for k, v in SEASON_END.items()},
           "candidates": table}
    json.dump(doc, open(safe_out(os.path.join(HERE, "power_table.json")), "w"), indent=1, sort_keys=True)
    print(json.dumps({k: {x: v[x] for x in ("sd_per_game", "n_max_games", "decision_date_expected", "games_through_season_end", "detectable_net_at_season_end_fixed_n",
                                           "p_cross_by_decision_date_given_true_net")} for k, v in table.items()}, indent=1))
    for k, v in table.items():
        print(k, [(l["n_games"], l["date"], l["detectable_net_80pct_by_this_look"]) for l in v["looks"]])
    print("boundaries", cs, "psi", psi_design, "inflation", obf_factor, v["notes"] if k == "B" else "")


def render(doc):
    c = doc["candidates"]
    L = ["# H-POOLED-1 power table (W154.4, as of %s)" % doc["as_of"], "",
         "**Generated by `power_table.py` (seed %d, %s paths) from committed files; never typed by hand.** One-sided alpha %.2f, %d%% power, %d looks at equal game-count steps, %s."
         % (doc["seed"], format(doc["paths"], ","), doc["alpha_one_sided"], int(doc["power"] * 100), doc["looks_K"], doc["spending"]),
         "Boundaries (z): %s. n_max is %.3gx the fixed-sample n (STEPBACK_W150_1 got 1.01x for exact OBF; this spending function costs a little more). "
         "Pooled games per week (box read 2026-12-05): %s. Season ends: %s. F (first scored game start) assumed %s." % (
             ", ".join(str(x) for x in doc["boundaries_z"]), doc["n_inflation_vs_fixed"], doc["games_per_week"], doc["season_end"], doc["F_assumed"]), ""]
    for key in ("A", "B", "C"):
        r = c[key]
        L += ["## %s. %s" % (key, r["name"]), "",
              "Sports %s, %s games a week pooled, per-game sd %.3f. Powered for +%.2f net per contract: **n_max %d games, expected decision date %s**. Games through the last season end %d (fixed-sample detectable net there: %.4f)." % (
                  "/".join(r["sports"]), r["games_per_week_pooled"], r["sd_per_game"], r["design_effect"], r["n_max_games"], r["decision_date_expected"],
                  r["games_through_season_end"], r["detectable_net_at_season_end_fixed_n"]), "",
              "| look | games | expected read date (Tuesday rule) | boundary z | smallest net detected at 80% by this look | fixed-sample 2.485 sd / sqrt(n) |", "|---|---|---|---|---|---|"]
        for l in r["looks"]:
            L.append("| %d | %d | %s | %.2f | %.4f | %.4f |" % (l["look"], l["n_games"], l["date"], l["boundary_z"], l["detectable_net_80pct_by_this_look"], l["fixed_sample_2.485_sd_over_sqrt_n"]))
        L += ["", "P(boundary crossed by the decision date) given the true net per contract: " + ", ".join("%s: %.0f%%" % (k, 100 * v) for k, v in r["p_cross_by_decision_date_given_true_net"].items()), ""]
        for k, v in r["notes"].items():
            L.append("- %s: %s" % (k, v))
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    main()
    d = json.load(open(os.path.join(HERE, "power_table.json")))
    open(safe_out(os.path.join(HERE, "POWER_TABLE.md")), "w").write(render(d))
