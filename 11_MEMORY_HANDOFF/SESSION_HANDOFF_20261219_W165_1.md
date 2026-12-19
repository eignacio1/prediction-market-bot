<!-- session-meta
task_id: W165.1
tier: STANDARD
timestamp: 2026-12-19T06:05:00Z
commit: TBD
one_line_summary: W165.1: PRs #815 #820 #821 #822 #823 conflict-free and CI causes fixed, prepush CLEAN on each; integrated tree passes the full suite
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (nothing runs on the box until these are on main)
gap_delta: none
pattern_sweep: flat module names reused across exploratory dirs (ppl, engine, shape, score, collect, base_run: props_parlays, props_collect, nfl_props_shape, nhl_props_shape); only test_w162_2 and test_w164_3 import them by flat name today
surface_delta: 0
-->

# W165.1 handoff: land five unmerged PRs

**Status: all five are pushed, each "ready" on its PR, and each reads mergeable (820 had CI still running at close). Merge order: #815, #823, #820, #822, #821.** Nothing was skipped; the skip count is unchanged (CI counted 18 vs the ceiling of 21 on #821 / #822).

## Per PR: cause and fix
| PR | Problem | Cause | Fix |
|---|---|---|---|
| #815 (163.3) | conflict | Last-reviewed lines in PLAN / TODO_NEXT / MEMORY_BANK and DECISION_LOG rows | both sides kept. The window had already pushed merges and a skip-ceiling fix to this branch, so my first push was rejected; I merged its branch in, then main, one push. |
| #823 (164.4) | conflict | same three nav files | both sides kept. |
| #820 (164.2) | conflict **and a CI failure the PR did not show yet** | same nav files + DECISION_LOG; and `PM_BOARD_PLAYER_RUNGS` was never classified, so `test_running_inventory::test_every_pm_key_in_code_is_classified` fails on its CI. `prepush_check` does not run that test. | both sides kept; classified the key in `scripts/running_inventory.py` (logging_key, switch, default OFF). Second push on this PR for that. |
| #822 (164.3) | CI: 7 failed | (a) `PM_BIG_LOCK` / `PM_BIG_LOCK_PATH` unclassified (W163.4; main fixed it in cf690b4). (b) 5 `test_w164_3_props_collect` tests: `batch_candles() got an unexpected keyword argument 'settled_ts'`. `test_w162_2_props_parlays` caches `props_parlays/ppl.py` as `sys.modules['ppl']`, so the collector's own `import ppl` got the wrong module. Reproduced locally in that file order. | (a) arrives with the main merge. (b) the test imports the collector's flat-named modules in isolation and restores `sys.modules`; passes in both orders. Merge also hit DECISION_LOG + GOVERNANCE_GAP_LOG (GG-2156 vs main's GG-2090 update line: both kept) + the generated arm index (regenerated, `--check` OK). |
| #821 (164.5) | CI: 1 failed | `PM_BIG_LOCK` / `PM_BIG_LOCK_PATH` unclassified, the same main fix. Not this PR's code. | main merge. |

## Box keys the window should run, after the PRs are on main and deployed
- Backfill (#821): `exec_backfill_calibrate_read` first (its handoff: paste the table into RESULT section 2; watch the resting-order over-fill share), then `exec_backfill_net_read`. Order is from #821's own handoff; I did not verify that the net read depends on the calibrate output.
- Props (#822), per its handoff: after 07Z request `props_collect_nfl_2025` (starts a 250M detached unit; re-running the key reads status). When status says `done`, run `props_score_nfl` once and paste `recount_162_2_population` into GG-2156. `props_collect_nba_2025_26` is #822's stretch key, unverified, collect only.
- #815: `demo_cross_read`, after 04Z. #823 adds no key (report only).

## Stretch: the five merged together on current main
- `box_tasks.py` merges with no conflict (#821 and #822 add their keys in different places); all keys are present and the file parses.
- The only cross-PR break was the `PM_BOARD_PLAYER_RUNGS` one above. It was a #820 gap that was not hidden by another PR; it is fixed.
- `prepush_check` CLEAN on the merged tree (1296 passed). Full `tests/` on the merged tree: 8777 passed, 47 skipped, 0 failed; two files cannot be collected on this Mac's Python (`tomllib`, test_silent_arms_coverage and test_w143_5_disk_rate; CI 3.11 covers them). The 47 skips are this machine's missing data / env, not new skips.

## Open for the window
- `prepush_check` does not run `test_running_inventory` or the full-suite file orders, which is how #820's classification gap and #822's `ppl` collision got through. Adding `test_running_inventory.py` to `INVARIANT_TESTS` is a one-line fix; I did not change `prepush_check.py` (outside this block's ownership).
- Flat module names (`ppl`, `engine`, `shape`, `score`, `collect`) exist in four exploratory dirs. Any new test that imports one by flat name can collide the same way; 165.5 (`prop_shapes.py`) and any future props test should import in isolation as `test_w164_3_props_collect.py` now does.
- Nav files conflict on every PR because each one adds a Last-reviewed line at the same spot. Resolved by keeping both; the ordering inside those blocks is not chronological.
