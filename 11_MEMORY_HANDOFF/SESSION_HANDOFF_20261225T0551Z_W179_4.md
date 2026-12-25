# Session Handoff — 2026-12-25T05:51Z

<!-- session-meta
task_id: W179.4
tier: STANDARD
timestamp: 2026-12-25T05:51:07Z
commit: 12c0ab9
one_line_summary: W179.4: NFL playoff games now price; low-total shape fails and a fix is built OFF; Week 18 hooks wired OFF
gg_touched: GG-2184, GG-2185
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: none (nothing switched on; NFL playoff games 0 -> 13 of 13 of the 2025 season price in a test, tests/test_w179_4_playoffs.py)
pattern_sweep: grep for REG-only game filters in src/ scripts/ -> own files fixed; the rest listed in GG-2184
surface_delta: 0
-->

## RESULT
- Playoffs would have raised nfl_game_not_in_schedule (schedule ended at Week 18). Fixed; all 13 games of the 2025 playoffs price end to end (tests/test_w179_4_playoffs.py).
- Shape, 2,869 games (SHAPE.md): overall, big favourite, backup QB, wind hold. Total under 40 FAILS: D 1.35, Holm p 0.010, 287 games.
- Fix shape_v4 (OFF): total sd x1.16. Held-out total RPS 7.574 -> 7.543, better in 7 of 11 seasons (S2_FIT.md). Small gain.
- Undeclared but larger: v3 margin 3 is 9.5% vs 14.8% seen (GG-2185); total D 1.15 over all games.
- Week 18 hooks behind PM_NFL_SEASON_STAKES (OFF), identical when off.
All in 12_EXPLORATORY/nfl_price_179/RESULT_W179_4.md.

## METHODS
M1 whole-distribution scoring, M6 one set of weights, M4 four situations declared before scoring, Holm; leave one season out. Checked: seal 2026-11-01, backup flag uses earlier games only. 2013-2025 are in-sample for the simulator; wind is game-time, not forecast.
LIBRARY: M1 - a distribution can pass a dispersion test and still miss single integers badly (margin 3); score key values beside the width.

## TO RUN
No box keys, no installs.
- Tue 12-29: 12_EXPLORATORY/nfl_price_179/monday_table.sh 2026-12-29
- Tue 01-05: same with 2027-01-05, then decide PM_NFL_SEASON_STAKES for Week 18 (01-10)
- Mon 01-11, then 01-18, 01-25, 02-01: scripts/nfl_build_snapshots.py --schedule-only <nflverse games file>, commit, check the new round prices

## OPEN FOR THE WINDOW
- GG-2184: player rates and matchup terms skip playoff games; settle before 01-16.
- GG-2185: do not price alternate spreads near 3, 6, 10 from v3 until corrected.
- Combo ledger will now hold playoff rows: does EXP-NFLCOMBO-001 exclude them?
- tests/ledger_read_param_baseline.txt: one stale line removed (outside my files).

## NOT VERIFIED
Nothing ran on the box. Last-quarter rows and playoff tickers not exercised. Playoff props tested on synthetic ladders only. monday_table.sh: fetch ran, the tables.py step did not (it rewrites stakes_2026.json).
PRE-EXISTING: tests/test_generate_project_state.py::TestProjectRoute::test_project_served_with_back_link_and_cached also fails on origin/main.
