# Session Handoff — 2026-12-06T22:20Z

<!-- session-meta
task_id: W149.3
tier: STANDARD
timestamp: 2026-12-06T22:20:00Z
commit: 5154503
one_line_summary: W149.3 PARTIAL: readers use own arm (#746 merged, legacy depth/props rows excluded); leaf-not-in-artifact cause read pending 04Z
gg_touched: GG-2057
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1 (rows a forward test can use)
gap_delta: none (cause counts not read; box read must run outside 16Z-04Z)
pattern_sweep: grep own_arm/arm readers of router_candidates in src/ scripts/ tests/ -> 3 descriptive readers fixed (weekly, candidate_arms_read, web_dashboard); 6 test fixtures given map_arm; frozen scorers untouched
surface_delta: 0 (one read-only allowlisted box task, not a runtime component)
-->

**Trigger:** operator-initiated. **Last commit:** `5154503` (main).

**Status: PARTIAL.** #746 (`a622c63`) merged, CI green. Cause counts NOT read.

## Strategic Decisions This Session
| Decision | Why |
|---|---|
| Descriptive readers exclude+count legacy nba_depth/nba_props rows; never rescore from router_v2 | their own override was not logged apart; block rule 1 |

## What changed
- `candidate_arm.reader_arm`; used in weekly (report key only when non-empty), candidate_arms_read, web_dashboard. Frozen scorers untouched.
- New allowlisted box task `map_leaf_cause_read` (counts only, no score keys; test asserts).

## Code-derived hypotheses (UNVERIFIED, box read pending)
Same 5-part key format in all maps; router v2 has 0 armed leaves. NBA router_v2 38k likely props rows (no game map holds them); nba_depth resolves to **v1** (365 leaves, bins 2-4) so ~18.5k more are "v1 dropped"; pot_of_gold ids are `series/tier/bucket`, no map. Operator line only if a key mismatch hits a frozen scorer's population: none yet.

## One thing pending
After 04:00Z: `deploy_truth_read` (box at/after `a622c63`), then push a `map_leaf_cause_read` request; fill the cause table.

## Not verified
Box counts; weekly series pre-reg vs the legacy-row change; Mac py3.9 lacks tomllib (CI authoritative).

**Resume:** read this file, then `scripts/map_leaf_cause_read.py`.
