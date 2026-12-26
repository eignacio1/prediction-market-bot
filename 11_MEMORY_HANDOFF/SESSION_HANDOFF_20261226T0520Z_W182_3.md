# Session Handoff — 2026-12-26T05:20Z

<!-- session-meta
task_id: W182.3
tier: STANDARD
timestamp: 2026-12-26T05:20:00Z
commit: 4a4c05b
one_line_summary: W182.3: shipped NFL layer passes 8/8 links, nothing changed; own-centre second price built, switch OFF, 3,757 rows replayed
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NFL)
gap_delta: none running (both switches OFF); built: a second NFL price from our margin, 3,757 replayed rows (12_EXPLORATORY/nfl_182/own_centre_wk16.csv)
pattern_sweep: n/a (no defect fixed on a live path)
surface_delta: 0 (no new cron or service; one new log directory, written only when PM_NFL_OWN_CENTRE is on)
-->

## RESULT
Full record: `12_EXPLORATORY/nfl_182/RESULT_W182_3.md`.
- **Links, bar met:** the layer the server runs passes 8 of 8 on 2024-25; before and after are the same table, singles moved 0. All eight pooled, games beat multiplying by -0.00061 [-0.00104, -0.00018] log loss. GG-2189's two numbers belong to the old `w166_2_nfl_a` correction, which no pricer reads.
- **Our centre, bar met:** 3,757 rows, 12 games, all `ok` (week 16 replay). Challenger ledger byte-identical off and on. Peak memory +4.1 to +5.3 MB (limit 10).
- **Switches, both OFF:** `PM_NFL_OWN_CENTRE`, `PM_NFL_STARTER_FIX`.
- **Starters add-on:** margin miss 12.711 to 12.717; start only 12.682 to 12.692; mix unchanged.

## METHODS
M6: measured the joint on the shipped layer first; tried a shared target / carry split, order only, singles held; every version pushed another link out, so none kept. M1: singles held. M7: reweighted the same games, effective count on every row (under 200 reads `thin`). Fit 2021-23, judged once 2024-25, errors clustered by game. Failure modes: team factor too strong; our total sold as information (total stays the market's); far-from-market reweighting.
LIBRARY: M6 - measure the joint on the layer that ships before building a fix.

## TO RUN
No box key, no install. Turning on `PM_NFL_OWN_CENTRE` in the challenger job's environment starts the logging.

## OPEN FOR THE WINDOW
- Switch on or not. Until it is, this changes nothing the bot does (operator 17:49 PT: finished means the bot's decisions changed).
- GG-2189: true of `w166_2_nfl_a`, not of the shipped layer; its close condition is your call. Not edited.
- Playoff games write `no_rating` until the ratings file holds weeks past 17 (GG-2184).
- The challenger's default 4,000-row cap prices only part of a full slate; our rows cover only what it priced.
- ASSET_REGISTRY row `nfl_own_centre` added (shared file).

## NOT VERIFIED
Linux memory; the server's pandas version (pandas 3 yields NaN player names, so the roster would silently be empty); a live run; link history without weather or matchup inputs; playoff games in the link numbers; link sim re-run with corrected starters. Prepush: 99 tests of modules reading a changed file were cut by its limit; two files do not collect on this Python (test_silent_arms_coverage, test_w143_5_disk_rate); `test_project_served_with_back_link_and_cached` also fails on origin/main here.
