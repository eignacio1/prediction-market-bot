# Session Handoff — 2026-12-24T16:22Z

<!-- session-meta
task_id: W177.1
tier: STANDARD
timestamp: 2026-12-24T16:22:00Z
commit: see PR head
one_line_summary: W177.1: NBA who-plays built OFF; recovers 83% spread, 88% team-total of the study gain on 2025-26
gg_touched: GG-2172 (updated, open), GG-2174 (reports half closed), GG-2180, GG-2181 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4, D5(b)
gap_delta: none running (switch off); offline spread Brier -0.0067 against v4 alone (reproduce.json)
pattern_sweep: traded-player roster defect fixed in both places of the new path (box_sources, five_games); live props forecaster registered as GG-2181, not fixed
surface_delta: +2 registry entries (cron.nba_late_reprice, paused); 0 running
-->

## RESULT
Full: `12_EXPLORATORY/nba_who_plays/RESULT_W177_1.md`; table: `FIVE_GAMES.md`.
- 2025-26, 1,130 games, pre-season coefficients: spread gain recovered 83%, team total 88%. Against v4 alone: spread -0.0067, team total
  -0.0025. Total flat. Pass rule passed.
- Rated share of rotation minutes 0.904.
- About 0.0009 of the study's 0.0094 spread gain was look-ahead (GG-2180).
- Late pass memory (Mac): pricing 46 MB; challenger step about 84 plus parent 15, so **about 99 MB, over the 90 MB bar**.
- Edited outside my files: `board_draws_nba.py`, `board_draws_produce.py` (3 lines), running_inventory, box_tasks, RUNTIME_REGISTRY.

## METHODS
M10 reproduce before extending; M2 minutes with status probabilities; M12 stale box or no report gives no factors; M9 one game, no rebuild,
peak measured. Failure modes checked: look-ahead in the study's table, double counting with matchup shifts, traded players.
LIBRARY: M10 - check which players a study's as-of table contained; a missing row filled with zero is look-ahead.

## TO RUN
1. Box readback: props box file under 14 days old, injury reports cached today.
2. `PM_NBA_WHO_PLAYS=on` in the box `.env`; after the next 07:05Z or 14:30Z run read a row for `who_out`.
3. `board_nba_late_reprice_run`: status per game and memory.
4. Install `deploy/cron.nba_late_reprice` only with the operator's approval by name.

## OPEN FOR THE WINDOW
- Switch decision (steps 2 and 4 above).

## NOT VERIFIED
Nothing on the box. Linux memory. Producer memory with the switch on. Late pass against a real changed report. Teammate point gains with
several outs (Edwards 22.8 to 32.9) against results. Live v3 (EXP-044c) untouched.
Two prepush tests fail here and also on a clean copy of origin/main (pre-existing, not from this block):
`test_generate_project_state::test_project_served_with_back_link_and_cached` and
`test_prepush_selects_data_tests::test_a_broken_data_file_or_a_leftover_marker_is_refused`.
