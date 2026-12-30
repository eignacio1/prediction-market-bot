# Session Handoff — 2026-12-30T07:45Z

<!-- session-meta
task_id: W186.2
tier: STANDARD
timestamp: 2026-12-30T07:45:00Z
commit: 7b78cf32
one_line_summary: W186.2: hockey pairs allowed on end-game draws; last-game absence rule fails; the day's goalie misses every board pass
gg_touched: GG-2188
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NHL)
gap_delta: none live; offline, nine of nine pair links inside range on end-game draws (12_EXPLORATORY/nhl_whole_186/pairs_endgame.json)
travelled: nothing decides differently yet (both switches OFF); the pair rule covers every hockey player pair once PM_NHL_ENDGAME is on; next, a board pass after the daily file lands
pattern_sweep: n/a (no defect fixed; GG-2188 stays open)
surface_delta: 0 (one box key, one default-OFF switch)
-->

## RESULT
- **Not finished under COMMON_RULES 6:** no live choice changes until the window switches on.
- **Last-game absence rule FAILS.** Against "unknown" on 5,248 games: -0.0007 summed log loss [-0.0022, +0.0007]. Who really played: +0.0028 [-0.0000, +0.0057], the most the lost injury page can cost. Recovered: none. Calibration also misses inside value groups.
- **Pairs:** teammates, opponents, skater with winner and total allowed (0 to 63 priced on the 12-19 slate). Same player, goalie saves, assists stay refused.
- **Goalie:** 0 of 9 games named at 14:30Z, 6 of 6 open at 22:30Z. Lines move 0.63c mean, max 2.8c.
- **Peak memory:** 163.5 MB, low-memory switch on. Line and player prices identical before and after.
- Source: `12_EXPLORATORY/nhl_whole_186/RESULT_W186_2.md`.

## METHODS
State table of who dressed, fitted on three seasons and judged on the fourth, all four in turn (M2); pair links against 2025-26 history (M6). Checked: leakage of tonight's lineup, traded men, departed men left in the base (this one is a flaw, disclosed).
LIBRARY: M2 - test calibration inside player-value groups before pricing with a state rule; a daily file counts only if a scheduled pass runs after its first slot.

## TO RUN
1. `board_draws_nhl_whole_dry` (outside 16Z-04Z): the block runs on the server under 300 MB. No install.

## OPEN FOR THE WINDOW
- Switch `PM_NHL_ENDGAME` and `PM_NHL_SOURCE_STAMP` on in the challenger?
- GG-2188: needs a board pass after 16Z, and a permitted goalie file. `MUSE_PLAN.json` says daily snapshots stopped 12-29 19:02 PT.

## NOT VERIFIED
- Anything on the server, including `PM_MUSE_SNAPSHOT_VENDOR` and its Muse folder.
- Whether a goalie file is still arriving after 12-29.
- The NBA "out last game" line: cut.
- The full test suite (prepush runs the changed tests only).
