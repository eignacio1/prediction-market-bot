# Session Handoff — 2026-12-22T20:20Z

<!-- session-meta
task_id: W170.7
tier: MICRO
timestamp: 2026-12-22T20:20:00Z
commit: 4b622dd
one_line_summary: W170.7 R1/R2 now readable from a box readback (order streams, board producers, install keys added); not yet run on the box
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: R1/R2
gap_delta: none measured (coverage widened; no box value yet)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +1 read-only box key running_inventory_read
-->

W153.3 had already built R1/R2 (box run 12-09). This adds what it missed. Claimed STANDARD; closed MICRO (no src/, decision or GG).

## R1, running/built (local, no box readback: most are UNKNOWN)
- preparation: engine_model 0/20, tree_split 0/2, logging_key 0/2, box_install 0/35, muse_intake 0/39
- incident: cell_runner 65/72 (12-09 box), engine_model 0/5, tree_split 0/16, logging_key 0/5, order_path 0/12, box_install 0/51, install_key 0/28
- post_incident: logging_key 0/4, box_install 0/34

## R2 (140): no_path 50, switch 59, approval 14, memory 10, look 4, defect 2, season 1
Five oldest (days since delivery, not since off):
1. post_game_resolve.yml: switch, 196
2. t4-mlb.service: season, 178
3. t4-mlb.timer: switch, 178
4. run_mlb_pregame_shadow.py T1 cron: switch, 80
5. nhl_goalie_probe.yml: switch, 77

Full list: `python3 scripts/running_inventory_read.py`.

## Method
M9, M1: no readback = UNKNOWN. Checked: skip rows not orders; unreadable schedule/crontab = UNKNOWN. Search: alert on missing output rows, not heartbeats ([Google SRE](https://sre.google/static/pdf/reliable_data_processing_with_minimal_toil.pdf)).

## Not verified
TO RUN: `running_inventory_read`. Box memory under 200M, runtime, 48h counts on real ledgers, distance_read cost with the full scan.
`running_inventory.py --check` already fails on origin/main (JSON drift; not examined).

## Strategic decisions
None — implementation-only session.

## Next / resume
After merge, window commits the box request outside 16Z-04Z, reads results/. Resume: `/session-start`.

## Others' unlanded branches (not merged by me)
Open PRs: #800 (5d), #824 (3d), #856-858, #860, #862 (today). Others read NOT LANDED but their PRs are closed (#848-#854 landed as #855; rest not checked), up to 14d.
