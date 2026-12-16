# SESSION HANDOFF W159.4 (2026-12-15) - NFL combo + NFL multigame + NBA multigame switch-on package
<!-- session-meta
task_id: W159.4
tier: MICRO
timestamp: 2026-12-16T01:30:00Z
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

## Done
- `12_EXPLORATORY/pot_of_gold/PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED.md`: one DRAFT for the window to approve by name. Modal outcome first (coverage only, P ~ 0.9). Supersedes #786's pooled draft if approved. HYPOTHESIS_DOCTRINE row added.
- `12_EXPLORATORY/pot_of_gold/switch_on_nfl/`: `SWITCH_ON_PACKAGE.md` (order, memory, readbacks, costs, not verified), `measure_memory.py` + `memory_fixture.json`, `patches/01..03` (apply in order after each box step reads back green).
- `scripts/nfl_pot_of_gold_readback.py` + box task `nfl_pot_of_gold_readback` (read-only, counts and memory, 120 MB cgroup) + test.
## The finding to read first
The NFL strata are expected to add ~0 (same-game) and ~3-7 (multigame) scored slate-days by 01-10 (quote share 0.1-0.25% x priced share, derived). The pooled verdict is the NBA stratum's. The NFL flips are coverage and next-season, not a verdict this year. S1 is also the memory risk (~363 MB with the player layer vs a 252 MB box low) and has no daily byte cap (GG-2081).
## Common-rules mismatch
COMMON_RULES_W159 file ownership lists 159.4 as NHL multigame + an addendum beside #786's PREREG; the issued block is the NFL / NBA package. I built the block as issued; NHL stays GG-2078.
## TO RUN (window; I filed none)
- `nfl_pot_of_gold_readback` after the first game day of each flip, beside `nfl_combo_shadow_readback` / `nfl_multigame_combo_shadow_readback` / `nba_combo_shadow_readback`.
- `state_sizes_read` before flipping S1 (disk).
## Not verified
Any box number; the player layer's footprint here; the NBA draws; patches were made on origin/main + #786 merged (re-run `git apply --check` after #786 lands); two registry-reading tests need `tomllib` and could not be collected on this laptop's Python 3.9; the full guard set was not re-run after the patch-03 fix (the three fixed files were: 107 passed).
