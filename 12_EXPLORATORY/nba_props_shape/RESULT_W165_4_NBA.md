# W165.4 (addendum) — NBA player props: does the engine shape earn anywhere? (REPORT ONLY)

Method = 163.2's (`../nfl_props_shape/RESULT_W163_2.md`): `collect.py`, `score.py`, `shape.py` copied here (plus the unedited `ppl.py` / `base_run.py` they need and W161.4's `nba_inputs.py` recipe); nothing imports from another folder except `src/` (and `nba_inputs.py`'s own helper imports of W160.2-A / W161.4 modules, read-only). Numbers: `result_w165_4_nba.json`. Log loss and Brier, probabilities clipped [0.005, 0.995], paired, game-clustered 90% intervals, Δ = first − second, **negative = first better**.

## Read this first — what was and was not run
| Piece | Status |
|---|---|
| Collection | **Hit the 60-minute cap: 92 games** (newest first, 5 parallel shards, ~1.9 games/min on the public API). **All 92 are 1–13 April 2026, the last fortnight of the 2025-26 regular season.** 1,000 of 1,155 engine-priceable games have a KXNBAPTS event; ~900 were never reached. Re-run line: `run_collect.sh` (resumable). |
| Games after Nov 6 | Allowed by the addendum, but **none is scoreable here**: the engine's inputs (`nba_inputs.load`, local evidence copy) stop at the end of 2025-26, so no 2026-27 game has a roster / PAM / matchup row. |
| Selection / scoring | Earlier half of dates (46 games, 1 Apr–8 Apr, 2,627 rungs) selects each stat's generic family; later half (46 games, 8–13 Apr, **1,665 held-out rungs**) scores. Time-ordered, selection never sees scoring games. |
| Engine | `BoardDrawsCache` v4_pam, anchored on the game's ML / main spread / main total at tip − 1 h; **46 / 46 scoring games built**. Means are out-of-sample (the means model and PAM ridge are fitted before 2026-02-11). 120 rungs (7%) whose player is not in the draws are dropped from every engine table. No injury-report shift in v4_pam (flag `availability_unchecked`): roster = expected rotation. |
| `engine_rung` | **163.2's tilt**, not `anchor(..., player_rungs=True)`: PR #820 is still OPEN. |
| `engine_corr_rung` (`w161_4_nba_a`) | Run. |
| Defect (outside this block) | Same as 163.2: the live batch-candle endpoint answers *empty* for markets settled before the historical cutoff. The first 8 games collected came back with zero quotes until `collect.py` took 163.2's `/historical` per-ticker fallback; they were discarded and the run restarted (the 60 min counts from the restart). |

## Held-out later half, Δ log loss [90% game-clustered] (46 games)
Generic families vs the market (all rungs of the stat):
| stat | rungs | normal − mid | better − mid | better − normal | family chosen on the earlier half |
|---|---|---|---|---|---|
| points | 510 | +0.018 [+0.006, +0.029] | **+0.016 [+0.002, +0.030]** | −0.001 [−0.005, +0.003] | lognormal π0 .08 σ .35 |
| rebounds | 516 | +0.060 [−0.003, +0.152] | +0.049 [−0.007, +0.129] | −0.012 [−0.027, +0.000] | zero-inflated NB π0 .05 α .05 |
| assists | 334 | +0.013 [−0.013, +0.045] | +0.002 [−0.021, +0.031] | −0.011 [−0.020, −0.003] | NB π0 0 α .05 |
| threes | 305 | +0.004 [−0.005, +0.013] | +0.004 [−0.005, +0.013] | 0 (Poisson picked) | Poisson |

Engine on its own rows (same rows in every column of a line):
| stat | rows / games | engine − mid | engine − better | engine_rung − better | engine_rung − mid | engine_corr_rung − engine_rung |
|---|---|---|---|---|---|---|
| points | 474 / 45 | **+0.060 [+0.018, +0.110]** | +0.043 [+0.003, +0.092] | −0.001 [−0.020, +0.021] | +0.015 [−0.009, +0.043] | 0.000 [0.000, 0.000] |
| rebounds | 486 / 42 | +0.011 [−0.024, +0.053] | −0.042 [−0.125, +0.027] | **−0.041 [−0.099, +0.001]** (Brier −0.009 [−0.020, −0.0003]) | +0.012 [−0.012, +0.043] | −0.0015 [−0.004, +0.001] |
| assists | 302 / 42 | +0.031 [−0.011, +0.082] | +0.021 [−0.036, +0.081] | −0.007 [−0.037, +0.022] | +0.003 [−0.015, +0.023] | −0.001 [−0.003, +0.001] |
| threes | 283 / 33 | **+0.066 [+0.014, +0.127]** | +0.062 [+0.011, +0.124] | +0.016 [−0.004, +0.039] | +0.020 [−0.001, +0.044] | 0.000 [0.000, 0.000] |
| pooled | 1,545 / 46 | +0.040 [+0.013, +0.071] | +0.015 [−0.019, +0.053] | −0.012 [−0.032, +0.008] | +0.013 [+0.0001, +0.027] | −0.0006 [−0.002, +0.0002] |
Levels (log loss, engine rows, pooled): mid .4795 · engine_rung .4922 · engine_corr_rung .4915 · better .5040 · normal .5098 · engine .5194. Brier agrees in sign on every line above.

## What the numbers say, without a verdict
- **No column beats the mid on any stat.** Every `… − mid` interval is above zero or contains it; none is below. Points: even the best generic family is worse than the market (+0.016, interval off zero).
- **The engine's own level (game anchor only) is behind the market on points (+0.060) and threes (+0.066)**, and ties it on rebounds (+0.011) and assists (+0.031, inside noise). Rebounds is the one stat where the engine without any player-level price is not measurably worse than the market.
- **Engine shape at the market's level (`engine_rung`) is the best shape on rebounds** (−0.041 vs the best generic family, interval touches zero on log loss, clear of zero on Brier) and level with the generic families on points and assists; **worse-looking on threes** (+0.016, ns). It does not beat the mid anywhere (pooled +0.013 [+0.0001, +0.027]).
- **`w161_4_nba_a` changes nothing for players** (points and threes identical to the base to four places; rebounds / assists within ±0.002).
- Points, assists, threes: the generic skewed / NB family at the main-rung level is as good as anything tested; the choice among them is inside noise.

## Routing words (these rows feed 165.5's route table)
- **Points: ride the market.** Engine and generic shapes lose to the mid; routed to ride / no bet in these leaves. n = 510 rungs, 45 games.
- **Rebounds: the engine shape at the market's level earns the shape slot** (best of the shapes tested, borderline on log loss, clear on Brier), and the unanchored engine ties the market; it does not beat the mid, so the arm is ride the market with the engine shape as the filter / sizing input to test, not a fade entry. n = 486 rungs, 42 games. Most promising of the four; needs the rest of the season to tell.
- **Assists: ride the market; the generic NB shape suffices.** Everything is inside noise of the mid. n = 302 rungs, 42 games.
- **Threes: ride the market.** The engine (both forms) is behind; Poisson at the main rung equals the mid. n = 283 rungs, 33 games.

## Not verified / limits
- **92 games, one fortnight (1–13 Apr 2026), the end of the regular season** (rest, load management, clinched seeds); 46 selection and 46 scoring clusters. A different part of the season may route differently. About 900 more games with a prop event exist in the engine's window; reaching them needs ~8 hours at the public API's pace (resume `run_collect.sh`).
- Selection grid edges: threes picked Poisson (α = 0 is the grid edge); assists / rebounds α = .05 is near the edge. The normal is not in the selection grid.
- Quotes are the carried-forward two-sided mid at tip − 1 h; settlement is Kalshi's own `result`; non-yes/no results are dropped.
- Level asymmetry as in 163.2: normal / better / engine_rung see the ladder's main rung; engine does not.
- The box's score read timed out (exit 124). Locally the engine inputs build in 47 s; collection is the slow step (~1.9 games/min), which is the likely cause there; I did not read the box.
