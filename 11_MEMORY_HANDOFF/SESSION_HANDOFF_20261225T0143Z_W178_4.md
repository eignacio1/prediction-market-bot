# Session Handoff — 2026-12-25T01:43Z

<!-- session-meta
task_id: W178.4
tier: STANDARD
timestamp: 2026-12-25T01:43:00Z
commit: 42092a0
one_line_summary: W178.4 NBA season-shift join, lighter late pass, nightly Kalshi score built, OFF; Linux memory not verified
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF, PLUMBING
gap_measure: P1, R1
gap_delta: none (nothing installed or switched on; R1 and P1 unchanged)
pattern_sweep: scipy.stats import weight checked in the late pass path, fixed in board_draws/prop_shapes.py; 2026-27 ticker suffix read checked in the nightly score and replay
surface_delta: 0 running (+2 paused registry surfaces, 3 paused cron lines, none installed)
-->

## RESULT
- 12_EXPLORATORY/nba_season_shifts/RESULT_W178_4.md (ten-night replay, commit 1b703b8): 72 of 72 games scored, price difference 0.000000, settlement mismatches 0, night Brier difference 0.000005.
- With stand-in l25 plus who-plays, 219 of 471 lines move 2c or more; 10 change arm (1 for l25 on who-plays alone). Player props not replayed.
- Server engine against table engine, 100 games (parity.py): margin mean size 0.766 (passes under 1); total 1.92 lower.
- **Memory on Linux: not measured, for either job.** Mac: late pass about 99 MB before, about 83 expected; nightly imports 29.2 MB.
- Weights all 0, both switches off. prepush CLEAN.

## METHODS
M9 (one step per process, peak printed, streamed reads), M10 (off byte-identical, by test), M12 (inputs stamped, missing named). Failure modes checked: Mac trusted for the box (not claimed), a game absent with no line, a provider error read as no effect, a game written twice.
LIBRARY: M9 - ticker numbering differs by season (2025-26 suffix N pays at N+1; 2026-27 at N); check it before replaying old quotes through a live parser.

## TO RUN
1. board_nba_late_reprice_run (after merge): late pass peak_mb.
2. PM_NBA_WHO_PLAYS=on in box .env after checking box file age and injury cache; read a row for who_out.
3. engine_vs_kalshi_nightly_run: nightly peak_mb and line.
4. With approval by name, only if under 90 MB: nba_late_reprice_install, engine_vs_kalshi_nightly_install, then each _install_readback.
5. After 178.1-.3 land and weights are fitted: PM_NBA_SEASON_SHIFTS=on.
If over 90 MB: pieces run at 07:05Z / 14:30Z only; the late pass waits.

## OPEN FOR THE WINDOW
- Which residual column to fit weights on (margins differ 1.88 points; morning has no who-plays).
- The 1.9-point total gap between server and table engines.
- PREREG_DRAFT_SEASON_SHIFTS_1.md needs the operator's ruling before it is registered.
- ADR-0077 is RED on doctrine freshness (20 days); not touched.

## NOT VERIFIED
Box and Linux memory; installers on a real crontab; real providers and nonzero weights; board_draws_produce against the nightly's closed forms; a real changing injury report.
Skipped or failing on this Mac: test_generate_project_state project route (PRE-EXISTING), test_prepush_selects_data_tests leftover-marker (PRE-EXISTING, no tomllib on 3.9), two ENV-SKIP collections; prepush cut 83 tests of modules that read a changed file.
