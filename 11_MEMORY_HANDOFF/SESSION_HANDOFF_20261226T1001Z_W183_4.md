# Session Handoff — 2026-12-26T10:01Z

<!-- session-meta
task_id: W183.4
tier: STANDARD
timestamp: 2026-12-26T10:01:00Z
commit: bdcdf2c
one_line_summary: W183.4 not finished: 4,787 rows settled on box; result-to-lessons job built, not run, no real lesson and no cell moved yet
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1
gap_delta: shared-game rows settled 0 -> 4,787 (box_tasks result 20261226T082923Z_board_ledger_settle_read); P1 cells at a scored look unchanged
travelled: none yet - no real lesson written, so no cell, tree or sport decides differently; after results_back_run every cell reading the shared game can read price-error lessons by sport, market, band and price version
pattern_sweep: n/a (no defect on main fixed)
surface_delta: +1 cron registered paused, not installed (deploy/cron.results_back); +4 box keys
-->

## RESULT
**Not finished.** Box run 12-26 08:27Z (`20261226T082923Z_board_ledger_settle_read`): 9,726 logged, 4,787 settled, 2,616 sealed, 2,323 left (all not started; 0 started and unsettled). Settled / left / sealed: NBA 3,623 / 1,070 / 1,786; NFL 1,164 / 186 / 544; NHL 0 / 1,067 / 286.
Truth check: 50 public NHL total and moneyline settlements against api-web.nhle.com finals: 0 differ.
**Largest link by sport: TO RUN. Lessons from real rows: none. Cells moved: none. Before/after game: none.**
Detail: `12_EXPLORATORY/results_back_183/RESULT_W183_4.md`.

## METHODS
First pre-start row per ticker and price version; link ladder information, game, price, unexplained; clustered by game, shrunk to the level above (`SPEC.md`). Choice and fill read "not read". Checked: M9 (Mac measure not trusted for box), M10 (tests on made-up rows; goldens held), M12 (alarm when nothing is written).
LIBRARY: M10 - `weekly.run()` outputs are golden-pinned, so add readers in `main()`; `12_EXPLORATORY` scripts may not write files, so a writing job lives in `scripts/`.

## TO RUN
1. `results_back_run` (after merge, outside 16Z-04Z, not 07:05Z or 14:30Z): lessons, link table, `peak_mb`. Then `scripts/results_back.py --from-result <result.md>` and commit the two lessons files.
2. `results_back_install`: **needs Earl's approval by name**, after step 1 shows memory under 250 MB.

## OPEN FOR THE WINDOW
- Ten-lesson bar is unmet until step 1.
- Edited outside ownership: `tests/test_box_tasks.py` (two keys added to the writers allowlist).

## NOT VERIFIED
- Box memory and the job on real rows.
- NBA and NFL settlement against finals (NFL has no score source on the box).
- Weekly reader on the box's real report.
- PRE-EXISTING: both `tests/nfl_real_store` tests fail in prepush on this machine.
- Two test files did not collect on local Python (CI 3.11 covers them).
