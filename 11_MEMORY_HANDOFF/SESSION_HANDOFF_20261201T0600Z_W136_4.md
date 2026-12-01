<!-- session-meta
task_id: W136.4
tier: MICRO
timestamp: 2026-12-01T06:00:00Z
commit: 3a7840c
one_line_summary: W136.4: distance_to_optimum E1/E2/E3 now read the box fill_join_read result per sport and per book; D6 and E rows print STALE after 7 days (PR #652 merged)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION / PROOF
gap_measure: E1, E2, E3 source (MLB paper sidecars 10-29 -> demo fill join 11-28); D6 staleness visible
gap_delta: E rows no longer hand-patched; E1 ALL 258/3715 filled (6.9%), E2 +$0.085 before / +$0.075 after fees (n=706 contracts), E3 fills 54.5% (n=253) vs non-fills 47.9% (n=3362); source 20261128T235303Z_fill_join_read; D6 unchanged 19/129
pattern_sweep: swept scripts/ tests/ .claude/ for BOOKS, _load_book, execution() consumers, the ledger allowlist. Fixed the stale allowlist entry and the mlb_season_lookback docstring
surface_delta: none (read-only script change)
-->
# W136.4 handoff

## Strategic Decisions This Session
None — implementation-only session (DECISION_LOG row logged).

## What changed (PR #652, merged, test + guard green)
- `scripts/distance_to_optimum.py`: E1/E2/E3 from the newest successful box `fill_join_read` (ALL, per sport, per book; top 10 books printed, all in `--json`). D6 still reads `d6_read`. One STALE rule: source older than 7 days prefixes the value with STALE.
- Tests on fixtures in `tests/test_distance_to_optimum.py`; allowlist entry removed.

## Not verified
- The new read has not run on the box. Only the top 10 of 51 books print. The parser depends on the fill-join text format.

## One thing pending
Run `distance_read` on the box and confirm the table matches the local run.

## Resume
`python3 scripts/distance_to_optimum.py`
