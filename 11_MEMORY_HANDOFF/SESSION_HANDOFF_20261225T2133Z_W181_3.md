# Session Handoff — 2026-12-25T21:33:42Z

<!-- session-meta
task_id: W181.3
tier: STANDARD
timestamp: 2026-12-25T21:33:42Z
commit: fe9c6d7
one_line_summary: W181.3: NHL young-player prior passes (OFF); hockey pairs price on new shape (OFF); points still 3.4c from Kalshi
gg_touched: GG-2155
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NHL)
gap_delta: young prior alone, 1+ point log loss -0.369 x1000 [-0.574,-0.152] vs 180.5 (RESULT_W181_3.md); Kalshi points distance 3.37c -> 3.39c
pattern_sweep: n/a (model change; the season shift-file read that cost 65 MB is in player_usage_nhl.read_games only)
surface_delta: 0 (one default-OFF switch PM_NHL_SHAPE_V2; no cron, service or workflow)
-->

## 1. RESULT
Source: 12_EXPLORATORY/nhl_181/RESULT_W181_3.md.
- Points to Kalshi: 3.37c before, 3.39c after; lean -1.48c to -1.37c. Goals 1.70c to 1.73c. Hockey points are not level.
- Stars unchanged: top 30 expected 1.02 points against 1.16 real. The gap is assists (.617 against .729, 2025-26).
- New young players were priced too high; the draft-round prior passes all four (points -0.369 x1000).
- Pairs priced (both switches on): teammates' points, opponents' points, skater points with moneyline/spread/total/team total, skater goals with total/team total. Still refused: assists, saves, periods, one player twice.
- Shape bar not met as a whole: P2 x P3 stays outside; total over 4.5 moves +1.99c. GG-2155 partly closed (status left open).
- Slate peak 221 MB with both on (off 199), Mac.

## 2. METHODS
M2: season-weighted shrinkage, concentration, age, draft-band prior; fit 2022-24, judged once, Holm over four, 90% by game, level-shift comparator. M6: re-weighting the joint table with margins held. M10. Checked: star gap reproduced on what ships; veteran read as rookie (age cap 25); links matched by moving single prices (margins held, moves reported). Deviations: third-season arm added after SPEC; power-play half-life step cut; the young-prior variant, not the declared one, is wired (server holds two seasons).
LIBRARY: M6 - re-weighting cannot move the common level of period links, which the total's spread fixes; M2 - test assist allocation before shrink strength for stars.

## 3. TO RUN
None. Both switches stay OFF; turning either on is the operator's call.

## 4. OPEN FOR THE WINDOW
- Turn on PM_NHL_PLAYER_USAGE and then PM_NHL_SHAPE_V2? Check server memory first: facts step limit is 200 MB.
- Outside the owns table: scripts/running_inventory.py (required for the switch), tests/test_w180_5_nhl_player_usage.py, new nhl_engine/young_skaters.json.
- Closing the period links needs a different team-total distribution: a next-block subject.

## 5. NOT VERIFIED
Server memory; what the server's live inputs hold for November; calibration of moved total/spread prices; assist and goal pair links; 2025-26 and October 2026 have now been read three times; roles use a Mac store that stops about 11-01.
