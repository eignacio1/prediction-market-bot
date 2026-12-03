<!-- session-meta
task_id: W137.6
tier: MICRO
timestamp: 2026-12-03T02:12:00Z
commit: 54611a8
one_line_summary: W137.6: PRIZE row in distance_to_optimum = $163/day [-213, 539] at $10k from real fills, 0/54 cells judged; ceiling is not a sizing rule
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION, PROOF
gap_measure: E2 (by arm x sport), P1
gap_delta: 11-20 ceiling ~$1,300/day -> PRIZE $163/day [-213, 539] spans 0, cells judged 0/54 (results/20261203T012825Z_capacity_read.md)
pattern_sweep: grep capacity_read results parsers (distance_to_optimum parse_capacity) -> fence regex failed on the real box file, fixed in #663; no other reader of that file
surface_delta: 0 (read-only box output grew; no new component)
-->

# W137.6 handoff — prize per arm x sport from real fills

**Strategic decisions:** None — implementation-only session.

**PRIZE:** $163/day [-213, +539] at $10k, spans 0, cells judged 0/54. Kelly 0; ceiling, not a sizing rule. Source `results/20261203T012825Z_capacity_read.md`.
**Top 5 by capacity (contracts/day):** NBA spread T3 FADE 1,130 · NBA spread T2 MOMENTUM 580 · NBA team-total T3 MOMENTUM 221 · NBA spread T2 FADE 187 · NBA game-total T2 MOMENTUM 179. Tables: `12_EXPLORATORY/capacity/RESULT_FILLS_W137.md`.
**Changed:** `capacity_read.py` runs `fill_join.run` itself (no records cache) and adds `fills`; `capacity_ceiling.py` uses filled net x measured fill rate; PRIZE row + fixture test in `distance_to_optimum.py`. Merged #659, #663.

**Not verified:** `fill_join_read` result not back (per-book check vs #608 not done); net is pooled per arm x sport; NHL/NFL rows rest on 2-13 fills; `capacity_table.json`/`ceiling.json` not refreshed; judged n taken from PREREG, not re-derived.

**One thing pending:** read the `fill_join_read` result, then refresh the capacity JSONs.
**Resume:** `git fetch origin main`; read RESULT_FILLS_W137.md.
