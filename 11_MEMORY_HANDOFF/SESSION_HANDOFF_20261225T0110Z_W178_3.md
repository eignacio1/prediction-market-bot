# Session Handoff — 2026-12-25T01:10Z — W178.3 player value

<!-- session-meta
task_id: W178.3
tier: STANDARD
timestamp: 2026-12-25T01:10:00Z
commit: 4e5bf2c
one_line_summary: W178.3: player value x absence FAILS the pass rule (+0.24 [-0.31,+0.79]); roster rule built, OFF
gg_touched: GG-2180, GG-2181 (both stay OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: none (value shift not applied; 12_EXPLORATORY/nba_player_value/results.json)
pattern_sweep: GG-2181: wrapped the five forecasters in run_nba_engine_props_shadow.py; scripts/nba_combo_shadow.py:163 and board_draws/box_sources.py:207 build the same roster and are NOT wrapped. No-tomllib test fixed (tests/test_prepush_selects_data_tests.py).
surface_delta: 0
-->

## RESULT
Full: `12_EXPLORATORY/nba_player_value/RESULT_W178_3.md`.
- **Pass rule: FAILS.** Margin squared error, 2022-23 to 2024-25, 3,642 games: +0.236 [-0.314, +0.785]; below zero in 1 of 3 seasons. Too small to see either way (`results.json`).
- **Top-40 player out (910 games):** -0.56 [-2.40, +1.23]; RMSE 13.614 to 13.594.
- **Total: much worse** (+6.06), my design flaw (no intercept, uncentred regressor). Values file carries total weights of zero.
- **Roster rule:** removes **0 rows** from the 12-22, 12-23, 12-25 slates; changes 104 / 1142 / 162 probabilities through teammates (`roster_count.json`).

## METHODS
Regularised plus-minus from stints blended with a box value, shrunk by minutes, as of each game date; leave one season out; date-clustered bootstrap (4,000 draws). SPEC committed (347c9ce) before data. Checked: M10 (177.1 reproduced: -0.0071 on 1,213 games against -0.0067 on 1,130), M12 (rating date before game date), M2 (shrinkage; ridge 8000 sits at the grid's top edge).
LIBRARY: M10 - a summed-minutes regressor fitted without an intercept soaks up each season's bias in eng_total; centre it or fit one.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- 178.4 must pass `inputs["who_out"]` to `player_value.shift`, or it returns zero. `compose()` already exposes the names.
- Joined fit: use `shift.csv.gz` (all 4,855 games). This block alone does not pass.
- `PM_NBA_ROSTER_MOVED` changes EXP-047 probabilities (frozen model hash unchanged) that `run_props_arm_orders.py` reads for demo orders: turning it on is the operator's dated call. It also hides a player back after 10+ missed games until they play once.
- Outside my ownership, own rows only: `logging_switches.py`, `running_inventory.py`, `test_w142_2_nba_pam_inputs.py`, `test_prepush_selects_data_tests.py`.

## NOT VERIFIED
Nothing ran on the box beyond read-only copies. `shift()` not run inside 178.4's inputs. Ridge above 8000 untried. The 177.1 game-count difference not investigated. Prepush: CLEAN, with `test_silent_arms_coverage.py` ENV-SKIP (Python 3.9) and pytest's "1 error" line from it.
