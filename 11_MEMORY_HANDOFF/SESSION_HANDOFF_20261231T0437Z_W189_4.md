# Session Handoff — 2026-12-31T04:37Z

<!-- session-meta
task_id: W189.4
tier: STANDARD
timestamp: 2026-12-31T04:37:00Z
commit: 729b3260
one_line_summary: W189.4: NBA team minutes held to 240 before pricing; with the trim, points miss -0.91 on 2025-26; built OFF
gg_touched: GG-2221
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA)
gap_delta: none running (OFF). Offline 2025-26, rule+trim: points squared miss 41.80 to 40.89 (12_EXPLORATORY/nba_minutes_189/JUDGE.txt)
travelled: nothing decides differently while OFF. On, 12-28 late pass: NBA points/rebounds/assists/threes, 99 side changes in 764 rows, 0 arm changes; CBASSEY28-15 44.6c YES to 22.1c NO; 15 of 16 pairs move 1c+. Next: production-list night, then football carries
pattern_sweep: "a team's parts guessed alone, never held to the team total" checked in NFL carries (12_EXPLORATORY/nba_minutes_189/FOOTBALL.txt): same cause, over-97 teams hand out 105.7; not built. Other sports not swept
surface_delta: 0
-->

## RESULT
2025-26, judged once, `PM_NBA_TEAM_MINUTES` + `PM_NBA_TRIM_CENTRE` against today, squared miss, 90% interval (`JUDGE.txt`):

| | Minutes | Points | Rebounds | Assists | Threes |
|---|---|---|---|---|---|
| all | -1.40 | -0.91 [-1.19, -0.65] | -0.04 | -0.05 | -0.01 |
| stars | -3.30 | -0.95 [-1.59, -0.34] | -0.05 | -0.02 | +0.01 |

- Cause, over-240 teams (79%): listed men who did not play +57.5, unlisted men -37.9, wrong minutes -1.3.
- Stars 20+/25+/30+: happened 57.9/35.6/18.4; today 51.8/30.2/15.5; on 55.6/33.8/18.0 (mostly the trim).
- 2026-27 check: the rule adds -0.06 [-0.23, +0.12] over the trim, nothing measurable.
- Peak memory, 12 games: 222.8 to 210.2 MB and 216.6 to 216.3 MB.

## METHODS
Cause split, then a list-size and role-weighted rule fit on 2021-22 to 2024-25, one judge on 2025-26, bootstrap by game. Checked: double-counting absences, minutes moving without means, season leakage. Departures are in `RESULT_W189_4.md`.
LIBRARY: M2 - hold a team's parts to its total only after removing men who will not play, and reserve what unlisted men take.

## TO RUN
No box key. `PM_NBA_TEAM_MINUTES=on` and `PM_NBA_TRIM_CENTRE=on` in `deploy/board_switches_184.env`, after one night judged on production's lists.

## OPEN FOR THE WINDOW
- The live NBA path tries the league's injury report PDF whenever no copy is cached. My first slate replay did this (at least 16 requests returned a file; nothing saved), against the block's no-pull rule. CLAUDE.md says no source is permitted. Decide whether that code stays.
- Switch-on is yours to call.

## NOT VERIFIED
- No night judged on production's own list (the block asked for one).
- No game after 12-27, box memory or Kalshi comparison.
- Prepush: two tests fail on origin/main too: `test_asset_registry.py::test_off_is_written_as_false`, `test_copies.py::test_python_cache_of_a_retired_copy_goes_and_no_other`. 204 reader-module tests were cut.
