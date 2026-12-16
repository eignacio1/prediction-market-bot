# SESSION HANDOFF W159.4 (2026-12-15) - NFL combo + NFL multigame + NBA multigame switch-on package
<!-- session-meta
task_id: W159.4
tier: STANDARD
timestamp: 2026-12-16T01:30:00Z
commit: cdbb589
one_line_summary: W159.4: pooled PREREG DRAFT (H-COMBO-POOLED-1), fixture memory per runner, one read-only readback task, three prepared patches (never applied); nothing switched on or run on the box
gg_touched: GG-2081 opened; GG-2078 untouched (NHL multigame moved to Wave 160)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4 (parlay families logging): 0 now; +3 once the window flips S1, S2, S3
gap_delta: 0 (built, not switched on)
pattern_sweep: grepped tests/ for demo_fill.env, PM_MULTIGAME_COMBO, nfl_combo_shadow, nfl_multigame, RUNTIME_REGISTRY, box_tasks, combo_shadow (88 files): 3 broke under patch 03, fixed in the patch
surface_delta: 0 (one allowlisted read-only box task + one script + tests; the three flips are prepared, not applied)
-->

## Strategic decisions
None taken; the window approves the PREREG draft by name. DECISION_LOG row appended.
## Done
PREREG draft, `switch_on_nfl/` package (memory, readbacks, patches 01-03), read-only task `nfl_pot_of_gold_readback`, GG-2081. PR #793.
## Read first
NFL strata expected to add ~0 / ~3-7 scored slate-days by 01-10; the verdict is NBA's. Same-game writer is the memory risk (~363 MB vs 252 MB box low).
COMMON_RULES lists 159.4 as NHL multigame; I built the issued NFL/NBA block.
## TO RUN (window)
`nfl_pot_of_gold_readback` after each flip's first game day; `state_sizes_read` before the same-game flip.
## Not verified
Any box number, player layer, NBA draws; re-run `git apply --check` after #786 lands; tomllib tests not collectable locally.
## Resume
PR #793 merge on green CI, then window approves the PREREG and flips one per green evening.
