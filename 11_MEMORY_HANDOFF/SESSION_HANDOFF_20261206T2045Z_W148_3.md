# Session Handoff — 2026-12-06 (W148.3: NFL v3 credited in D1, connector pre-registered)

<!-- session-meta
task_id: W148.3
tier: STANDARD
timestamp: 2026-12-06T20:45:00Z
commit: see PR #738
one_line_summary: NFL engine v3 credited in D1 (matchup, weather); H-DEPTH-NFL-V3-1 pre-registered and a logged-only nfl_v3 router field wired behind PM_NFL_V3_SPLITS (OFF); PR #738 merged
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NFL, D5(b) NFL
gap_delta: D1 NFL {personnel, team} -> {matchup, personnel, team, weather} (distance_to_optimum.py); D5(b) NFL 18 applied of 27, unchanged
pattern_sweep: models/ is gitignored, meta needs git add -f; only tests/test_w142_2_nba_pam_inputs.py pins LOGGING_KEYS (updated); 12_EXPLORATORY scripts must write via safe_out
surface_delta: 0
-->

## Strategic decisions
None. (Key `PM_NFL_V3_SPLITS` pre-committed OFF; window turns it on after a memory read.)

## What changed
- D1 credit: `models/nfl_board_v3_meta.json` (built from code) + manifest entry.
- PREREG `12_EXPLORATORY/nfl_v3_splits/PREREG.md`; `decision_trees/nfl_v3_splits.py`; carry file written by the v3 stage; router row/orders/v3 ledger byte-identical key on/off.
- D5(b) does not move (N22/N23 already applied). Judged n 387/619 (5c), 1,074/1,718 (3c); earliest tercile leaf end of 2030 season.
- Tests: full suite 7,424 passed; my 1 failure fixed; 2 collection errors are local Python 3.9 `tomllib`, CI 3.11 passes.

## Not verified
Nothing ran on the box; live game-key agreement; shift-leaf shares; no scorer; pooling does not read `nfl_v3`; no seat row added.

## One thing pending
PR #738 merged (squash, guard fixed by regenerating the gap index). Window: read memory, then turn `PM_NFL_V3_SPLITS=on` in `deploy/demo_fill.env`. Box reads `deploy_truth_read`, `distance_read` requested after merge.

Resume: `gh pr view 738; git log origin/main --oneline -5`
