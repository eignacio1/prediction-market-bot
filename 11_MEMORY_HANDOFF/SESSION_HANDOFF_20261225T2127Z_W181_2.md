# Session Handoff — 2026-12-25T21:27Z — W181.2 NFL quarterback

<!-- session-meta
task_id: W181.2
tier: STANDARD
timestamp: 2026-12-25T21:27:22Z
commit: e46dbb4
one_line_summary: W181.2 NFL QB: starter named wrong 12.2% to 6.9%, margin no worse; passing yards not clearly better, stays out; OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: starter named wrong 12.2% -> 6.9% (start_results.json); margin RMSE 12.73 -> 12.68, not clearly different (rating_results.json); passing yards not clearly moved (sim_results.json)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
All in `12_EXPLORATORY/nfl_passer_181/` (`RESULT_W181_2.md`). Judged 2024 to October 2026, already judged once in 180.2.
- **Starter named wrong: 12.2% before, 6.9% after** (−5.3, 95% [−8.6, −2.4], 1356 team games). Worse on unchanged games (2.45% vs 0.34%).
- **Margin miss, passer changed (147): 14.84 before, 14.72 after; close 13.90. No change (531): 12.07 before, 12.05 after.** All 678: 12.73 -> 12.68. None clearly different. Known the day before (108): 15.20 -> 15.02.
- **Passing yards: 73.4 before, 72.2 after** (squared −175 [−402, +59]): fails the bar, not wired. Attempts 9.0 -> 8.4, clearly better. Receiving yards no worse. Passer/receiver link .50 (usage) -> .36.
- New draft/age/experience prior: no margin gain, total clearly worse; out (dropped after seeing results).
- Wired, behind `PM_NFL_GAME_RATING` (OFF): start-model picks in `data/reference/nfl_game_ratings.json`, weeks 16-17.

## METHODS
Shrunk own value with a role prior (M2), one simulation (M6), week-block bootstrap; declared version reported beside the wired one.
LIBRARY: M2 - a sharper backup prior can leave margin flat and damage the total; naming who plays and moving the margin are separate measures.

## TO RUN
No box keys, no install. Weekly by hand: `sh 12_EXPLORATORY/nfl_passer_181/weekly.sh <data_dir>`.

## OPEN FOR THE WINDOW
- Change games: most of the gap is not the name. Next piece is a dated starter-announcement feed (`worst_changes.md`).
- Passing yards with a changed passer were clearly better on 19 rows: needs a test that can see it.
- Attempts and the link fix are ready but unwired (bar was yards); whoever prices pairs may want the link.
- `own_game.md`: weeks 16-17 at our centre vs the market's; 14 of 29 winners 5+ points apart.

## NOT VERIFIED
Injury rows not filtered by change time against kickoff; week 16 report status blank when built, week 17 not out; player test is 2025-26 only, 2,000 draws; `weekly.sh` assumes history is already in the data dir; box switch state not read back; `apply_passing` has no runtime caller.
