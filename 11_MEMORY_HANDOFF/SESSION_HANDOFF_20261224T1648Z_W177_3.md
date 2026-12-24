# Session Handoff — 2026-12-24T16:48Z

<!-- session-meta
task_id: W177.3
tier: STANDARD
timestamp: 2026-12-24T16:48:00Z
commit: c8d55a9
one_line_summary: W177.3: no exit rule beat betting less (550 NBA games); HOLD per kind; exit manager built OFF, close_position added.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1-E3 / RUNNING R1 (EL-02)
gap_delta: none (one component built OFF, not running)
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0 running; +1 paused registry row (cron line exit_manager, not installed)
-->

## RESULT
HOLD for every kind of bet. Chosen rule map against "hold, but bet less", judge half: +0.8c per $1, 90% [-1.7, +2.9]
(12_EXPLORATORY/exit_rules/results.json, 550 games, 275 judged). Favourite: the first-half pick (half time -15c) judged 1.5c worse than betting less.
Underdog: nothing beat holding on the first half. Longshot: stop-half +6.8c [-8.7, +20.7], 75 bets. Table: RESULT_W177_3.md.
Shipped OFF: reason-is-dead pull, scripts/run_exit_manager.py, KalshiClient.close_position (v2, reduce_only, immediate-or-cancel). 14 tests.
Netting (docs, no order): opposite sides of one market net; only the net position settles.

## METHODS
M5 replay of fixed rules on one minute path; M3 next-minute bid and the higher fee; M8 worst 1-in-100 night of 15 bets; split by date.
Checked: unhittable quotes, chosen-half luck, a worst night that improves only from smaller exposure, fair-market cost.
LIBRARY: M8 - judge any risk-cutting rule against a smaller stake with the same worst night; rules that looked protective lost to it.

## TO RUN
Nothing now. Key exit_manager_log_read is for after an install.

## OPEN FOR THE WINDOW
- Before log: write an install task for deploy/cron.exit_manager; Earl approves it by name; box memory green; name PM_EXIT_STREAMS.
- Before on: a week of log rows; one demo buy-and-close (proves v2 netting and when cash returns); 177.1's who_out rows need team.
- H-DESK-EXIT line updated for NBA winners only.

## NOT VERIFIED
No order sent, nothing run on the box. Demo depth and fills unknown. Half-time rules cannot act in the manager (no clock). A part-filled close leaves the rest held. Decision log is never trimmed. Props and the NFL leaf untested.
A 342-game smoke run showed judge-half numbers before the full run; SPEC (845b2b6) unchanged after.
Prepush CLEAN (at load 24; a run at load 60 overran its 20-minute limit). ENV-SKIP: test_silent_arms_coverage, test_w143_5_disk_rate (no tomllib). PRE-EXISTING: test_generate_project_state::test_project_served_with_back_link_and_cached, test_prepush_selects_data_tests::test_a_broken_data_file_or_a_leftover_marker_is_refused. 75 reader tests cut by prepush's cap, not run.
