# Session Handoff — 2026-12-29T03:01Z

<!-- session-meta
task_id: W185.2
tier: STANDARD
timestamp: 2026-12-29T03:01:58Z
commit: 649142f7
one_line_summary: W185.2: our NBA prop price adds 0.00c to where we wait; simple rule shipped as a choices file, PM_REST_TREE OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6
gap_delta: none - 0 of 200 answers move on a 3-point price change (12_EXPLORATORY/rest_choices_185/steps.json)
travelled: nowhere - no cell decides differently; the four NBA prop T2 cells have the simple rule as a file behind PM_REST_TREE OFF; next: 185.3 asks the same questions, 185.1 can judge all four stats on new games
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Our price adds **0.00c** per listed market over stat and spread (16,844 markets, 1,095 games, held out by date; `12_EXPLORATORY/rest_choices_185/RESULT_W185_2.md`). Shuffle: median 0.00c, nothing to remove. 14 leaves (15 with sure and hours), all gap leaves taking their parent's value. Answers that move on a 3-point change: 0 of 200. Tree as declared against the simple rule: +0.13c [-0.05, +0.33], not clear. Overs do not pay, even with our price 8c above (-0.02c [-0.53, +0.48]). One night (2026-04-12, 133 markets): the file and the simple rule differ on 0.

## METHODS
M3 replayed resting orders, worth per order sent; M4 nested partial pooling with six date blocks, game-clustered errors, shuffle null. Checked: orders unfilled counted as 0; both halves; price-level and star controls; no pooling (added after the first look: our gap then loses 0.39c).
LIBRARY: M4 - a split that only pays unpooled or only pooled is the question to print; run both.

## TO RUN
Nothing. No box key, no install. `PM_REST_TREE` is OFF and no runner calls it.

## OPEN FOR THE WINDOW
- Resting all four stats beat points and threes alone by +0.20c per listed market [+0.01, +0.39]; same season, barely clear, does not use our price. A candidate for 185.1's new games.
- SPEC named S3 as the shipped tree, the block's step rule makes it S1; both end at the simple rule.
- `load_choices` globs `nba_*.json`, so `rest_choices/nba.json` is loaded directly.

## NOT VERIFIED
Server; a live row with the switch on; queue position and size; `v2` lacks 184.4's tries term; same season that found the arm. `tests/test_asset_registry.py::test_off_is_written_as_false` fails on origin/main too.
