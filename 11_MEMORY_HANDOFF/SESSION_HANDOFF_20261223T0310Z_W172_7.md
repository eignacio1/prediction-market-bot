# SESSION HANDOFF — 2026-12-23T03:10Z — W172.7 box clean-up

<!-- session-meta
task_id: W172.7
tier: STANDARD
timestamp: 2026-12-23T03:10:00Z
commit: ec6ed1c
one_line_summary: W172.7: smaller box jobs, lock lines, in-play traps, MLB W160.3 landed; 280 MB bar projected not met
gg_touched: GG-1773, GG-1774, GG-2030, GG-2059, GG-2080, GG-2085
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING, DEPTH
gap_measure: PLUMBING (RUNNING R1 / R2; D4 for MLB)
gap_delta: none measured on the box; MLB engine stage code landed default OFF (RESULT_W160_3.md)
pattern_sweep: flock -w in deploy/ -> 2 lines, both fixed, test covers new ones; load-before-due in nba live/v2/v3, NHL staked, NFL pregame; capture files counted as rows -> NHL in-play has none
surface_delta: 0 running; +1 allowlisted box task (nfl_inplay_switch_install), not run
-->

## RESULT
**The bar is not met.** Projected from the 12-22 box samples, hours still under 280 MB: 00Z ~276 (game due), 01Z ~224 (game due), 02Z ~241-275, 04Z 240. Not measured on the box.
Fixtures: thin capture 87 -> 66 MB, dashboard 141 -> 84 MB, both byte-identical. A runner pass with nothing due stops at import.
W160.3 landed: engine prices 2026 totals about 7 points low and batter props about 3 points high (GG-2085). Current MLB arrays identical to main (120 of 120). 621 MLB / board tests passed.
GG-1773 and GG-2059 resolved. Detail, including H-INPLAY-NFL-1: `04_EXECUTION/MEMORY_W172_7.md`.

## METHODS
M9: peak memory on Mac fixtures, page / line streaming, lock behaviour. Checked: Mac figures are labelled, not box; two heavy jobs at once (not cured); no new price-archive reader; no cap borrowed from a money constant.

## TO RUN
1. `mem_sample_read`, a day after deploy, after an NBA + NHL evening: tests the hourly projection.
2. Count `BIG_LOCK_TIMEOUT` lines for 00Z-02Z (no box key for this yet): tests why big jobs still overlap.
3. Installs, each only with approval by name, on green: `nba_engine_v3_cron_uninstall` then `_install`; `nba_engine_catchup_uninstall` then `_install`; `nfl_inplay_switch_install` after the stage-1 patch.

## OPEN FOR THE WINDOW
- Next cuts for the failing hours: NBA player points (171), NHL staked on a due pass (139), thin capture, ride board.
- PR #800 is superseded by this PR; close it.
- In-play: stage 3 needs to be on by about the 12-27 slate to reach 40 games this season (estimate).
- `box_tasks.py` and its test sit outside the ownership table (installer half of the prepared patch). 172.8 is claimed and may touch shared files.

## NOT VERIFIED
Box memory, box crontab contents (that the two lock lines sit in the installers' blocks), dashboard restart on deploy, API-Sports, the Kalshi price join for MLB.
