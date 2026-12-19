# W166.4 — NBA player props: does the engine shape route anywhere? (REPORT ONLY, partial sample)

Method = 165.4's (`../nba_props_shape/RESULT_W165_4_NBA.md`), same columns; the scorer is `score_nba.py` (copy, reads this folder's `out/`, caches engine columns per game). Numbers: `result_w166_4_local.json`. Log loss / Brier, clipped [0.005, 0.995], paired, game-clustered 90% intervals, Δ = first − second, **negative = first better**. Selection on the earlier dates (up to 2026-04-02, 86 games, 5,449 rungs), scoring on the later (2026-04-02 to 04-13, 91 games, 4,171 rungs).

## Read this first — what was and was not run
| Piece | Status |
|---|---|
| Sample | **177 games, all 2026-03-20 to 04-13 (end of 2025-26 regular season)**: 165.4's 92 plus 85 more collected locally in 60 minutes (public API, ~1.4 games/min). ~820 of the 1,000 games with a prop event are still uncollected. **No 2026-27 game is in this result.** |
| Box collection | **Not run.** `props_collect_nba_2025_26`, `props_score_nba` and the collector were not on `main` until #827 landed mid-session, and the NBA scorer and 2026-27 universe are only in this PR. Handed off as TO RUN below. |
| 2026-27 | Collector now builds a 2026-27 universe from the box's ESPN schedule (368 admissible regular-season games in the local copy). The engine has no inputs after 2026-11-06, so those games get mid + generic columns only. Tips are scheduled tips (flag `tip_source`). Tested on synthetic data, never run against Kalshi. |
| Engine rows | 42 games built this run + 48 cached; 146 player-rows not in the draws (dropped, as in 165.4); 1 game infeasible anchor. No injury shift (`availability_unchecked`). |
| Stretch (points × rebounds, points × threes) | Done on the same later-half games (`stretch_joint_nba.py`, `result_stretch_w166_4.json`); see the section below. |

## Held-out later half, Δ log loss [90% game-clustered]
Generic families vs the market (all rungs):
| stat | rungs / games | better − mid | normal − mid | family chosen on the earlier half |
|---|---|---|---|---|
| points | 1,285 / 89 | **+0.009 [+0.002, +0.016]** | +0.011 [+0.005, +0.017] | hurdle lognormal π0 .08 σ .35 |
| rebounds | 1,274 / 85 | **+0.031 [+0.005, +0.064]** | +0.036 [+0.008, +0.074] | hurdle NB π0 0 α .10 |
| assists | 852 / 85 | −0.004 [−0.015, +0.007] | 0.000 [−0.011, +0.013] | hurdle NB π0 0 α .10 |
| threes | 760 / 73 | 0.000 [−0.014, +0.016] | 0.000 [−0.014, +0.016] | hurdle NB α 0 (Poisson) |

Engine on its own rows:
| stat | rows / games | engine − mid | engine_rung − better | engine_rung − mid | Brier engine_rung − better |
|---|---|---|---|---|---|
| points | 1,173 / 88 | **+0.050 [+0.027, +0.074]** | 0.000 [−0.010, +0.011] | +0.008 [−0.004, +0.021] | −0.001 [−0.004, +0.002] |
| rebounds | 1,171 / 84 | +0.019 [−0.001, +0.039] | **−0.023 [−0.050, −0.003]** | +0.011 [−0.002, +0.026] | **−0.005 [−0.010, −0.001]** |
| assists | 776 / 84 | **+0.045 [+0.019, +0.072]** | +0.012 [−0.002, +0.026] | +0.008 [−0.003, +0.020] | +0.003 [0.000, +0.007] |
| threes | 694 / 69 | **+0.059 [+0.029, +0.091]** | +0.015 [−0.003, +0.031] | +0.015 [−0.001, +0.032] | +0.003 [−0.001, +0.008] |
| pooled | 3,814 / 90 | +0.041 [+0.027, +0.057] | −0.002 [−0.012, +0.007] | **+0.010 [+0.003, +0.018]** | −0.001 [−0.003, +0.002] |
`w161_4_nba_a` (engine_corr_rung − engine_rung): within ±0.001 everywhere.

## Routes (n = rungs / games, this sample only)
- **Rebounds: the engine shape at the market's level beats the best generic family on both log loss and Brier, intervals clear of zero (n 1,171 / 84; 165.4 had it touching zero on 42 games).** It still does not beat the mid (+0.011, interval spans 0). Route: ride the market, engine-shape as the filter / sizing input in the tree; not a fade entry. Evidence id for 166.1's table: `W166.4 / result_w166_4_local.json / tables.rebounds.engine_set`. Provisional → routed **for this fortnight**; the full-season re-score on the box is still owed before treating it as season-wide.
- **Points: ride the market.** Every shape loses to the mid (generic +0.009, interval off zero). n 1,285 / 89.
- **Assists: ride the market; generic NB suffices.** All inside noise. n 852 / 85.
- **Threes: ride the market.** Poisson equals the mid; engine behind. n 760 / 73.

## Stretch: same-player points × rebounds and points × threes (later half)
Event = both stats' main rungs hit; realised y = product of the two settled rungs. Both columns use the market's own marginals; they differ only in dependence: `indep` = mA·mB, `joint` = the engine's anchored draws re-levelled to (mA, mB) by iterative proportional fitting of the 2×2 cell masses (the two-stat form of engine_rung; the single-stat tilt does not define a joint). Δ log loss, joint − indep, 90% game-clustered:
| pair | rows / games | realised rate | indep mean | joint mean | Δ log loss | Δ Brier |
|---|---|---|---|---|---|---|
| points × rebounds | 340 / 84 | .285 | .247 | .269 | −0.002 [−0.007, +0.003] | −0.001 [−0.002, +0.001] |
| points × threes | 207 / 69 | .343 | .238 | .352 | −0.027 [−0.057, +0.001] | −0.010 [−0.022, +0.002] |
| both | 547 / 85 | .307 | .244 | .300 | −0.011 [−0.024, +0.002] | −0.004 [−0.009, +0.001] |
Reading: players who hit one main rung hit the other more often than the market's independent product says (realised .307 vs .244). The engine's dependence recovers most of that gap (.300) and points × threes is the larger effect, but no interval clears zero at this n. Route: parlay legs on the same player are positively correlated; the engine dependence is the better price, not yet a measured one. Note that `joint` is not `engine_corr_rung` (that column changes nothing for players, above).

## Not verified / limits
- One fortnight of the season's end (rest, clinched seeds). Selection and scoring dates are adjacent, 2 weeks each. Different months may route differently — that is what the box collection is for.
- Selection grid edges: threes α = 0; rebounds / assists α .10.
- Engine means are out-of-sample only after 2026-02-11 (all games here are).
- The 2026-27 universe and the two new box keys have never run on the box. `props_build_inputs_nba` memory (600M) is a guess.
