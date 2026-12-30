# Session Handoff — 2026-12-29T04:30Z

<!-- session-meta
task_id: W185.4
tier: STANDARD
timestamp: 2026-12-29T04:30:00Z
commit: e5e797ce
one_line_summary: W185.4: NBA game and player gains run as one, bar met on a Mac; Kalshi errors no longer drop a series silently
gg_touched: GG-2208, GG-2210, GG-2211
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, PLUMBING
gap_measure: D4
gap_delta: none live (PM_BOARD_SECOND_PRICE is OFF); held out, player points squared error 47.77 to 41.18 in the second price (12_EXPLORATORY/nba_as_one_185/TOGETHER.json)
travelled: once on, every NBA total, team total, player and parlay leg reads one draw; the series retry serves NFL and NHL; saved rows carry bundle_switches. Next: the near-start runner should read the same bundle.
pattern_sweep: broad except-and-break in the board market read (both passes share it); "ok" with every row errored fixed in both run_sport and run_second
surface_delta: 0
-->

## RESULT
Bar met. PM_NBA_TRIES added to deploy/board_switches_184.env. Over 184.2's three, squared error: points 47.77 to 41.18, rebounds 6.99 to 6.77, assists 4.04 to 3.90, threes unchanged. Clash: pace follow costs rebounds .009 against tries alone; left on. Full path on the server's runner, this Mac, 12-28 slate: 1,556 rows a pass, 1,328 priced and anchored, 0 errors; peak 283.5 MB (cap 300). Series lost: 16 of 34 NFL before (W184.2), 0 of 35 NBA after. No choice changed (all NO_BET). One real miss: Jokic 20+ points .617 to .390 (book .75/.77). Detail: 12_EXPLORATORY/nba_as_one_185/RESULT_W185_4.md.

## METHODS
Paired ablation on the same held-out rows, one declared bundle, date-resampled intervals; cumulative switch replay on saved quotes. Checked: double counting (pace, minutes), inert switches, errors reported as success.
LIBRARY: nothing new.

## TO RUN
1. bundle_nba_dry: the server writes both prices, under 300 MB, with series asked / got / lost. No install.

## OPEN FOR THE WINDOW
TRIES adds about 31 MB to the second producer; 16.5 MB of room on the Mac. Pace follow with tries: keep or drop.

## NOT VERIFIED
Server. NFL and NHL retry run live (tests only). Series counts on the replay (quote step left out). Why season shifts says no out list while one is listed. prepush NOT CLEAN: test step over 1200 s (Mac load ~125); pushed on Earl's go. One test_generate_project_state route test failed here; not checked against main.
