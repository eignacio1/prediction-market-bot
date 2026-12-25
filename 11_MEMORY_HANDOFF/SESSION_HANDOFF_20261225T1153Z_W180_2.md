# Session Handoff — 2026-12-25T11:53:26Z — W180.2

<!-- session-meta
task_id: W180.2
tier: STANDARD
timestamp: 2026-12-25T11:53:26Z
commit: b0ae2e8
one_line_summary: W180.2 NFL rating: margin beats plain lead (13.13->12.73 RMSE, close 12.41); total not proven; logged only, OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: none counted as a D4 stage; new NFL margin miss 12.73 vs plain lead 13.13 on 678 games (12_EXPLORATORY/nfl_rating_180/RESULT_W180_2.md)
pattern_sweep: comparison-harness leak (kickoff time let EXP-037 inputs include same-day games) fixed in build.py; other study scripts calling that builder NOT swept
surface_delta: 0 running; +1 OFF switch PM_NFL_GAME_RATING, +1 module, +1 data file
-->

## RESULT
678 games, 2024 to Oct 2026, RMSE in points (RESULT_W180_2.md).

| | ours | plain lead | EXP-037 | close |
|---|---|---|---|---|
| margin vs results | 12.73 | 13.13 | 13.07 | 12.41 |
| total vs results | 13.17 | 13.11 | 13.24 | 12.91 |
| margin, distance to close | 3.07 | 3.45 | 4.01 | |
| total, distance to close | 2.62 | 3.29 | 3.27 | |

Margin squared error against the lead -10.6 [-18.6, -3.1]: passes. 2026 alone is worse (+3.5). Total +1.5 [-4.1, +7.2]: not proven.
Terms: quarterback earns it (-7.6 [-11.6, -3.9]); starters out borderline; wind and stakes not proven; rest and backs-out zeroed.
Expected passer wrong 12.2% of team games. Five biggest differences this week (ours / market): CIN@IND -2.7/-7.5, LAC@MIA -2.1/-4.5,
NE@NYJ +1.0/+3.0, WAS@MIN +5.2/+7.0, SF@KC -1.3/-3.0.

## METHODS
Ridge team ratings with weighted carry-over, shrunk passer values, one term each for absences, rest, wind, stakes; fit 2016-21,
chosen 2022-23, judged walk-forward, 95% by week. Checked: known-before-kickoff, smallest detectable difference (0.32 margin,
0.44 total), leak in the comparator (found and fixed), live equals offline (test).
LIBRARY: M10 - pass a feature builder the game day at noon, not the kickoff time: night games can leak into their own inputs.

## TO RUN
None. The switch is off and nothing is installed. Weekly rebuild is manual and unscheduled (RESULT, "What runs").

## OPEN FOR THE WINDOW
- Turning on PM_NFL_GAME_RATING (needs a ratings build each week) and filing the draft forward test.
- Next wave: returning starters, late-season resting, playoffs (close_knows.md).

## NOT VERIFIED
Backtest wind is recorded, not forecast. 2025/26 injury reports carry no time stamp. Some chosen settings sit on the grid edge.
Judge run twice (comparator only). Slate market is nflverse, not Kalshi. NE and NO returning passers not detected. Stamp not run on
the box; Kalshi team codes checked for JAC only. Test files needing tomllib do not load on this Mac's Python 3.9. One /project web test
times out here and on origin/main (GG-2186).
