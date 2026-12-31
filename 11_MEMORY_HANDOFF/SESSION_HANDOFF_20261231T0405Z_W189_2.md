# Session Handoff — 2026-12-31T04:05Z

<!-- session-meta
task_id: W189.2
tier: STANDARD
timestamp: 2026-12-31T04:05:00Z
commit: 36d8a034
one_line_summary: W189.2: 23 player and hockey team-total cells ask the shared game first, then the price (PM_GAME_PATH, OFF)
gg_touched: GG-2224
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: 23 player and team-total cells log a lean from the shared game on saved rows (RESULT_W189_2.md); switch OFF, nothing running, D6 not recomputed
travelled: all 23 NBA player, NFL player and NHL team-total cells now decide from the shared game when the switch is on; hockey goals, assists and points plug in the day they get a cell
pattern_sweep: grep of 12_EXPLORATORY/path_players_189 for fence and archive-reader breaks, 4 found and fixed; the prepush base-rerun defect registered GG-2224
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/path_players_189/RESULT_W189_2.md`. All 23 cells answer on saved rows; none named out. 99%+ (NBA, by cell and band) and 100% (NFL, NHL) where the saved game holds the man; the rest: man not in the draws, and 1 line too few games decide. NHL team totals 60 of 60.
Leans change on 30% to 92% of rows for a 3-cent move; on a pushed game 8% to 87% (under 10% only NBA assists: they barely follow the score in these draws).
Star out (test entries): Tatum 63 leans change, Lamb 41. Both writers: 0 differ on 1,906 rows. Today's fields byte-identical. Hand check 80 of 80. Peak memory off/on: NBA 128.5/129.5 MB, NFL about 121 and 110 (same both ways), NHL 127.1/127.6.

## METHODS
M2 and M9: saved draws, lean after each side's fee, pushed game by re-weighting. Checked look-ahead, double counting (PRA is one joint sum), always-true test.
LIBRARY: M9 - a push on margin and total moves assists and rebounds 2c on 0% of rows; a game-script view does not reach them yet.

## TO RUN
No box key added, no install. Turning on is `PM_GAME_PATH=players` (or `on`) on the board and shadow runners: the window's choice, then a readback of rows carrying `game_decision`.

## OPEN FOR THE WINDOW
- The leaves are stand-ins: every arm loses after fees on 2025-26 quotes. A lean is not evidence of money.
- Scan reds at close, not mine: 20 GB free and 21 copies on the Mac (tell the operator before the next wave); gap log 187 headers against 186 Status lines; NFL who-is-out week 18 empty; NBA 12-30 news; MLB cache sync (GG-2196).

## NOT VERIFIED
No box run. One NBA quote snapshot used for all three times. NHL saved games built about 10 hours after the row time. NBA build's current-season file ends 12-21. Re-centring weights not checked by hand. 114 tests cut by prepush's cap. PRE-EXISTING on this Mac: `test_off_is_written_as_false`, `test_python_cache_of_a_retired_copy_goes_and_no_other`.
