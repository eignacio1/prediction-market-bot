# Session Handoff — 2026-12-28T11:04Z (W184.4)

<!-- session-meta
task_id: W184.4
tier: STANDARD
timestamp: 2026-12-28T11:04:00Z
commit: 07e47565
one_line_summary: W184.4 NBA shot volume reaches the shared game, passed but OFF: player points miss 47.20 to 40.81 (PM_NBA_TRIES)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1
gap_delta: none running (switch OFF); offline shared-game points miss 47.20 -> 40.81 (RESULT_W184_4.md)
travelled: no live cell, tree or order decides differently. With PM_NBA_TRIES set: 13 NBA player cells T1-T3 and every NBA parlay leg. Next: football targets and hockey shots can use the tries/makes split (shot_volume.py); not built.
pattern_sweep: exploratory scripts writing outside the fence: 6 files in per_minute_184 fixed; test_exploratory_isolation covers the rest
surface_delta: 0
-->

## 1. RESULT
**Passed, OFF, so not finished.** 2024-25 and 2025-26, 30,314 rows, both following the game (`per_minute_184/JOINT_CHECK.json`): points 47.20 to 40.81, rebounds 7.01 to 6.76, assists 4.01 to 3.87, threes 1.87 to 1.85. **Most is the v2 price reaching the board** (v2 alone 41.01). Form plus opponent add -0.24 [-0.33, -0.16] on points only. Kalshi distance 0.0888 to 0.0884. WAS at TOR: parlay 13.38% to 14.70% (`ONE_GAME.txt`; margin and total are stand-ins).

## 2. METHODS
M2: shrunk opportunity rate, weights fit 2021-24, judged once, clustered by game. Checked: look-ahead, double counting (absences, pace, opponent overlap), level shift, real versus expected minutes.
LIBRARY: M2 - run the level shift beside every form term; compare on the reader's own path, not the bare mean.

## 3. TO RUN
No box key and no install. Set `PM_NBA_TRIES=1` for `run_board_engines` and `run_nba_engine_props_shadow`, then read one row's `nba_tries` stamp.

## 4. OPEN FOR THE WINDOW
- Switching it on moves every NBA player price.
- GG-2203 stays open until the switch is on.
- Edited outside the owned list: `running_inventory.py`, `job_memory_fit.py`, asset registry and board, connection map. `logging_switches.py` not edited.

## 5. NOT VERIFIED
- Full `nba()` path not run on real data (no current team store); box memory not measured.
- Live opponent position comes from the athlete record, the fit used the box.
- `test_land_wave::test_push_path_opens_a_draft_pr_with_every_fail_line` fails here and on main.
- `test_w179_2_nba_prop_filters.py` not collected on this Python; 71 tests of modules reading a changed file were cut by prepush.
