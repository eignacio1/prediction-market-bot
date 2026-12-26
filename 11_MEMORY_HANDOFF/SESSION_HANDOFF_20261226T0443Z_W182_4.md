# Session Handoff — 2026-12-26T04:43Z

<!-- session-meta
task_id: W182.4
tier: STANDARD
timestamp: 2026-12-26T04:43:00Z
commit: cebfca7
one_line_summary: W182.4 NHL end game: goal spreads and totals clearly better on 2025-26, wired OFF; star assists closed
gg_touched: GG-2155
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NHL)
gap_delta: 2025-26 log loss a line: goal spreads -0.0046, totals -0.0009 (RESULT_W182_4.md); switch OFF, so no price changes yet
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +1 switch PM_NHL_ENDGAME (OFF)
-->

## RESULT
Source: `12_EXPLORATORY/nhl_182/RESULT_W182_4.md`, PR #948. 2025-26, end game minus shipped, 90% by game:
- Goal spreads -0.0046 [-.0073, -.0020]. Totals -0.0009 [-.0013, -.0004]. Winner 0.
- Totals, real / shipped / new %: over 3.5 87.3/84.2/85.0; 4.5 80.6/76.2/77.5; 5.5 57.3/54.4/54.8; 6.5 46.9/44.0/44.7; 7.5 25.1/24.9/24.8; 8.5 17.9/18.0/17.9.
- Period links: all four inside their ranges.
- Top-30 assists a game, real .729: shipped .620, exponent 1.5 .757, on-ice .513. Not clearly better; nothing wired.
- Points distance to Kalshi 3.39c to 3.33c.

## METHODS
M6: the last five minutes simulated by score, fit on 2022-23 to 2024-25, pooled lines judged. M2 / M1: assists by group. Checked: right mean with wrong tails; a star gain paid by the middle; goalie worth read after the fact.
LIBRARY: M6 - build the late-game state into the simulation (rates by score); a re-weight of the final table fixes totals only and leaves margins short.

## TO RUN
No box keys written. Before any switch-on: player-leg links on end-game draws, then server peak memory.

## OPEN FOR THE WINDOW
- No decision changes until PM_NHL_ENDGAME is on.
- Memory: the 221 MB bar is not shown. Mac slate: branch 290/281 (off/on), main 307, 181.3's commit 285. Server limit 300.
- I changed the `next` field of the nhl_game_shape asset row, which this block did not create.

## NOT VERIFIED
- Server memory; player-leg links (those pairs are refused when on); Kalshi spread and total quotes against the new price; announced goalies before 2026-27.
- 2025-26 was not opened only once. The period tilt was chosen after seeing it.
- 185 tests of modules reading a changed file were cut by prepush.
- One prepush failure, also on main: test_generate_project_state.py, project route.
