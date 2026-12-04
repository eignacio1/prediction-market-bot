# Session Handoff — 2026-12-04T01:05Z (W139.2)

<!-- session-meta
task_id: W139.2
tier: MICRO
timestamp: 2026-12-04T01:05:00Z
commit: a3ccec1
one_line_summary: W139.2 answered GG-2022: export dropped held-out game counts on unscored leaves; fixed export, arms byte-identical, frozen map untouched.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6 layer 5
gap_delta: what-if only, file rules: NBA_SPREAD T1 and NHL_GAME_TOTAL T1 4->5 layers; wired 0->0 (retro_route results.json vs frozen leaf_map.json @ a3ccec1). Box D6 not re-run.
pattern_sweep: grep export_leaf_map / test_n_games / heldout in src scripts tests -> only coverage.py:241 and d6_trace_read.py read it; no arm path reads it. No other writers found.
surface_delta: 0
-->

**Last commit:** `a3ccec1` on `w120-2-candidate-arms` — NOT merged, NOT pushed (shared tree, many unrelated dirty files).

## Strategic Decisions This Session
None — implementation-only session. (v1-vs-v2 map choice, GG-2010, remains the operator's.)

## What changed
- `12_EXPLORATORY/retro_route/export_leaf_map.py`: `held_out()` carries `{"test_n_games": test_games}` for leaves with games but no scored fields; `build()` split out.
- `tests/test_w139_2_export_held_out.py` (4 tests): arms identical on >5,000 fixed rows; scored leaves unchanged.
- Finding: 146 of 365 leaves exported `test: None` while holding games (NBA_SPREAD T1 67/67/67; NBA_TEAM_TOTAL T1 67/66/66; NHL_GAME_TOTAL T1 `na` leaves 66/66/14).
- Caveat: layer 5 would be credited by a game count, not a net, incl. thin moneyline leaves. coverage.py untouched.
- GG-2022 / GG-2010 entries not found in 03_DECISIONS; verify before closing.

## v1 vs v2 (GG-2010)
v1 frozen, LEAF-MAP-FWD still collecting; regenerating restarts the clean read. v2 arms no leaf, first earned arm dated 2027. Recommend: stay on v1 until its read, ship this carry with the next regeneration.

## One thing pending
Operator: v1-or-wait on GG-2010. Window: merge a3ccec1 from a clean worktree; run box `d6_read.py`.

**Resume:** `git show a3ccec1 --stat && cat 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261203_W139_2.md`
