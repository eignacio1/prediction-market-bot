# Session Handoff — 2026-12-25T13:12Z

<!-- session-meta
task_id: W180.3
tier: STANDARD
timestamp: 2026-12-25T13:12:00Z
commit: 2ca29cd
one_line_summary: W180.3: NFL margin correction fixes 3/6/10 and catch volume helps receptions; behind PM_NFL_SIM_V4, OFF.
gg_touched: GG-2185
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: NFL margin 3 9.53% to 13.99% (real 14.81%), switch OFF (12_EXPLORATORY/nfl_sim_180/judge_games.md)
pattern_sweep: n/a (model change, no shared-code defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/nfl_sim_180/RESULT_W180_3.md`.

| margin | real | v3 | with correction |
|---|---|---|---|
| 3 | 14.81% | 9.53% | 13.99% |
| 6 | 6.87% | 4.69% | 6.41% |
| 7 | 8.54% | 9.28% | 8.40% |
| 10 | 4.67% | 6.22% | 4.78% |

Total spread no worse. Player squared error in the game, v3 / usage on / usage plus switch: receptions 4.169 / 4.078 / 3.981; receiving yards 850.2 / 762.5 / 755.2; carries 23.25 / 18.24 / 18.31 (switch clearly worse than usage alone, by 0.4%); rushing yards 863 / 745 / 746. Passing yards unchanged.

## METHODS
Play-by-play rules (late clock, fourth down, two-point, overtime) missed; the fallback reweights final margins, leave one season out, game-level bootstrap. Quarterback to top receiver correlation in draws is .49 (life .36): too strong, so no new id.
LIBRARY: M6 - apply a final-score correction to the draws, so team and player legs stay on one game.

## TO RUN
No box keys. Before any switch-on: build the weekly usage table with `12_EXPLORATORY/nfl_sim_180/build_table.py`; measure producer memory and time on the box.

## OPEN FOR THE WINDOW
- Switch `PM_NFL_SIM_V4` for playoffs: your call, with `PM_NFL_PLAYER_USAGE`.
- `shape_v4` widening still needed under total 40; it is still called by nothing (the margin correction sits in `board_v3.py`).
- The challenger and `price_board_v3` stay v3.
- Untested next idea: tied or trailing-by-2 teams playing for the field goal.
- Quarterback rebuild needs listed in the result.

## NOT VERIFIED
Box run; any result from November 2026 on; the player comparison used a correction fitted on all seasons; play-rule table not re-measured after the last overtime-clock edit; 2024 rule changes not separated out; 141 reader tests cut by prepush. Pre-existing fail: the `/project` web test (GG-2186).
