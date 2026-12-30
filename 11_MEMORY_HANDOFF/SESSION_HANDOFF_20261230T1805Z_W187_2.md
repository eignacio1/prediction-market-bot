# Session Handoff — 2026-12-30T18:05Z

<!-- session-meta
task_id: W187.2
tier: STANDARD
timestamp: 2026-12-30T18:05:00Z
commit: 0eb5e319
one_line_summary: W187.2: football's missing-starter list filled and read by margin and player lines; new passer takes the lines; OFF
gg_touched: GG-2214
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: played 2026 games with a filled list, 240 of 240 in data/reference/nfl_who_is_out.csv (before: live ratings file week 16 6/16, week 17 0/16); D4 not restated
travelled: NFL second-price cells only, both switches OFF: margin and so sides, totals and pairs from the shared draws; receiver, back, tight end and passer player lines. Other sports can reuse the listed-out file and the empty-input check.
pattern_sweep: searched for an empty factor input read as a healthy team: fixed for the NFL list (RED line in nfl_store_staleness.py); other sports' inputs not swept
surface_delta: no new cron or service; with the switch in the file, the NFL injury snapshot job also refreshes the list; the scan hook shows one more line
-->

## RESULT
- List: before, week 16 had absences for 6 of 16 games and week 17 for 0; now 240 of 240 played games. Week 17 is reserve men only (no designations public on 12-30).
- Margin, 2,467 games walk forward: no term 12.956, today's sizes 12.907, one plain count 12.947, close 12.669. Declared B-A, squared: -1.01 [-2.18,+0.21], **unproven**. Today's sizes ship.
- Against snaps: 5,380 listed sure-out, 2 played. 2,304 regulars sat, 1,109 on no list (957 had left the team, 152 on it).
- Choices: MIA at GB wk15 18 of 84, LAC at MIA wk16 16 of 84, all player. LAC at MIA margin +0.45 to -1.79 (close -4.5). GG-2214 resolved in replay.
Sources: 12_EXPLORATORY/nfl_out_187/ (RESULT_W187_2.md, margins.json, list_check.json, TWO_GAMES.md).

## METHODS
M1, M2, M9, M10: walk forward with sizes from earlier seasons, point-in-time list against snap counts, no man counted twice (count replaced the term, never added). Checked: stale or empty input, benched passer kept, later-week change with no new date (found and fixed). Cause of the empty list: ratings built by hand on 12-25, nothing rebuilt or checked it.
LIBRARY: M2 - an empty availability input must be checked for age and fill, or it reads as a healthy team.

## TO RUN
1. `bundle_nfl_dry` after merge and deploy: the second price runs with the list on the server, writing to a temp folder only; read `game_rating_out` and the who_is_out lines.
No install, no order.

## OPEN FOR THE WINDOW
- Weekly ratings build is still by hand; without it a later-week passer change is dropped after 7 days. nfl_qb_change_dates.csv has no scheduled refresh either.
- The committed list turns the Mac scan RED after 7 days.
- Scan alarms outside this block: Mac storage RED (48 GB, 58 copies); MLB Games Cache Sync and Muse Live Refresh last failed.
- Edited outside the ownership row: v3_players, box_sources, store_staleness, injury_snapshot, scan hook, switches file, inventory files, one test allow list.

## NOT VERIFIED
Server run; server player list; reserve status 2017-2023; who throws does not change pass volume. Pre-existing failures on main: test_off_is_written_as_false, test_python_cache_of_a_retired_copy_goes_and_no_other. 198 tests cut by prepush.
