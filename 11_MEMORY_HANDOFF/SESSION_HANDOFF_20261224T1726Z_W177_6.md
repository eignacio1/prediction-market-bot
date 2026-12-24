# Session Handoff — 2026-12-24T17:26Z

<!-- session-meta
task_id: W177.6
tier: STANDARD
timestamp: 2026-12-24T17:26:00Z
commit: d3e1eb4
one_line_summary: W177.6 shot matchup: points and threes do not move (fitted weight 0); rebounds gain 0.2%; switch ships OFF
gg_touched: GG-2176
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: +1 NBA seat row B15 at stage "interpreted" (02_ARCHITECTURE_DESIGN/SEATS/nba.toml); applied count unchanged
pattern_sweep: n/a (no defect on main fixed; the study injury-parser fault is registered as GG-2176, not swept)
surface_delta: 0 (one default-OFF switch and one committed table; no cron, service or workflow)
-->

## RESULT
Source: `12_EXPLORATORY/nba_shot_matchup/RESULT_W177_6.md`, `judge.json`, `question.json`.
- **Earl's question:** ranked, but on mid-range shooting overall. The league took 71 such shots in four seasons; 57 of 82 players took none. Durant .568 (.557-.579; 65% own mid-range, 5% type, 30% own partial-situation), Gilgeous-Alexander .552, Booker .552. Ranges mostly reflect the prior strength.
- **Primary, points squared error, 2025-26, 16,762 player-games:** today 50.259, box version 50.259, full locations 50.259. Fitted weight 0. NOT SUPPORTED, H-DEPTH-SHOT-1 parked.
- Threes: 1.983 both. Forced on, box threes are worse (+0.0014 [+0.0002, +0.0027]).
- Rebounds: 7.227 to 7.214 box (-0.013 [-0.021, -0.005]), 7.202 full locations.
- Table: 153 KB, 0.86 MB loaded, 582 players, 30 defences.

## METHODS
M2 shrinkage (player, diet type x position, league), strengths fit 2022-23..2024-25; M10 unseen 2025-26; M1 squared error and line calibration; M4 one primary; game-clustered intervals. Checked: leakage (pre-tip injury report only), baseline matching what the box prices, unmatched names.
LIBRARY: M10 - check the baseline's mean against actuals before reading a difference; a wrong Out list voided the first score.

## TO RUN
Nothing. No install is asked for.

## OPEN FOR THE WINDOW
- Recommendation: leave the switch OFF. On, it moves rebounds only (shadow props, combo pricer, board rosters; not the demo order stream).
- 177.1 calls `team_means`: signature and return shape unchanged.
- H-DEPTH-SHOT-1 line and GRANULARITY_INDEX entry added.

## NOT VERIFIED
- Nothing run on the box. No market prices, no net after costs. Line calibration used negative binomial, not engine draws.
- Rest and expected-close situations not built; "zone-like" and player type are proxies.
- Prepush: 113 tests of modules reading a changed file were cut; `test_silent_arms_coverage.py` cannot collect on this Python.
- PRE-EXISTING on origin/main: `test_generate_project_state.py::TestProjectRoute::test_project_served_with_back_link_and_cached`, `test_prepush_selects_data_tests.py::test_a_broken_data_file_or_a_leftover_marker_is_refused`.
