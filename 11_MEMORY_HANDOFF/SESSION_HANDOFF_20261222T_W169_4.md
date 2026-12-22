# Session Handoff — 2026-12-22 (W169.4)

<!-- session-meta
task_id: W169.4
tier: STANDARD
timestamp: 2026-12-22T17:09:38Z
commit: 9642b58
one_line_summary: W169.4: engine-vs-market gap is a challenger tree split; 0 routes change today; runs added for every tip band
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b), D6
gap_delta: D5(b) +1 applied split written (changes 0 routes today); D6 none (12_EXPLORATORY/engine_split/RESULT_W169_4.md)
pattern_sweep: lower-case sport into the upper-case leaf map (board rows read leaf_not_in_map); fixed in situation_from_row; read decision_trees/shadow_route.py and scripts/run_ride_board.py, not changed
surface_delta: +2 (cron 07:05Z and 14:30Z run_board_engines.py, registered paused)
-->

## RESULT
Routes changed: 0 in all five families (RESULT_W169_4.md; 13,203 rows). Serving net 0, challenger net 0 (both place no bets). One split
kept: NHL team total T3, engine 2-5c below market, RIDE, held out +0.092/contract on 10 games; no team-total leaf exists, so it cannot
act. NHL arm nets per leaf are in the result file (descriptive). Also built: `--part-slate` with 07:05Z and 14:30Z runs, and
`PM_NFL_AVAILABILITY` (off).

Schedule: 07:05Z covers tips ~11:15-15:05Z (T2) and 19:15Z on (T1); 14:30Z covers ~18:50-22:30Z (T2); 22:31-22:59Z has no T2 price.
Memory: largest measured produce step 166 MB; hour-14Z minimum free 338 MB (box result 20261222T045740Z_mem_sample_read), leaving
172 MB. Added runs start after 07:00Z, outside the evening gate.

## METHODS
The router's own per-leaf rule (fit on earliest 70% of games, >=60 rows and >=20 games; >=10 held-out games, net after fee > 0). The
block named no METHODS line and the library was not loaded. Selection: 61 cells, 3 fitted, no multiplicity correction, so the kept split needs forward rows.

## TO RUN
1. `board_engines_install` (install: needs the operator's approval by name) picks up the three cron lines.

## OPEN FOR THE WINDOW
- Whether to add a team-total leaf; serving-route switch stays the operator's call.
- NFL inactives are mostly captured after kickoff (2026-12-20: all rows 23:59Z), so the switch needs earlier capture and a near-kickoff pass.

## NOT VERIFIED
NFL/NBA produce memory on the box; the new runs on the box; whether settle dedupes repeated ticker x band rows with three runs a day;
T1/T2 replay uses mid and tip-1h engine probability (mild look-ahead); paper costs, not fills.
