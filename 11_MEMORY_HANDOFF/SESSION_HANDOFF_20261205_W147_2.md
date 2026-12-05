# W147.2 handoff — candidate `map_arm` logging (GG-2057) — PR #736 (MERGED 2026-12-05)
<!-- session-meta
task_id: W147.2
tier: STANDARD
timestamp: 2026-12-05T22:10:00Z
commit: 0410fdf
one_line_summary: W147.2: candidate blocks log map_arm (the map's own arm); readers score it; merged PR #736; per-candidate counts still need a box read
gg_touched: GG-2057 (fix in PR #736, not resolved until merged)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: none (no measured count yet; contaminated-row counts need map_arm_contamination_read on the box after merge)
pattern_sweep: grep router_candidates / rec.get("arm") in src/ scripts/ tests/ -> 5 readers fixed (candidate_arms_read, weekly, leaf_map_v2_forward, web_dashboard; nhl_depth_recount does not read arm; props_arm_orders left by design); docs/PREREGs not swept line by line
surface_delta: 0 (one read-only box task allowlisted, no cron/service)
-->

**Purpose / measure:** PROOF (P2). A challenger's forward evidence must be its own arm.

## Done
- `router._route_leaf` now exposes `arm_map`, `side_map`, `arm_after_filter`, `arm_after_depth`, `filter_overrode` on `Route` (logging only; routing unchanged).
- `shadow_route.candidate_fields` logs, per candidate: `map_arm`, `map_side`, `filter_split_overrode`, `arm_after_filter`, `arm_after_depth`. The legacy `arm` stays (post-override) so old readers do not break.
  - Map-pure candidates (router_v2, nhl_v2, mlb_2027, nfl_splits, nfl_playlevel, nhl_depth, leaf_challenger_w141): `map_arm` = the map's arm with no override.
  - `nba_depth`, `nba_props`: second `route()` with only the live filter split stripped, so their own depth / prop override is kept.
- New `decision_trees/candidate_arm.py` (`own_arm`, `is_legacy`, `split_overrode`). Readers fixed: `candidate_arms_read.py` (also counts legacy rows and split-override rows), `evidence/weekly.py` `_slim`, `quant/leaf_map_v2_forward.py` (frozen artifact still decides; new rows' `map_arm` is cross-checked against it), `web_dashboard.py`.
- `props_arm_orders.py` NOT changed (order-path reader, GG-072 consumer list; stays on the post-split arm). v1 `route_row` block is byte-identical on/off (test).
- New read-only box task `map_arm_contamination_read` (allowlisted in `box_tasks.py`).

## Readers I did not change
- `nhl_depth_recount.py` reads only `split_leaves` / `expected_starters` from `router_candidates.nhl_depth`, never `arm`: no fix needed.

## Contaminated rows (step 3) — NOT MEASURED HERE
No shadow ledgers on this Mac. The only count in hand is GG-2057's: challenger 93 of 1,052 rows (90 RIDE, 3 MOMENTUM from an all-NO_BET map), box read 2026-12-05T17:03Z. Per-candidate counts need `map_arm_contamination_read` on the box after merge + deploy (it reports `legacy_arm_ne_artifact`, an upper bound; for nba_depth / nba_props part of that is their own override).
Scorer exclusions to apply (no frozen PREREG edited; window logs any deviation in DECISION_LOG): for every candidate score legacy rows (no `map_arm`) only through the frozen artifact by leaf id, or exclude legacy rows whose logged arm != artifact arm; score new rows on `map_arm`. For nba_props the PREREG's order eligibility (`prop_split_applied`) is unaffected. I did not re-read each candidate's PREREG line by line.

## Not verified
- Merged on local tests only (no CI on the branch); local run: 666 related tests pass, 2 collection errors (`tomllib` missing on this Mac's Python 3.9, same on main).
- `deploy_truth_read` not run (needs the box); `map_arm_contamination_read` not yet run on the box.
- Dashboard JS/body not exercised; only the Python reader.
- Old branch `w120-2-candidate-arms` (local checkout) is far behind main; worked in a worktree off origin/main.
