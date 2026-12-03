# Session Handoff — 2026-12-03T01:10Z

<!-- session-meta
task_id: W137.2
tier: MICRO
timestamp: 2026-12-03T01:10:00Z
commit: 21d0262
one_line_summary: W137.2: d6_read now reads NBA props engine rows (EXP047), layer 1 for 9 props cells; no model/order change; uncommitted.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: none measured on box; fixture NBA layer-1 9 -> 18 (tests/test_w137_2_nba_props_layer1.py)
pattern_sweep: grepped src/ scripts/ tests/ deploy/ for the EXP047 path; only d6_read.py is a D6 consumer that missed it.
surface_delta: 0
-->

**Strategic Decisions This Session:** None — implementation-only session.

## Per cell
- NBA_PLAYER_{ASSISTS,REBOUNDS,THREES} x T1-T3 (9): cause = writer logs to `exp_output/PREGAME_SHADOW_EXP047/`, which d6_read never read. Fix = `nba_props_rows()` chained into `main`.
- NBA_PLAYER_POINTS T4: dark, in-play, no rows; not credited (wrong horizon). T1-T3 fail layer 2.
- NBA_TEAM_TOTAL T1: layer 5; reported only.
- No NBA combo cells in the registry.

## Result
Fixture NBA layer 1: 9 -> 18, wired unchanged. 20 tests pass. Expected box D6 NBA layer 1 about 15 -> 24 of 25; wired stays 7 of 25.

## Not verified
Real EXP047 rows on the box; the 12-01 read (not in repo; block said 13 layer-1 cells, 11-19 read shows 10); box d6 after deploy.

## Pending
Not committed: d6_read.py also holds W122.3's uncommitted change. Window decides commit order, then deploy and re-run d6_read on the box.
**Resume:** `git status; python3 scripts/d6_read.py --no-fills | head`
