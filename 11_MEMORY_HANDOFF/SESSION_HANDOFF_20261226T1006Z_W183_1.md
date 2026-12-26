# Session Handoff — 2026-12-26T10:06Z

<!-- session-meta
task_id: W183.1
tier: STANDARD
timestamp: 2026-12-26T10:06:00Z
commit: f1aa22f
one_line_summary: W183.1: NBA pace split and NFL team follow built and read better, both OFF; 4-sport reach test; PR #957
gg_touched: GG-2200, GG-2201, GG-2202, GG-2203
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA, NFL, NHL, MLB)
gap_delta: none running (both switches OFF); built: NBA points/rebounds and NFL rushing/passing yards and pass TDs read better held out (12_EXPLORATORY/one_game_183/RESULT_W183_1.md)
travelled: nothing decides differently yet (OFF). On: NBA player points, rebounds and their parlays at T1-T3; NFL RSHYDS, PASSYDS, PASSTDS and their parlays. Next: NHL and MLB follow sizes (GG-2201).
pattern_sweep: nudged all four sports for stats out of step with their team; NHL, MLB, NFL carries registered, not edited (GG-2201, GG-2202)
surface_delta: 0
-->

## RESULT
PR #957. Full record: 12_EXPLORATORY/one_game_183/RESULT_W183_1.md. **Built OFF, so not finished** (COMMON_RULES).

Squared error change, 80% interval:

| Player stat | Held-out change | Real follow / ours |
|---|---|---|
| NBA points | -0.056 [-0.087, -0.025] | pace split |
| NBA rebounds | -0.011 [-0.018, -0.005] | pace split |
| NFL rushing yards | -13.3 [-20.5, -6.0] | .35 / .53 |
| NFL passing yards | -53.8 [-92.6, -15.0] | .35 / .25 |
| NFL passing TDs | -.016 [-.032, -.000] | .65 / 1.08 |
| NHL points (not edited) | n/a | .70 / 1.07 |
| MLB hits (not edited) | n/a | .30 / .58 |

NBA assists and threes read worse: unchanged. NFL receivers unchanged. Switches: PM_NBA_PACE_FOLLOW (no-op without PM_NBA_TOTAL_V2 and PM_NBA_WHO_PLAYS), PM_NFL_TEAM_FOLLOW. tests/test_the_game_reaches_every_price.py covers four sports. Peak memory: 254 MB, NFL one-game script on a Mac.

## METHODS
M2: measured follow size against what our player code does, refit on 2022-24 / 2018-22, read on later seasons, not stacked on follow_game. M6: parlays checked on one NBA and one NFL game. Failure mode checked: a push confounded by blowout minutes.
LIBRARY: M2 - push one team symmetrically, or blowout minutes contaminate the follow size.

## TO RUN
None.

## OPEN FOR THE WINDOW
- Switch on in the challenger? Both need a first box read of memory.
- board_draws_nba.py edited outside OWNS (pace field).
- GG-2203: game and prop price use different minutes (prop price misses by .134 less); not rewired.

## NOT VERIFIED
Nothing ran on the server; nightly memory unknown. OFF covered by tests, not a byte comparison against main. Prepush CLEAN (1947 passed, 40 skipped) but cut 165 tests of modules reading changed files. Only heuristics found publicly for follow sizes.
