# SESSION HANDOFF: W185.1, 2026-12-30T03:35Z

<!-- session-meta
task_id: W185.1
tier: STANDARD
timestamp: 2026-12-30T03:35:00Z
commit: e439e6d0
one_line_summary: W185.1: forward record for the resting NO on NBA points and threes built, OFF; rehearsal matches 124 of 124
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none (no order, no live row yet)
travelled: nba_player_points and nba_player_threes T2 would go from no bet to a resting NO (judged), rebounds and assists T2 logged; switch OFF today. Scorer's fill and settle code is sport-free; box check is NBA only. Nothing reads fills.jsonl yet.
pattern_sweep: n/a (no defect on main fixed)
surface_delta: +1 paused (cron scripts/resting_forward.py, registered, not installed)
-->

## RESULT
- Rehearsal, 2026-03-29, live code: 124 declared, 124 scored, 0 differ from replay; judged 69 orders, 57 filled, +$3.11 both (seen night, illustration only).
- Scorer peak 51 MB on a Mac (bar 100).
- Judged number: 92 game nights, about 2027-04-08 if started January 1. Power 80% at +1.88c, 41% at half.
- Night risk: cap 91 contracts, about $44 at risk, worst 1% $28.02.
- Source: `12_EXPLORATORY/resting_forward_185/RESULT_W185_1.md`; pre-registration `05_RESEARCH_EXPERIMENTS/EXP_NBAREST_001.md`.

## METHODS
Orders declared before the game from the quote read; scored next morning on trade prints strictly through the price; per order sent, clustered by night. Fills on touch rejected (optimistic).
LIBRARY: nothing new

## TO RUN
1. Add `PM_RESTING_ARM=on` to `deploy/demo_fill.env` (logs only).
2. `resting_forward_install` (needs the operator's approval by name), then `resting_forward_readback`.
3. After the first game day with rows: `resting_forward_run`, `resting_forward_read`.

## OPEN FOR THE WINDOW
- Every night the switch is late pushes judged nights into the playoffs.
- `logging_switches.py` was edited; it was not in my ownership list.

## NOT VERIFIED
- **prepush was not CLEAN.** Its guards passed; its test step timed out at 1200 s (Mac load ~300). After merging main I ran only the tests tied to changed files (124 run, 1 failure fixed: `test_box_tasks` writer list).
- Installer not run, scorer never run on the server, no live row.
- No queue or depth data. A stale box store can change strike choice. Rehearsal cannot exercise strike choice (one strike per player-stat).
