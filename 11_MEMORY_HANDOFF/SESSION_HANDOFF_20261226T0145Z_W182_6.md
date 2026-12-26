# Session Handoff — W182.6, room on the server for the board run

<!-- session-meta
task_id: W182.6
tier: STANDARD
timestamp: 2026-12-26T01:45:49Z
commit: cea8275
one_line_summary: W182.6 built PM_BOARD_LOW_MEM (OFF): same board rows, under every bar on the Mac; server not measured yet.
gg_touched: GG-2193
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (RUNNING R1)
gap_delta: none (nothing switched on)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (three box dry-run keys, none run; one switch, default OFF)
-->

## RESULT
Peak MB, server today (limit) / Mac OFF / Mac ON. Source: `12_EXPLORATORY/server_room_182/RESULT_W182_6.md`; server numbers from the 12-25 box dry runs.

| Step | Server | OFF | ON | Seconds OFF → ON |
|---|---|---|---|---|
| Hockey draws, players | 290.5 (300) | 298.5 | 147.3 | 387 → 375 |
| Facts NBA | 250.0 (200) | 161.1 | 101.6 | 25 → 19 |
| Facts NHL | 195.6 (200) | 190.6 | 110.2 | 61 → 67 |
| Facts NFL | 205.4 (200) | 181.8 | 139.1 | 166 → 157 |
| NFL draws | not run | 258.2 | 211.1 | 574 → 704 |

Rows byte-identical; draw arrays identical (NFL files differ only in the weather fetch time).

Switch: `PM_BOARD_LOW_MEM` (default OFF). Test: `tests/test_w182_6_low_mem.py`.

## METHODS
M9: measure by phase; C allocator set before pyarrow loads, price-archive days filtered to the slate. Draws were already one game at a time, so no loop was rewritten. Checked: rows changing, OFF drifting from main, variable set too late, lost time.
LIBRARY: M9 - pyarrow's default pool keeps freed memory; set ARROW_DEFAULT_MEMORY_POOL=system before import and filter day files to the slate.

## TO RUN
Outside 16Z-04Z: `board_lowmem_nhl_dry` (first line ≤240), `board_lowmem_nba_dry`, `board_lowmem_nfl_dry` (facts line ≤160, and NFL draws seconds). If they pass, hockey players and facts go on with the switch.

## OPEN FOR THE WINDOW
- File `t4_mlb_stop` (approved 12-08, never filed; loop seen at 46-114 MB on 12-24; GG-2193).
- `thin_market_depth_capture.py` (hourly cron, 141-154 MB): needed around games; does it need the hours with none, and why 150 MB?
- `web_dashboard.py` 75-125 MB: does anyone use it? `pregame_shadow` 132-137 MB: needed.

## NOT VERIFIED
Server and Linux (no container here). NBA facts at slate size (Mac 16 markets, server 942 rows). NFL anchoring (no NFL game quotes in the Mac window). Near-start runner not changed. Loop state read from memory samples, not the box.
