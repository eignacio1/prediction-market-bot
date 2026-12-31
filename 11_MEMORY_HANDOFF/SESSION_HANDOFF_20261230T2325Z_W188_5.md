# Session Handoff — 2026-12-30T23:25Z

<!-- session-meta
task_id: W188.5
tier: MICRO
timestamp: 2026-12-30T23:25:00Z
commit: 986f5973
one_line_summary: W188.5 stopped at the data terms: MLB's appear to bar scripted collection; no rehearsal built; March list rewritten
gg_touched: GG-2219
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: D4 (MLB)
gap_delta: none
travelled: none. No cell, tree or sport decides differently; no game priced before or after, 0 choices changed. The terms answer reaches every job reading statsapi.mlb.com or Baseball Savant.
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
No rehearsal: 0 games, 0 rows, no code, no memory or time measured. The block's first step says stop if MLB's terms do not allow our use.
Search excerpts (mostly a MiLB.com copy, undated) say personal non-commercial use and no automated collection without written
permission. **Not confirmed at the source:** MLB pages did not load from this Mac (one answered with a network filter's "site blocked"
page). Source: `12_EXPLORATORY/mlb_rehearsal_188/RESULT_W188_5.md`, which also holds the rewritten March list (item 0 holds 1, 3, 4).

## METHODS
Read the terms before building (block step 1). Tried the two named pages, one MiLB page, then web search. Did not route around the block.
LIBRARY: M10 - a block that depends on a source's terms reads them before it is written into a wave.

## TO RUN
None. No box keys and no install.

## OPEN FOR THE WINDOW
1. Operator decision (GG-2219): ask MLB for written permission; or read the terms on another network and accept the use; or replace the
   source. `mlb_features_sync.yml` already collects daily.
2. This Mac's network blocks MLB, so March item 1 (refresh the event store) fails on it too.
3. Mac storage RED: 29 GB free, 18 copies. MLB Games Cache Sync last scheduled run failed (GG-2196). GG-2218 has no Status line
   (gap log structure failure, 187 headers v 186).

## NOT VERIFIED
The terms at their source, their date, and whether they cover statsapi.mlb.com. Whether the server still reaches MLB. Anything the
block asked to build. Two tests fail on main too: `test_asset_registry.py::test_off_is_written_as_false`,
`test_copies.py::test_python_cache_of_a_retired_copy_goes_and_no_other`.
