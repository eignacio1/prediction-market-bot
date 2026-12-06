# Session Handoff — 2026-12-05T22:15Z

<!-- session-meta
task_id: W147.1
tier: STANDARD
timestamp: 2026-12-05T22:15:00Z
commit: 3fafb69
one_line_summary: W147.1: D6 NBA props layers 3-5 read their own evidence; layer 4 +6 cells, layer 5 stays 0; PR #735 awaits merge.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6 (NBA props per-layer counts)
gap_delta: fixture only: props layer-4 cells 0 -> 6, layer 5 0 -> 0, wired unchanged (tests/test_w147_1_props_d6_layers.py); box before/after NOT yet read
pattern_sweep: grep d6_layers/layer5_net/stump_root consumers in scripts/ (distance_to_optimum, d6_trace_read, web_dashboard take d6_layers output unchanged; props_map_doc defaults None). Found CI ledger-read allowlist hit on my own json.load, marked.
surface_delta: 0
-->

**Trigger:** operator-initiated. **Last commit:** `3fafb69` on branch `w147-1-props-d6`, PR #735 (draft), NOT merged.

## Strategic Decisions This Session
Props layer 5 stays uncredited (no profitable armed leaf); POINTS excluded; layer 2 untouched. Logged in DECISION_LOG.

## What changed
- coverage.py: props_leaves_by_cell adapter + props_map_doc in d6_layers (layers 4/5).
- d6_read.py: layer 3 from prop_split_kept; props skip-reason counter; props_cells block.
- 7 new tests; 266 related pass; CI `test` green, `guard` red (stale gaps-by-arm index, also red on main, W147.5's).

## NOT verified / not done
- Box before/after per-layer counts, and the skip-reason breakdown behind props_credit [] (needs d6_read on the box after merge).
- Item 3 (pam_player_x_opp logged field) not built; threes have no PAM split.
- Block's "NBA [13,...]" is the NFL row; NBA layer 1 = 24 in the 12-05 07:46Z read.
- Old branch w120-2-candidate-arms is 1,241 commits behind main; unmerged W137.2/W139.2/W142.5 commits there were already on main.

## One thing pending
Operator: merge #735 over the red guard, or wait for the index fix. Then deploy_truth_read + d6_read.

## Resume
`cd PM-worktrees/w147-1-props-d6 && gh pr checks 735`
