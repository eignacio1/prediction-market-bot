# Session Handoff — 2026-12-23T21:33Z

<!-- session-meta
task_id: W175.2
tier: STANDARD
timestamp: 2026-12-23T21:33:43Z
commit: 0e78b8c
one_line_summary: W175.2 NHL player price within 1.5c (goals +0.08c, points -1.05c), combo guard, 9 cells registered, switch still off
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, B4
gap_delta: registered cells 171 -> 180 (MARKET_TYPE_REGISTRY, this branch); B1 and B4 logging cells unchanged until the window applies the patch
pattern_sweep: fenced writes in 12_EXPLORATORY/nhl_props_live/ (all four scripts plus e2e.py, tests/test_exploratory_isolation.py); combo guard sits in price.py, the one place joints and combos are priced
surface_delta: 0
-->

## RESULT
- Our price minus mid, 116 finished games 10-15 to 10-31: goals -0.81c -> +0.08c, points -2.83c -> -1.05c (bar 1.5c). Source: `12_EXPLORATORY/nhl_props_live/RESULT_W175_2.md`, `out/gap.json`.
- By cause: overtime +0.29c goals / +0.55c points; who is listed about +0.6c / +1.2c; ice time and league rate small.
- Ten October games, switch on: goals 407 of 420 tickers, points 456 of 462; off: 0. 882 rows, 0 errors. Producer peak 159 -> 268 MB (Mac). Source: `out/e2e.json`.
- Late scratches 6.2% of listed (was 15.3%). No NHL player combo can be priced. Assists unmeasured.

## METHODS
M2 (lineup, overtime), M1 (held-out calibration on 2025-26), M6 (combo refusal), M14 (ticker names). Parameters fitted on earlier seasons only. Checked: constant offset from a missing period; tuning on the judged games; name collisions (two AJOHANSSON in Detroit).
LIBRARY: M2 - "dressed in the team's latest game" lists far better than "3 of the last 10"; stale listing dilutes every player's price.

## TO RUN
No box keys. Switch-on order, window's call:
1. Merge. Nothing changes while the switch is unset.
2. Check box memory (gate 280 MB free; missed this week).
3. Apply `12_EXPLORATORY/nhl_props_live/promote_nhl_player_cells.patch`.
4. Set `PM_NHL_PLAYER_DRAWS=1` for the board-draws producer only, before 12-27.
5. After the first slate read: player rows by stat, `player_not_in_draws` / `no_quote` counts, producer peak memory, no NHL player combo row.

## OPEN FOR THE WINDOW
- Pre-registration draft `PREREG_DRAFT_NHL_PLAYERS_1.md` (H-NHL-PLAYER-1): commit it frozen before the first row. Its look sizes are assumed; recompute from counts.
- CLAUDE.md Right-now registry block reads 171; regenerate (180).
- 175.1 also edits the registry. If it adds cells or shadow cells, the patch's counts 85 / 24 need adjusting.
- Jersey number in the player key would recover the Johanssons; the key is shared with `legs.py`, not changed.

## NOT VERIFIED
- Box memory, box paths, live store freshness with the switch on; market anchor path (run used `--no-anchor`); assists gap; points after October; remaining -1.05c cause.
- The lineup cause was found on the October games, so that step's October number is not untouched.
- Full suite ran once before the last fixes: 9311 passed, 7 failed (mine fixed; `test_generate_project_state` socket timeout not rechecked); two files do not collect on Python 3.9 (`test_silent_arms_coverage`, `test_w143_5_disk_rate`).
- Prepush: CLEAN; `test_prepush_selects_data_tests` PRE-EXISTING on origin/main; 38 matching test files not run, CI runs them.
