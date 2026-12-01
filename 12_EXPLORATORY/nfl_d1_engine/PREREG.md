# EXP-NFLD1-001 — NFL board v3: a play-by-play simulation conditioned on forecast weather and matchup inside the draws (pre-registration)

**Last reviewed:** 2026-12-01 (W136.3). **Status:** pre-registered, committed before any forward row exists and before any market outcome is joined to
a v3 number. Code ships behind `PM_NFL_ENGINE_V3`, **default OFF**. Doctrine: DOCTRINE.md §1 (ADR-0077). Shadow only; orders follow v1 / router v2;
`kelly_fraction` untouched.

**Measure moved:** DEPTH D1 (NFL: weather and matchup become factor classes the pre-game model *conditions on*, once the flag is on) and D3 (+1
pre-registered challenger for the NFL game family). Until the flag is on, D1 NFL is unchanged. Nothing here is a verdict.

## 1. What v3 is
`nfl_engine/board_v3.py`: 130 plays per half. Each play: pass/run choice (fitted logit), then sack / interception / completion / fumble, yards from
quantile banks, clock; punts, field goals, extra points, turnovers, penalty no-plays, a fourth-down go / kick / punt rule, overtime as a coin. Weather
(wind over 10 mph, cold under 50 F, precipitation flag) moves the pass-call logit, the sack / interception / completion / fumble logits and the mean of
the yardage banks. Matchup (offence pass EPA, rush success, pressure crosses from `MatchupBook`) moves the same logits. Coefficients are fitted on
nflverse pbp 2013-2025 (`fit_params.py`, `v3_params.json`). Realised weather trains them; **forecast weather scaled by kappa** (wind 0.756, cold 0.887,
precipitation 0.368, the slope of realised on forecast exposure over the backfill overlap) is all it ever sees at pricing time.

**Anchoring.** A neutral run (no weather, league-average matchup) and a conditioned run share every uniform draw (common random numbers). The market's
spread and total are set as the medians of the neutral run by the same exponential tilt as board_v2; that tilt is applied per draw to the conditioned
run, so the weather / matchup shift survives anchoring. Output is a `board_v2.Board`.

## 2. As-of rules (every input is known at the decision time)
Weather: `assert_priceable` — a forecast issued at least 12 h before kickoff; realised weather is refused. Roof: dome or closed zeroes all weather.
Matchup: `MatchupBook` crosses built from games strictly before the game date. Spread and total: the market's at decision time. No retraining in
production (Hard Rule 4): `v3_params.json` is frozen. $0 data only.

## 3. The comparison (pre-registered)
Rows: forward **2026 and later** NFL rows only, shadow-logged once the flag is on; the 2013-2025 history trains coefficients and is never scored.
Unit: a (game, market, rung) row on Kalshi quotes (real ladder quotes, not proxies), cell x leaf of the existing NFL trees.
- **Primary (removes the shape confound):** v3-conditioned vs **v3-neutral** (same simulation, weather and matchup zeroed). Difference in per-leaf
  net after costs when each model's pmf is the tree's `model_p` input (arms ride / fade / no bet by the fit routing), game-clustered, paired by game.
- **Secondary:** v3-conditioned vs board_v2 on the same rows (what swapping the engine does).
- Net = gross − `quant.costs.taker_entry_cost` at the observed half-spread. Per leaf, by arm. Calibration (Brier, log loss vs the market) is reported
  **last** and is never the verdict.
- Verdict words: *arm earned in this leaf* / *routed to ride / no bet in this leaf* / *not judged: n below judged n*. Losing look = "hypothesis closed
  (EXP-NFLD1-001, parked for R&D)"; no cell, market or arm closes.

## 4. Judged n (from variance, `quant.variance.games_needed`)
Assumptions, stated: per-row net SD 0.50 on a $1 payout (mid-priced binary), 15 rows per game, within-game ICC 0.30, alpha 0.05 one-sided, power
0.80, smallest effect worth acting on **3¢ net per contract**. **Judged n = 595 games per leaf** (214 at 5¢, 1,340 at 2¢; 916 if only 3 rows per
game). A full regular season is 272 games and a leaf holds a fraction of them, so **n is not reachable in 2026**: the flag is off, so no row exists
today, and about 6 regular-season weeks plus the playoffs remain (schedule not re-read in this block). It is not reachable in the 2027 season either
for any leaf below the full slate. Honest dating: **first descriptive look at the end of the 2027 regular season (week 18, early Jan 2028)**, labelled
descriptive with its n printed; first *judged* look when a leaf reaches 595 games, which at 272 games a year pooled over leaves of the same arm is
**the end of the 2028 regular season (Jan 2029)** unless the leaf split is coarser. The 2026 stub, if the flag is turned on, is a plumbing check
(rows log, weather and matchup inputs present) and is read for nothing else. n is never shrunk to fit a calendar.

## 5. Modal outcome
**Expected: v3-conditioned and v3-neutral differ by less than the cost in most leaves, so most leaves route to ride / no bet.** The consensus lines
already price public weather and matchup. The place the shift should matter is totals and passing-yards ladders in wind over 15 mph (sanity check:
simulated wind effect −2.4 points of total per +10 mph over the knee, history −2.1 ± 0.9, `RESULT.md`). If nothing clears, the result is a routing
fact, not a stop.

## 6. Limitations (stated before any row)
Overtime is a coin (3 or 7, 7% tie). No end-of-half or two-minute logic, no two-point attempts, no coach-specific fourth-down behaviour, yardage is
not down-and-distance specific, kick returns sit inside the drive-start bank. Cold is slightly over-modelled against history (simulated −0.67 per
unit, history +0.03 ± 0.37). Margin SD 13.3 vs ~13.5 real; total 45.2 neutral.

## 7. Overlap with earlier looks
W126.5 (EXP-NFLSPLITS-001) and W128.3 (EXP-NFLPLAYLEVEL-001) tested weather and matchup as categorical splits on proxy prices: 0 earned. This is
new in moving the simulated probabilities themselves; it reuses none of their leaves.
