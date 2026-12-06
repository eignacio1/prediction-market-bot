<!-- session-meta
task_id: W149.1
tier: STANDARD
timestamp: 2026-12-06T22:15:00Z
commit: 7045568
one_line_summary: W149.1: landed #735 (D6 NBA props layers 3-5, 8832d97) and #733 (props order rows carry size_for, 7045568); orders identical with switch off; box at origin/main; d6_read after-count NOT yet read (16Z-04Z blackout)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6 NBA per-layer counts (props credited)
gap_delta: not measured yet - before [13,12,12,9,5,9,5] wired 5/28 (box 12-05 07:46Z); after needs d6_read at/after 04Z
pattern_sweep: n/a (no defect fixed)
surface_delta: none (no new cron/service/workflow; PROPS_SIZE_FOR_CUTS stays unset = OFF)
-->

# W149.1 — land #735 and #733
Last reviewed: 2026-12-06. PURPOSE: DEPTH (D6 NBA, props credited).

**Landed:** #735 squash 8832d97 (rebased twice on main; only DECISION_LOG conflicts, both sides kept, append-only). #733 squash 7045568.
CI `test` and `guard` green on both rebased heads. 7 + 684 related tests (d6/coverage) pass on #735; 26 props tests pass on #733.

**Orders unchanged, measured here** (replay 1,500 synthetic prop rows, real kept-leaf map, fake client, `PROPS_SIZE_FOR_CUTS` unset; origin/main vs #733):
event, reason, side, ticker, price_yes, stake_usd byte-identical (225 orders, 225 submits each). Only added fields differ: size_for on 1,370 rows,
size_for_would_cut 25, size_for_error 0. Switch ON: 200 orders (cluster cut works, as designed; synthetic mix repeats tickers).
**Peak RSS of the props process path** (replay, macOS ru_maxrss): 86.4 MB before, 94.2 MB after = +7.8 MB (arm_sizing + row_sizing imports). Not measured on the box.

**Deploy:** deploy_truth_read 22:06Z: box HEAD de3666d2 = origin/main (contains both). t4-mlb and web dashboard run that HEAD.

**Item 2:** pam_player_x_opp logged field (147.1 item 3) stays undone; backlog line to add (B-id pending, not added here).

**NOT verified:**
1. D6 per-layer counts after, props_cells layers, which layer each of the 12 prop cells stops at (evidence vs plumbing): d6_read is barred 16Z-04Z; run it at/after 04:00Z 12-07 and fill in.
2. Whether the box props process was restarted on the new code (deploy_truth only shows t4-mlb and the dashboard); until it restarts, no order row carries size_for.
3. Real size_for_would_cut frequency and real box RSS (box was memory-red, MemAvailable 654MB at 22:06Z, floor 250MB).
4. Backlog line for pam_player_x_opp not written.
