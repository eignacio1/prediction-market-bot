# RESULT W166.3: execution backfill run and arm-cost table (PARTIAL: keys not run)

**Last reviewed:** 2026-12-19. **Label on every number from these keys: BACKFILL, never live execution evidence (GG-527).**

## Status
- **Step 1 calibrate key: RAN** (box, 12-19 09:13Z, `04_EXECUTION/BOX_TASKS/results/20261219T090557Z_exec_backfill_calibrate_read.md`).
- **Step 1 net key: RAN ONCE, FAILED** (`20261219T091341Z_exec_backfill_net_read.md`: exit 255, no output; the box has ~600 MB free and the key was capped at 300 MB). Fixed in this PR (records kept as tuples, strings interned,
  gc per sport, peak RSS printed per sport and in the JSON, cap 400M as `board_anchor_accept_*` uses). **TO RUN after this PR merges:** `exec_backfill_net_read`, one request, outside 16Z-04Z. Sealed sha256: none yet.
  I could not read the box's memory (no ssh), so the fix is a reduction, not a measured one: if it dies again, the next step is a per-sport key.
- **Steps 3 and 5 (net per arm, PREREG power numbers): NOT DONE**, they need the net key. **Step 4 DONE** (below). STRETCH: measured, section 3.

## 1. Arm-cost table (default OFF)
`src/prediction_market_bot/decision_trees/arm_costs/` (`arm_cost_table.json` + loader). Row = (router tree, family) with `taker_cost_cents`, `taker_fill_share`, `n_games`, `evidence_id`; a row without an evidence id is refused.
**0 rows shipped: nothing is entered until the net key prints a table.** `PM_ARM_COST_TABLE` attaches the row to `Route.arm_cost` and changes no tree, side, reasons or size. Golden test
`tests/test_w166_3_arm_costs.py`: 1,200 routes hashed from the router before the edit; switch absent, and switch on with the empty table, give the same sha256.

## 2. Calibration, BACKFILL vs demo (costs only; 13,677 placed arm orders 11-06..12-19; props log not read)
| arm x placement | orders | demo filled | taker backfill yes / no / unknown_depth / no_book | resting | decidable (n) | agree | over-fill |
|---|---|---|---|---|---|---|---|
| FADE rest | 2659 | 100 | 0 / 612 / 11 / 2036 | all unknown_tape | 0 | none | none |
| MODEL_FADE rest | 3985 | 68 | 0 / 390 / 2 / 3593 | all unknown_tape | 0 | none | none |
| MOMENTUM rest | 3218 | 246 | 15 / 789 / 2 / 2412 | all unknown_tape | 15 | 0.333 | 0.667 (FP 10, TP 5) |
| RIDE rest | 3798 | 83 | 1 / 550 / 0 / 3247 | all unknown_tape | 1 | 0.0 | 1.0 (FP 1) |
| RIDE taker | 17 | 17 | 6 / 0 / 0 / 11 | all unknown_tape | 6 | 1.0 | 0.0 (TP 6) |
Price gap, demo fill minus predicted, cents: MOMENTUM rest (-5.8, n 5), RIDE taker (+0.167, n 6). Under-fill: 0 in every row.
**Against the pre-registered modal outcome:** (1) over-fill of resting orders: **cannot be tested**, every resting prediction is `unknown_tape`. The only over-fill seen is on 16 taker-vs-demo comparisons (n far too small to read).
(2) taker agreement high for 1 contract: 6 of 6 on RIDE taker, 0 of 1 on RIDE rest, 5 of 15 on MOMENTUM: **n = 22 in all, not told**. (3) "most taker predictions unknown_depth": **wrong**, `no_book` dominates (73-90% of orders)
and `unknown_depth` is under 1%. (4) resting mostly unknown_tape: **true, 100%.**
**The calibration cannot yet say how good the backfill is: 22 of 13,677 orders are decidable.** Two venues, one comparison (GG-2073) still applies to the few that are.

## 3. STRETCH: depth and book coverage per family (decisions with a sample within N s of the decision)
| family | decisions | book 60 s | book 300 s | book 1200 s | depth 300 s | depth 900 s | tape |
|---|---|---|---|---|---|---|---|
| moneyline | 478 | 11 | 56 (12%) | 422 (88%) | 0 | 1 | 0 |
| spread | 4691 | 130 | 903 (19%) | 3674 (78%) | 2 | 11 | 0 |
| team_total | 2641 | 106 | 667 (25%) | 2452 (93%) | 0 | 3 | 0 |
| total | 5867 | 147 | 752 (13%) | 3095 (53%) | 3 | 6 | 0 |
Reading: the binding limit is the **300 s book-freshness bound**, not depth (depth is almost never sampled, but a 1-contract decision does not need it). Tape is 0 on every family including moneyline: either those orders are
not on PRINT_SERIES tickers or not inside a 3 h pre-start window; not diagnosed here. **Proposal only, not applied:** (a) widen the book bound to 1200 s for the **cost** read only and report it as a separate column (a stale quote
drifts a tick, so it is an upper bound on cost accuracy, not a replacement); (b) raise the book archiver cadence on the game lines (request cost to be re-derived from the installed cron lines first); (c) the tape
capture's PRINT_SERIES must widen to open the resting side for spreads / totals (W164.5 section 4).

## Routing words
Which arms survive costs as takers: **UNKNOWN until the net key has run.** Nothing is claimed.
