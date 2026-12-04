# EXP-NFLD1-001 — NFL board v3: a play-by-play simulation conditioned on forecast weather and matchup inside the draws (pre-registration)

**Last reviewed:** 2026-12-04 (W141.4: section 8 added; W136.3 original). **Status:** pre-registered, committed before any forward row exists and before any market outcome is joined to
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

## 8. Challenger ledger clause (W141.4, 2026-12-04; added before any v3 forward row exists, and no v3 number has been joined to a market outcome)
Nothing in sections 1-7 changes: same estimand, same judged n (595 games per leaf), same verdict words, same modal outcome. This clause only fixes
how the forward rows are written, so the section 3 comparison is computable and no field is chosen after a row.
- **Where.** `exp_output/PREGAME_SHADOW_NFLV3/NFLV3_{market_type}_T1.jsonl`, sport label `NFLV3` (the NFLQB convention). Written by the existing
  `scripts/run_pregame_shadow.py` T1 run (12-48 h before kickoff), once per (run, market), **only while `PM_NFL_ENGINE_V3=on`** (default off). The
  frozen NFL rows, router fields and arm orders are not read for writing or altered (flag-off proof in `tests/test_w141_4_nfl_v3_challenger.py`).
  Markets: the four NFL game families already shadowed (moneyline, spread, game total, team total), every listed rung.
- **One row carries all three prices.** `p_yes` = v3-conditioned; `p_yes_v3_neutral` = same simulation, same draws, weather and matchup zeroed (the
  section 3 primary comparator); `p_yes_board_v2` = board_v2 at the same market lines (the section 3 secondary comparator). All three are read off
  their boards by one function (`combo_price.parse_leg` + `_holds`, strike N means margin / total / team points >= N), so a difference between
  them is the engine and never a convention. Moneyline ties pay neither side on all three (Kalshi tie rule still unverified, flagged on the row).
- **The market's lines.** Main spread and main total are read from the **Kalshi ladder at row time**: each YES mid (bid > 0, ask < 1, half-spread
  <= 5c) is a point on P(margin > x) or P(total > x); the line is where the interpolated curve crosses 0.5 (the same half-integer interpolation
  `board_v2._median_gap` uses). A game with no straddling pair of points, or points more than 3 apart, is **skipped and counted**, never filled
  from another source. The nflverse schedule line is logged beside it for reference only.
- **Inputs, point in time and source-stamped on every row.** Weather: the forecast capture used (Open-Meteo, `issued_utc`, `lead_h`, source), its
  exposures after kappa; a missing or refused forecast runs weather-neutral and says so (`weather_used: false`). Matchup: `MatchupBook.cross`
  for each offence against the other defence (the units the coefficients were fitted on), plus `data_through_utc`, the game's week, the last week in
  the book and **weeks missing**. board_v2 library: the frozen committed snapshot `decision_trees/filter_data/nfl_board_library.csv` (nflverse regular-season games 2011-2025, 3,919 games with both scores
  and both closing lines; sha256 in `nfl_board_library_meta.json` and on every row), seasons strictly before the game's season (`build_library(before_season=season)`).
  *Amended 2026-12-04, still before any v3 row:* the T1 cron's schedule cache carries scores but no closing lines and the NFL_EVENTS store is not on the box, so
  the comparator cannot read either; the snapshot is rebuilt only by hand, after a season ends (`scripts/nfl_build_board_library.py`), never by a cron.
  Simulation: 20,000 draws, seed 20261201, params sha256 and kappa stamped.
- **Stated limitation, before any row.** The matchup book is the committed snapshot `decision_trees/filter_data/nfl_team_games.csv` (data through
  2026-11-10, built once in W113.2, no refresh job). For the 2026 weeks after its last game the conditioned matchup term is built from older games
  only. That is point-in-time safe and it is stale: every row carries `weeks_missing`, and a row with weeks_missing > 0 is not evidence about the
  matchup split's value at current form. The 2026 stub is a plumbing check (section 4) and is read for nothing else.
- **Not in this clause.** No settlement, calibration-engine registration or scoring job is added; scoring is dated to 2027+ in section 4 and the
  rows carry every field settlement needs.

