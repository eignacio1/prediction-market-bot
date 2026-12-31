# W188.3: football's weekly files rebuild themselves (built, OFF)

<!-- session-meta
task_id: W188.3
tier: STANDARD
timestamp: 2026-12-30T23:30:15Z
commit: 6fae3f60
one_line_summary: W188.3: NFL ratings, passers, out list and QB dates rebuild Tue/Fri, fail closed; OFF until the window switches on.
gg_touched: GG-2220
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: none in D counts; one week 18 game goes from 0 to 58 of 89 prices moved by our margin (12_EXPLORATORY/nfl_weekly_188/ONE_GAME.md)
travelled: on one game down to 6 game lines and 52 player rows of the second price; across: a fail-closed weekly rebuild any sport's hand-built file can copy (baseball, March); back up: ratings carry their build date and the scan turns red past 5 days
pattern_sweep: n/a (no live defect fixed; GG-2220 registered)
surface_delta: +1 workflow (nfl_ratings_weekly.yml, off), registered paused in RUNTIME_REGISTRY.toml
-->

## RESULT
Full report: `12_EXPLORATORY/nfl_weekly_188/RESULT_W188_3.md`.
- Weeks 16 and 17 rebuild identical to the file in git (ratings, passers, margins, totals: 0.000). Forecast winds not compared.
- Three broken inputs are refused and the old file stays (tests/test_nfl_weekly_188.py, 9 passed).
- One week 18 game: stale file prices nothing from our margin; fresh file moves 58 of 89 prices, 6 game lines gain a side, 3 player choices flip (ONE_GAME.md). Stand-in market. No order reads the second price.
- Dome and cold: 13.167 to 13.148 on totals, not passed; not added (dome_cold.json).
- Raw data 262 MB.

## METHODS
M1/M2 toolbox: rebuild from public releases, compare with the hand file, refuse on missing games, large rating steps or an empty list; judged dome and cold once, sizes from 2018-2023 only, by week. Checked: unpublished dates (stay out), stale forecasts, hash seed (PYTHONHASHSEED=0).
LIBRARY: M1 - compare a second price only on draws reweighted to the market (GG-2220).

## TO RUN
No box keys. Window:
1. Hand rebuild before 01-03, as planned.
2. Set repo variable PM_NFL_WEEKLY_REBUILD=on. Runs Tue 15:23Z and Fri 23:23Z (first Fri 01-01 if on by then). Dispatch once and read it green.
3. Set PM_NFL_PLAYOFF_INPUTS=on for the GitHub store build before Wild Card.

## OPEN FOR THE WINDOW
By hand still: quarterback change dates with no published date (nfl_qb_needs_date.csv; no standing Muse ask); playoff schedule rows each round (scripts/nfl_build_snapshots.py --schedule-only <games.csv>).

## NOT VERIFIED
Workflow never run on GitHub; its ARCHIVE_READ_TOKEN fetch untested; fresh forecasts in the week 17 proof; anything on the box. tests/test_copies.py fails on this Mac on clean main (GG-2215). This Mac's pyarrow does not match its numpy, which silently empties player draws.
