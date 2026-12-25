# Session Handoff — 2026-12-25T12:31Z (W180.4)

<!-- session-meta
task_id: W180.4
tier: STANDARD
timestamp: 2026-12-25T12:31:00Z
commit: a42b242
one_line_summary: W180.4: MLB challenger frozen (DRAFT); hit 1+ bias +3.3 to +1.1 pts, bar missed; games 41.44 to 40.47 SE; PR 932
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: MLB engine stage: a second whole-board price (games, hitters) exists offline, not logging forward (RESULT_W180_4.md)
pattern_sweep: two 12_EXPLORATORY writers routed through safe_out, four bounded reads marked; tree-wide tests test_exploratory_isolation and test_no_param_ledger_reads pass
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/mlb_180/RESULT_W180_4.md`, `results.json`. 2026, 43,718 starter rows.
- Hitter bias (priced minus real), before to after: hit 1+ +3.3 to +1.1 pts, TB 2+ +3.0 to +0.9, K 1+ +4.0 to +1.6. **Bar missed.** Log loss no better than a level shift.
- Home win: within sampling error 2024-26 (priced). Met.
- Games (margin + total SE): engine 41.44, challenger 40.47, -.97 (-1.36, -.62). Against level shift -.12 (-.32, +.08).
- Park: helps total SE (-.09, interval -.22 to +.03), not clear at 95%. Kept.
- Distance to Kalshi (rms gap, 1,030 games): total 1.30 to .87, margin .60 to .44. Brier still worse than Kalshi.

## METHODS
M2 (trips before rates; ten-season park factors, shrunk), M6 (hitters add up to the team), M10 (frozen file with hash, DRAFT). M1 read as bias by line, not a reliability table. Failure modes checked: ninth hitter given leadoff trips, hand-added home edge, one-season park factor.
LIBRARY: M2 - fix trips before rates; always run a level shift as the comparator.

## TO RUN
Nothing on the box. No installs.

## OPEN FOR THE WINDOW
- Operator approval of `EXP_MLBCH27_FORWARD_PREREGISTRATION_DRAFT_2026-12-25.md`.
- March (due 2027-03-18): the runner reads as-played lineups, so it cannot log a forward row. It needs pre-game lineups and probables, and a daily team-rating route. Full list in RESULT.

## NOT VERIFIED
Box memory and run time; 2027 opening day and season end; some ballpark rebuild years (from memory: loanDepot, Oracle 2020); home priced rate without home field. 2026 data was used before, so 2027 is the first clean read. prepush cut 77 tests of modules that read a changed file.
