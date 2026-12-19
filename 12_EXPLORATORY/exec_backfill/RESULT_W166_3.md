# RESULT W166.3: execution backfill run and arm-cost table (PARTIAL: keys not run)

**Last reviewed:** 2026-12-19. **Label on every number from these keys: BACKFILL, never live execution evidence (GG-527).**

## Status
- **Steps 1-3 NOT DONE. No calibration number and no net number exists in this file.** `exec_backfill_calibrate_read` and `exec_backfill_net_read` are defined only on PR #827's branch (open, CI pending at 06:50Z 12-19);
  `origin/main`'s `scripts/box_tasks.py` has neither key, so a request committed to main now would be rejected by the allowlist, and the box runs main's code. Merging #827 is not this block's call.
  **TO RUN after #827 merges and deploys:** one request per push, outside 16Z-04Z: `exec_backfill_calibrate_read`, then `exec_backfill_net_read`. Sealed populations: record the printed sha256 here, never the file.
- **Step 4 DONE (default OFF).** `src/prediction_market_bot/decision_trees/arm_costs/` (config `arm_cost_table.json` + loader). Rows are keyed (router tree, family) and each needs `taker_cost_cents`,
  `taker_fill_share`, `n_games` and an `evidence_id`; a row without one is refused at load. **The shipped table has 0 rows**: nothing was measured, so nothing is entered.
  Router: `PM_ARM_COST_TABLE` (classified in `running_inventory.py`) attaches the row to `Route.arm_cost` and nothing else. It does not change tree, side, reasons or size; whether a measured cost should
  ever change an arm is a pre-registered question for the window, not decided here.
- **Golden test** `tests/test_w166_3_arm_costs.py`: 1,200 routes (86 not NO_BET) across 5 sports x 4 bands, hashed from the router **before** the edit; switch absent = same sha256; switch on with the empty table = same sha256;
  switch on with a test row changes only `arm_cost`.
- Step 5 PREREG power numbers: **not updated** (they need the calibrated rates). Stretch (depth coverage): the `coverage` block of the calibrate key answers it; not read.

## Routing words
Which arms survive costs as takers / only as resting / route to ride or no bet: **UNKNOWN until the net key runs.** Nothing is claimed.
