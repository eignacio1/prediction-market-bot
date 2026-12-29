# Session Handoff — 2026-12-28T11:15:29Z

<!-- session-meta
task_id: W184.2
tier: STANDARD
timestamp: 2026-12-28T11:15:29Z
commit: a7fcd312
one_line_summary: W184.2: one switch bundle a sport, old price beside new; NBA, NFL, NHL ran on a Mac, all OFF, server not run
gg_touched: GG-2208
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, PLUMBING
gap_measure: D4
gap_delta: none (PM_BOARD_SECOND_PRICE is OFF; nothing runs yet)
travelled: once on, every NBA, NFL and NHL cell reading the shared game gets a second price; one real game a sport: CLE at BOS 196 of 335 markets (5 choices), NYG at DET 31 of 253 (0), EDM at WSH 103 of 111 (1, plus 62 player lines newly priced). Next: T2/T3 near-start runner should read the same bundle.
pattern_sweep: GG-2208 is a defect found, not fixed here; old-vs-new coverage fixed for the second pass only (--save-markets / --markets)
surface_delta: 0
-->

## RESULT
Bundles in `deploy/board_switches_184.env`, second pass behind `PM_BOARD_SECOND_PRICE` (OFF). NBA no-report total RMSE 18.895 to 18.321 (`TOGETHER_NBA.json`), margin 13.896 to 13.575. NFL follow and NHL end game use their filed passes (`one_game_183`, `nhl_182`). Mac peak 227 MB or less a step; 9-game NFL producer 176 to 202 s. Clashes: none found that double counts; end-game player pairs refused by code. All numbers: `12_EXPLORATORY/switch_on_184/RESULT_W184_2.md`; games before/after: `GAME_*.md`.
**For the operator:** with no injury report, the server's NBA season shifts (already on) do nothing until `PM_NBA_NO_REPORT_PRICE` is on.

## METHODS
Paired old and new from the same seeds and market list, cumulative switch attribution, one declared bundle a sport. Checked: double counting, inert switches, writes into the first pass, seed and coverage mismatch.
LIBRARY: comparing two prices - seed from the saved draws' as_of and price both off one saved market list.

## TO RUN
1. `bundle_nba_dry` 2. `bundle_nfl_dry` 3. `bundle_nhl_dry`: each proves the server writes both prices, with peak memory and seconds. No install.

## OPEN FOR THE WINDOW
- Turning `PM_BOARD_SECOND_PRICE` on for the scheduled runner is the window's call after the dry runs; it roughly doubles a run, under the same lock as the near-start runner.
- GG-2208: silent series drop on HTTP 429.

## NOT VERIFIED
Server memory, time and run. Anchoring (no venue key on the Mac). Line choices reading the second price (unit test only). End game with player usage together (no unit test). NBA no-report total used a saved proxy for the new model with nobody out. NBA inputs on the Mac were stale. The block's 574-704 s football figure was not reproduced.
