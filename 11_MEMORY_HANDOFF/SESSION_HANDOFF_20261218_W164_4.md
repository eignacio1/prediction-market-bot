# Session Handoff — 2026-12-19T04:25Z (W164.4)

<!-- session-meta
task_id: W164.4
tier: MICRO
timestamp: 2026-12-19T04:25:00Z
commit: ae5b286
one_line_summary: W164.4: NHL props shape test (451 games, PR #823) - mid not beaten; generic Poisson suffices, engine shape adds nothing
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: NHL goal/points shape scored on 227 clusters (result_w164_4.json @ ae5b286); no distance_to_optimum recompute
pattern_sweep: n/a (no defect fixed; gaps filed in handoff text)
surface_delta: 0
-->

**Strategic Decisions This Session:** None — implementation-only session.
**One thing pending:** merge #823 after #818 (W163.5); then run the TO RUN collection for 2025-26.
**Resume:** `cd 12_EXPLORATORY/nhl_props_shape && cat RESULT_W164_4.md`
**Deliverable:** `12_EXPLORATORY/nhl_props_shape/` (RESULT_W164_4.md, result_w164_4.json, collect/shape/engine/score). Report only; Kelly 0; PR #823.
**Result:** anytime goal/point: mid not beaten (engine +0.005 / +0.014 behind). Goals 2+: Poisson at the 1+ level equals the market. Points 2+/3+: Poisson −0.0018 [−0.0028, −0.0008] vs mid; engine shape adds nothing. No SOG series exists on Kalshi.
**Sample:** 451 of 1,465 games, 2026-10-15 → 12-18; selection 224, scoring 227.
**TO RUN (outside 16Z–04Z):** `cd 12_EXPLORATORY/nhl_props_shape && for i in 0 1 2 3; do python3 collect.py --budget-s 60000 --sleep 0.3 --shard $i/4 & done; wait; python3 score.py` (~1,014 games left; needs a 2026 store rebuilt to today).
**Depends on #818:** engine.py imports frozen.py + artifact (not in this PR).
**Gaps to file:** local NHL store ends 2026-11-02; Muse goalie files cover only 11-10→11-24, 12-01, 12-08 (142/227 games proxy); skater layer gives no scorer to OT/shootout goals.
**Not done:** stretch; 2025-26; assists/saves.
