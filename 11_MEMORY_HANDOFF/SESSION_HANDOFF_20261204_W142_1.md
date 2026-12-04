<!-- session-meta
task_id: W142.1
tier: STANDARD
timestamp: 2026-12-04T17:30:00Z
commit: 697b26d
one_line_summary: W142.1: NFL passing-yards T1 flipped to SHADOW (rows already live); NFL combo T1/T2/T3 pre-registered, band-tagged, GG-2045 fixed in code, left NOT_IMPLEMENTED until the cron is installed
gg_touched: GG-2045
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH
gap_measure: B1 registered cells logging (+1 now: nfl_player_pass_yds T1; +3 on install of nfl_combo_shadow_install), B4 (NFL parlay family on install)
gap_delta: B1 +1 now (72 -> 73 by the registry count after the SHADOW total 71 -> 72); +3 pending the install
pattern_sweep: load_week_stats read every parquet column (150) - only the combo path and fit scripts call it; combo path now passes columns. Schedule-has-lines assumption: only nfl_combo_shadow affected (GG-2045).
surface_delta: 0 (cron already registered, paused; one registry flip, one prereg, one seat line)
-->

# Handoff W142.1 - NFL combo T1/T2/T3 + passing yards T1

## Strategic decisions
None new from the operator. Logged: passing yards T1 SHADOW; EXP-NFLCOMBO-003 pre-registered (PREREG_BANDS.md); combo cells left NOT_IMPLEMENTED.

## Changed (PR #699, squash 697b26d, CI green)
- `nfl_player_pass_yds` T1 -> SHADOW. Box read 12-04: 6,488 snapshot rows, 5,857 with model_p, pre24h = T1 window.
- `nfl_combo_shadow.py`: GG-2045 fix (box schedule + Kalshi ladder lines + frozen library), `band` and `line_source` on rows, window 24 -> 48 h.
- `player_layer.load_week_stats(columns=)`: local RSS 813 -> 363 MB (full replay 434 MB, tracemalloc on).
- Replay 12-04: 4,232 combos, 12 games, 338 fully priced, all no_bet (no quotes), band None (kickoffs 49 h out).

## Pending
Operator approves `nfl_combo_shadow_install` by name after a box memory read (434 MB vs ~600 MB free). Then flip the three combo cells the turn the first row lands. GG-2045 stays OPEN until then.

## Not verified
Box run, box RSS, in-band rows (first chance 12-06 slate), full-suite deploy_truth_read after the box pulls 697b26d (box HEAD was 6fd51c4f at 17:28Z).

Resume: read PREREG_BANDS.md, check the box for COMBO_SHADOW/NFL_SAME_GAME_COMBO.jsonl.
