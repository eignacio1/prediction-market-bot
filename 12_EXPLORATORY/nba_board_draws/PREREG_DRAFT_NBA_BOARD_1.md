# PREREG DRAFT — NBA-BOARD-1: router(engine p) vs router(serving p), pooled across NBA families (W160.2-A)

**Status: DRAFT for Earl** (COMMON_RULES_W160 rule 4; the window approves it by name under the 12-08 delegation, and a change of what serves a cell is Earl's).
Never frozen by this file. Last reviewed 2026-12-16. Nothing here was written after any forward row of this test existed: the test's rows do not exist yet
(the runner is 160.1's and is OFF).

## Hypothesis (one test; a loss closes only this test, "hypothesis closed (EXP-id, parked for R&D)")
**H-BOARD-NBA-1.** Routing each NBA board market with `p_engine` read off the one-draw board (`nba_engine/board_draws_nba.py`: engine_v4_pam means + joint
player layer, one `GameDraws` per game) earns more **net per contract, after costs, held out, game-clustered** than routing the same market with `p_serving`
(EXP-038 game lines; EXP-047 reb / ast / threes; EXP-039 points), through the same router, evidence tables, quote and costs. Only the `p` differs.

## Unit, level and pooling (B-198)
- Mechanism level, not leaf level: ONE pooled contrast over every row where the two routes differ in arm or side, pooled across the 8 registered NBA families
  (moneyline, spread, game total, team total, player points / rebounds / assists / threes). Family is a stratum in the report, never a separate verdict.
- Unit = game (cluster). Rows where both routes pick the same arm and side add 0 to the contrast and are counted, not scored.
- Statistic: mean over games of the per-game mean of `net(route on p_engine) - net(route on p_serving)`, per arm and pooled.
- Monitoring: sequential, one look per 100 new games after the first (alpha-spending fixed at freeze); Brier / log loss are reported last, never the verdict.

## Detectable effect and decision date (stated, with the assumption that sets them)
MDE (80% power, one-sided 0.05) = 2.5 x sd / sqrt(n) games (STEPBACK_W150_1). The sd of the per-game difference is NOT measured for this contrast (no row exists);
it is bounded two ways: 0.189 (W151.5's measured per-game difference, moneyline, v4 vs v4+PAM, n 397) and 0.30 (the convention).

| games with both p's logged (n) | MDE at sd 0.189 | MDE at sd 0.30 |
|---|---|---|
| 150 | 0.039 | 0.061 |
| 350 | 0.025 | 0.040 |
| 700 | 0.018 | 0.028 |

**Assumption that fixes the date:** the NBA regular season has ~49 games a week and logging starts when the window switches the 160.1 runner on (NOT in this
block's control). If it starts by 2027-01-04, n is ~350 games by about 2027-02-22 and ~700 by the end of the regular season. **Decision date: the first
sequential look with n >= 350 games (detectable 0.025 to 0.040 per game), no later than the last regular-season game of 2026-27.** The season-end date was
not verified here (mid-April 2027 assumed). If logging starts after 2027-02-15, n >= 350 is not reachable this season and the document records "not judged this
season" at freeze rather than discovering it later.

## Pre-registered modal outcome (P3, written before any row)
The pooled contrast's interval spans zero. Reason: for the four game-line families the engine and EXP-038 are the same kind of model, and v4_pam's PAM shift did not
help held-out (W151.5: -0.004 per game [-0.023, +0.014], 0 of 3 routed leaves changed arm). The board's structural difference is the correlated player layer, which
changes player-prop `p` through the shared minutes / pace / usage latents (W113.3) and prices combos; combos are not in this test (no Kalshi NBA combo market).

## Guardrails
Kelly 0, demo only, $0, no change to any serving price, frozen EXP-036/037/038/039/047 and EXP-044c artifacts untouched. No forward row of LEAF-MAP-FWD, H-POOLED-1,
EXP-039, EXP-047, H-EXEC-4 or the others in COMMON_RULES_W160 rule 3 is read to write or run this draft.

## Preconditions before it can freeze
1. 160.1's runner logs `p_engine` (from `BoardDrawsCache`, with `inputs_stamp`, `seed`, `model_id`) beside `p_serving` per row (dual-p routing record).
2. Roster and PAM inputs are fed point-in-time by the runner (this module cannot make a stale roster fresh); the runner states its box memory line.
3. The GG for the `engine_v2.simulate` tie leak is registered (both arms' moneyline rows are affected if the runner ever reads v2 draws).
4. n and sd are re-derived at the freeze commit from whatever rows exist by then, and the table above is replaced by those numbers.
