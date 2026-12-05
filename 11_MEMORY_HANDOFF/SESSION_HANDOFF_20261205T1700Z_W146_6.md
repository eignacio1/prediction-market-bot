# Session Handoff — 2026-12-05T17:00Z (W146.6)

<!-- session-meta
task_id: W146.6
tier: STANDARD
timestamp: 2026-12-05T17:00:00Z
commit: fe8c547
one_line_summary: W146.6: favoured-side leaf key challenger LEAF-KEY-FAV-FWD pre-registered, built, look-back run; v1 and frozen maps untouched, switches nothing
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D3 (pre-registered challengers), D5(b)
gap_delta: D3 +1 challenger (LEAF-KEY-FAV-FWD, PREREG ae42024); look-back 464 v1 leaves, 173 split, 20.0% of 279,345 rows relabelled (lookback_2026-12-05.json); none of it a verdict
pattern_sweep: key `leaf_key` = fav_price bin + YES-mid move, in retro_route.py; same key in v1 leaf_map.json, challenger_w141, leaf_map_v2, nhl_v2, nba_props_v2, mlb_2026_lookback; all frozen ones left untouched; sibling defect found in scripts reading only settled ledgers (see below)
surface_delta: 0 (one read-only box task leaf_key_fav_read, allowlisted; no cron, no service)
-->

**Trigger:** block complete. PR #725 (draft until CI green). Not merged at write time.

## Strategic decisions this session
None by the operator. Judged n is per (leaf, arm) position-games; forward start 2026-12-05T16:42:15Z.

## What changed
- `quant/leaf_key_fav.py`, box task `leaf_key_fav_read` (peak RSS 50.3 MB on Mac), 13 tests, PREREG (committed before code), doctrine row, LOOKBACK md + json.
- Split table: 173 of 464 v1 leaves split; 20.0% of rows relabelled; per-market-type table in LOOKBACK md.
- Earned leaf `NFL|NFL_SPREAD|T3|4|down`: 207 rows, 70 games, all NO-favoured, so it becomes `...|4|firmed` with the same members. Mixture sits in bins 2-3; intervals overlap, nothing separated (descriptive).
- **Moneyline is NOT exactly unchanged:** 42 of 7,018 rows NO-favoured (both tickers quoted under 50c), 9 relabelled (0.13%).

## NOT verified
- Forward mix of the earned leaf (rows 11-12 to 12-05 are LEAF-MAP-FWD's, not read; a counts-only favoured-side tally there would answer it).
- The W110.5 corpus is not local: look-back is on the Mac evidence copy (279k rows, not 106k); row counts differ from v1 fit_rows.
- Box run not done (needs merge, deploy_truth_read, then the request); Linux memory unmeasured.
- Mac copy's settled ledgers hold one row per ticker (moves all "na"); the box's must be multi-row, not checked.
- LEAF-MAP-FWD doctrine row says "fav 65-80c"; bin 4 is 80c+. Not edited (another window's row).

## One thing pending
Merge #725 on green CI, request deploy_truth_read, then leaf_key_fav_read; operator window records any looks in LOOKS.json.

Resume: `cd PM-worktrees/20261205T163854Z-w146-6-leaf-key-fav && gh pr checks 725`
