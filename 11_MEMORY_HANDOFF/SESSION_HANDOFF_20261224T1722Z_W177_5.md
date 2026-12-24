# Session Handoff: 2026-12-24T17:22Z, W177.5

<!-- session-meta
task_id: W177.5
tier: STANDARD
timestamp: 2026-12-24T17:22:00Z
commit: 837d98b
one_line_summary: W177.5: NBA in-play price and recorder ready, not installed; floor added nothing on 1,321 games, logged beside it
gg_touched: GG-2176
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH, DEPTH
gap_measure: B1H, D4
gap_delta: none (recorder built and not installed, so nothing new writes rows)
pattern_sweep: lineup_rows / games_from_player_rows searched in src/ and scripts/; callers listed in GG-2176, worked around only in the recorder
surface_delta: 0 running (+1 paused registry row, +4 box-task keys)
-->

## 1. RESULT
`12_EXPLORATORY/w177_5_nba_inplay/RESULT_W177_5.md` (`judge.json`, `replay.json`, `lineup_table.json`).
- Floor minus no-floor log loss, 1,321 games of 2025-26: end Q1 +0.00166 [+0.00053, +0.00279] (worse); half -0.00012, Q3 +0.00001, 6:00 -0.00013, 2:00 -0.00011, all spanning zero. Failed. `p_yes` is score and clock; `p_floor` is logged beside it.
- Both fives known: 124 of 130 replayed minutes (95%); 22 of 22 on the saved 12-23 night; 10,571 of 11,835 on 176.1's live rows.
- One ten-game pass: about 87 MB measured by part on the Mac (131 MB booked); compute at most 0.61 s plus fetch deadlines.

## 2. METHODS
M2 (possession draw, rotation as a decaying difference), M10 (season held out), M1 (log loss and calibration by checkpoint), M9/M12 (unknown is zero and counted). Checked: decay, fouled-out and departed players, no double count of team strength, stale five marked, no lineup gives byte-identical output.
LIBRARY: M2 - an in-game lineup effect is a difference from the usual rotation and is mostly gone within 5 minutes; it did not improve log loss on 2025-26.

## 3. TO RUN
1. `mem_sample_read`: every hour must clear 280 MB with 131 MB added. 12-23 was not green (low 185).
2. Operator approves one by name: `nba_inplay_lineups_install` (recommended: also the two Muse switches) or `nba_inplay_install` (no opening five).
3. `nba_inplay_readback` after the first NBA night, then registry row paused to live.
Removal: `nba_inplay_uninstall`.

## 4. OPEN FOR THE WINDOW
- The install approval above.
- Cells: apply 176.1's cell patch and `nba_t4_subband_seats.patch` together; the first alone fails `test_seat_interface`.
- GG-2176 also affects the board engine's lineup read.

## 5. NOT VERIFIED
- Box memory and pass time; a real ten-game slate; feed delay.
- The finished game's lineup row is synthetic; the saved night's rotations were fetched afterwards.
- `p_floor` is empty until a team has 3 observed games.
- Ejections not judged.
- Prepush PRE-EXISTING on origin/main: `test_project_served_with_back_link_and_cached`, `test_a_broken_data_file_or_a_leftover_marker_is_refused`. Not collectable on 3.9: `test_silent_arms_coverage`, `test_w143_5_disk_rate`. 134 reader tests were cut by prepush's cap; CI runs them.
