<!-- session-meta
task_id: W133.1
tier: STANDARD
timestamp: 2026-11-29T06:10:00Z
commit: 6cfdaf8
one_line_summary: W133.1 box red: deploy-gap reader fixed, 4 memory hogs bounded, box NOT GREEN (no installs filed), GG-2014 open.
gg_touched: GG-2017, GG-2014
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: D6 17/129 wired (d6_read 2026-11-29); P1 25/49; MemAvailable low 137 MB -> 307 MB (box_memory_read, ssh sample 05:47Z)
pattern_sweep: whole-file reads of 100+ MB jsonl logs: arm_orders _placed, dashboard, nhl_shadow_settle, exposure_gate.shadow_state fixed (#621,#625,#626); remaining ride_orders, state_of_the_bot, demo_cancel_sweeper ranked in GG-2014
surface_delta: 0
-->

# SESSION HANDOFF — W133.1 BOX RED ALERT (Sonnet 5.5) — 2026-11-29T06:10Z

Purpose measure: PLUMBING (Hard Rule 14). Result: **NOT GREEN. No install filed.**

## Deploy fix + proof
- Cause: `deploy_truth head_lag` ignored cron-only code, so a merged fix (#617) read as "nothing a service uses differs". The box was pulling all along. GG-2017 (RESOLVED), #621 (head_lag counts every changed file outside docs-only roots; test pins the list to `vps_deploy.sh`).
- Proof: `20261129T0524Z_deploy_truth_read`: box HEAD bca1ae33 = origin/main; t4-mlb and web-dashboard run box HEAD code.

## Memory before/after (stems)
- Before: 01:24Z MemAvailable 137 MB; 34-35 OOM kills/24h (`20261129T0003Z`, `T0017Z_box_memory_read`).
- After: 01:52Z 534 MB idle; 02:17Z 342 MB (NHL T3 run); 05:22Z low 218 MB (nba_player_points T3, 211 MB, process may predate #626); 05:37-05:47Z low 307 MB over a 10-min ssh `ps` sample including an nba_player_points T3 run (209 MB). `20261129T0524Z_box_memory_read`: 568 MB available.
- Fixes (measured): #621 arm_orders `_placed` bounded by day/event; #625 dashboard peak 348 -> 118.6 MB; #626 `nhl_shadow_settle` (451 MB peak) and `exposure_gate.shadow_state` (read the 114/190 MB logs whole) streamed, identical output, tests added. #616/#617 earlier.
- OOM kills: last listed 2026-11-28T23:42:45; none since. Last memory fix deployed #626 (~05:2xZ), so under 1 h of exposure since it. Not a pass.
- NOT verified: a full-slate peak; NHL staked T3 (673 MB before #621/#626) was not re-measured after the fixes.

## GREEN? No
SURFACE BUDGET RED (`20261129T0548Z_budget_read`): healthcheck 1 fault (fault not named in the read; I assumed mlb_board_arm_date, unchecked), and NBA combo RFQ demo SILENT 59.5 h (last row 11-26 18:18Z).
TO RUN: check 11-29 18:17Z combo RFQ log (#617 is on the box).

## Installs
Not filed (GREEN not met). Five approved installs (props_arm_orders, nhl_inplay, data_offload, archive_dense, mlb_board) stay in Needs your decision, unstruck. Approval 2026-11-25 20:42 PT stands. GG-2014 carries the numbers (PR #631).

## Remaining hogs, ranked
1. nba_player_points T3 ~210 MB (ledger already streams; inputs only 6.8 MB raw, driver unidentified, measure parsed games/stores first)
2. NHL staked T3 (re-measure)
3. ride_orders whole-file `_placed` / exposure readers
4. state_of_the_bot 197 MB; demo_cancel_sweeper ~137 MB

## Step 7 reads
- distance_read `20261129T0549Z`: P1 25/49; P2 25 verdicts routed (12 hypotheses closed, 0 arms, 0 cells); P3 no first-look date.
- d6_read `20261129T0550Z`: 17 of 129 wired (mlb 0/42, multi 0/6, nba 6/28, nfl 4/32, nhl 7/21).
- state_of_the_bot_read `20261129T0551Z`: committed to 04_EXECUTION/STATE_OF_THE_BOT.md.

surface_delta: 0 (no component added). pattern_sweep: whole-file readers in src/ scripts/ — fixed nhl_shadow_settle, shadow_state, arm_orders, dashboard; ride_orders still open.
vision_pillar: PLUMBING. Not verified: healthcheck fault identity, full-slate memory peak, combo RFQ recovery.
