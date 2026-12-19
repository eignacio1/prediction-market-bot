# W163.2 — NFL player-stat ladders: which shape earns what (REPORT ONLY, no verdict)

Code: `collect.py` (all-game collector, resumable), `shape.py` (families), `engine.py` (nfl_game_draws column), `score.py`; `ppl.py` / `base_run.py` are unedited copies of 162.2's (#811). Numbers: `result_w163_2.json`.
Same admissible, paired, game-clustered 90% scoring as 162.2 (log loss, probabilities clipped [0.005, 0.995], Δ = first − second, negative = first better). No src edit.

## Read this first — what was and was not run
| Piece | Status |
|---|---|
| Coverage on ALL pre-floor games | **NOT done.** The operator stopped collection (it ran ~1.2 games/min, ~5 h total). **44 games collected, all 2025 regular season weeks 13–17** (Dec 2025; the collector sorts by ticker, so Oct–Nov 2025 and every 2026 game were not reached). Of 393 pre-floor games, 288 have a prop event; 244 remain (TO RUN line in the handoff). |
| Family chosen "on 2025 before week 10" | **NOT possible from the cache** (no weeks 1–9 collected; Kalshi's NFL props begin Oct 2025 anyway). Substitute: **select on weeks 13–14 (14 games, 1,690 held-out rungs), score on weeks 15–17 (30 games, 3,332 rungs).** Time-ordered, selection never sees the scoring weeks, but the selection set is thin. |
| Engine on board_v3 + player layer | Run: 30 / 30 scoring games built. **Neutral weather and matchup** (the point-in-time forecast and matchup-book snapshots are live-box files that do not exist for past games; box-only). Roster = nflverse week stats strictly before the game's week. Lines = median of the game's own spread / total ladders at tip − 1 h. |
| `w161_4_nfl_a` | **Not run:** `nfl_game_draws` takes no `joint_version` on this tree (unwired). Base layer only. |
| Anytime-TD stretch | **Not run.** |
| 2026 pre-floor games | **Not scored** (not collected). |

**Defect found (outside this block's files, for a GG):** the live batch candle endpoint answers *empty* for markets settled before the historical cutoff (2026-10-21), indistinguishable from "no quote". 162.2's NFL coverage (35–40% of games) may be understated for its pre-cutoff games; I did not re-check. `collect.py` falls back to per-ticker `/historical` candles when a whole batch is empty. Also: Kalshi writes Jacksonville as JAC and LA as LAR (nflverse: JAX, LA); a schedule-derived event suffix with the nflverse codes finds no event.

## 1. Coverage (44 collected games, all with a quoted ladder at tip − 1 h)
| family | games with event / scoreable ladder | ladders (≥2 two-sided rungs) | held-out rungs |
|---|---|---|---|
| KXNFLPASSYDS | 44 / 44 | 84 | 646 |
| KXNFLRECYDS | 44 / 44 | 445 | 2,022 |
| KXNFLRSHYDS | 43 / 43 | 216 | 972 |
| KXNFLREC (receptions) | 44 / 44 | 389 | 1,382 |
December 2025 ladders are quoted in every collected game (162.2's 35–40% for Sept–Oct 2026 may partly be the empty-batch defect above; unverified). Scoring clusters: **30 games**, twice 162.2's.

## 2. Columns (paired on the same rungs)
- **mid** the rung's own mid at tip − 1 h (the bar). **normal** 162.2's stand-in (truncated normal, fixed CVs; Poisson for receptions, which 162.2 had no shape for), level solved at the ladder's main rung.
- **better** a hurdle family at the same main-rung level, parameters picked on the selection weeks from a grid (audit in the json): RECYDS lognormal π0 .08 σ 1.1; RSHYDS lognormal π0 0 σ 1.1; PASSYDS gamma k 7 (grid edge, ≈ normal; its selection log loss 0.478 is *worse* than the normal's 0.457, so for PASSYDS "better" is not better on selection); REC zero-inflated Poisson π0 .10 (α = 0 is the grid edge).
- **engine** board_v3 + player layer draws, anchored on the game's main spread and total only, priced at every rung (no player level information). **engine_rung** the same draws tilted so the main rung equals its mid: engine *shape* at the market's *level* — the like-for-like comparison with normal / better. Engine rows are those whose player is in the draws (top-K by rate): 2,856 of 3,332 rungs; every engine comparison is on those rows only.

## 3. Results, held-out weeks 15–17 (30 games), Δ log loss [90% game-clustered]
Generic families vs the market (all rungs of the stat; negative = first better):
| stat | rungs | normal − mid | better − mid | better − normal |
|---|---|---|---|---|
| RECYDS | 1,342 | +0.191 [+0.098, +0.293] | **+0.029 [+0.009, +0.048]** | **−0.162 [−0.250, −0.079]** |
| RSHYDS | 633 | +0.085 [+0.026, +0.144] | +0.0005 [−0.022, +0.022] | −0.085 [−0.136, −0.034] |
| PASSYDS | 445 | +0.009 [−0.044, +0.068] | −0.011 [−0.055, +0.029] | −0.020 [−0.062, +0.018] |
| REC | 912 | +0.045 [+0.000, +0.097] | +0.035 [−0.006, +0.080] | −0.011 [−0.017, −0.004] |
| yards pooled | 2,420 | +0.130 [+0.070, +0.193] | +0.014 [−0.006, +0.031] | −0.116 [−0.169, −0.064] |

Engine on its own rows (same rows for every column):
| stat | rows / games | engine − mid | engine − better | engine_rung − better | engine_rung − normal | engine_rung − mid |
|---|---|---|---|---|---|---|
| RECYDS | 1,178 / 30 | +0.035 [+0.005, +0.067] | +0.009 [−0.031, +0.048] | **−0.018 [−0.033, −0.004]** | −0.135 [−0.231, −0.052] | +0.008 [−0.009, +0.025] |
| RSHYDS | 486 / 29 | +0.049 [−0.008, +0.105] | +0.039 [−0.024, +0.099] | −0.021 [−0.046, +0.002] | −0.081 [−0.134, −0.032] | −0.011 [−0.031, +0.010] |
| PASSYDS | 371 / 28 | +0.020 [−0.022, +0.062] | +0.029 [−0.014, +0.074] | +0.014 [−0.016, +0.047] | +0.004 [−0.018, +0.024] | +0.004 [−0.015, +0.022] |
| REC | 821 / 30 | +0.017 [−0.010, +0.045] | −0.008 [−0.054, +0.036] | **−0.029 [−0.058, −0.002]** | −0.037 [−0.071, −0.008] | −0.004 [−0.022, +0.014] |
| yards pooled | 2,035 / 30 | +0.036 [+0.009, +0.062] | +0.020 [−0.011, +0.048] | −0.013 [−0.025, −0.002] | −0.097 [−0.156, −0.045] | +0.003 [−0.011, +0.015] |
Levels (log loss, engine rows): RECYDS mid .594 · engine_rung .602 · better .621 · engine .630 · normal .737. Brier and the mid 0.10–0.90 subset are in the json and agree in sign.

What the numbers say, without a verdict:
- **The 162.2 room was mostly the shape family, not the engine.** On receiving yards the normal misses the ladder by +0.191; a zero-inflated lognormal at the same level cuts that to +0.029 (still above zero). On rushing yards it closes to zero (+0.0005). 162.2's pooled-NFL +0.088 on 14–16 games was one family's number.
- **Engine shape at the market's level beats the best generic family on receiving yards (−0.018) and receptions (−0.029) and ties the market** (engine_rung − mid inside noise on all four stats). That is a shape result at a level the market supplied; **without the level (engine, game anchor only) the engine is behind the market** on receiving yards (+0.035) and pooled yards, and not separable from the better generic family.
- Passing yards: everything is within noise of the mid on 28–30 games.

## Not verified / limits
- **Weeks 13–17 of one season, 30 scoring clusters, a 14-game selection set;** no 2026 game and no Oct–Nov 2025 game. Late-season ladders may differ (rest, weather, injuries). Selection grid edges (PASSYDS k = 7, REC α = 0) mean the grid, not the data, may bound those picks. The normal is not in the selection grid.
- Engine: neutral weather / matchup; availability unchecked (flag `availability_unchecked`); 476 rungs (14%) have a player outside the draws' top-K and are dropped from the engine tables, so the engine rows over-represent regular players. n_draws 10,000 (not 20,000).
- Settlement is Kalshi's own `result`; non-yes/no results are dropped.
- Level asymmetry as in 162.2: normal / better / engine_rung see the ladder's main rung; engine does not.

## Routing words
On this sample, **RECYDS: the engine shape earns a place at the market's level** (beats the best generic family by 0.018, ties the market), but a zero-inflated skewed generic family already recovers ~85% of the normal's gap, so the engine's added value over it is small and only the level-anchored form shows it. **RSHYDS: the generic skewed family suffices** (equals the market); engine_rung is directionally ahead (−0.021) but its interval touches zero. **REC: engine shape at the market level leads the generic family (−0.029)**; both stay above the market unanchored. **PASSYDS: the generic shape suffices** (all within noise). Next n: the TO RUN collection (244 games: Oct–Nov 2025 and all 2026 pre-floor) roughly quadruples clusters and gives the block's intended selection window; RECYDS needs ~2× the current clusters to put the ±0.015 engine_rung − better interval clearly off zero, and RSHYDS / PASSYDS need the full set.
