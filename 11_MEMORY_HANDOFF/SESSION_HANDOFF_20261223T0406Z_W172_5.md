# Session Handoff — 2026-12-23T04:06Z — W172.5

<!-- session-meta
task_id: W172.5
tier: STANDARD
timestamp: 2026-12-23T04:06:00Z
commit: 52aa628
one_line_summary: W172.5: price move, filters, engine prob can move NBA routes; engine_delta cannot; path_trace + split_net (OFF), PR 874
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, PLUMBING
gap_measure: D5, D6
gap_delta: none (no D5/D6 count recomputed; a default-OFF logging wire and a trace script)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +1 read-only box key, +1 default-OFF switch
-->

## RESULT
Source: 12_EXPLORATORY/route_ablation/RESULT_W172_5.md (71,929 NBA rows, 314 games, map v1; outcome never loaded; PR #874). Routes moved at the largest setting:
- **Can today:** price move 26,998; filters (spread, total only) 8,793 when all removed; engine probability ±5c 9,686 (MODEL_FADE leaves only); spread/book 7,669. Prop splits: yes on NBA_PLAYER_* (code read), count not measured.
- **Only with a switch** (`PM_LEAF_MAP_VERSION=v1+nba_depth`, a logged candidate): net_rating 1,310; shotzone 1,340; pace_prod 101.
- **Cannot:** engine_delta, move_1h, tier, t3, home_road_gap, rest, density, rotation_out, lineup_status, ref_crew, PAM leaves, availability.py, nba_refs.py, game_routes.py (reasons in the result table).
- Filter splits decide 51% of armed spread routes (3,940/7,691), 11% of armed totals (626/5,546).
- Wire: `PM_SPLIT_NET` logs the chosen arm's held-out net on a split override. Off: byte-identical (test).
- MISSING on the game-total path: net (split override with switch off, or map arm without a test net); order and fill on rows with none stored.

## METHODS
M5 replay, one input at a time, against the same rows' baseline routes; M2 for input meaning. Checked: frozen rows (no outcome loaded, results SEALED), reference = same rows. Not controlled: interactions, synthetic band timing, baseline model_p = mid.

## TO RUN
1. `path_trace_read` (after #874 merges; outside 16Z-04Z): shows on 20 finished NBA decisions which layers the box actually holds. No install.

## OPEN FOR THE WINDOW
- Turning `PM_SPLIT_NET` on is a switch decision; it changes logging only.
- The wire edited shadow_route.py and running_inventory.py, outside the 172.5 ownership list.
- D6: winner family never arms (leaves thin or not in map), so its depth and filter inputs cannot act.

## NOT VERIFIED
Box trace not run; prop route counts not measured; live engine probabilities not replayed; split nets have no interval. tests/test_silent_arms_coverage.py and test_w143_5_disk_rate.py do not collect on local python 3.9 (no tomllib).
