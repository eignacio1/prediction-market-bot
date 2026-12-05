# Session Handoff — 2026-12-05T07:36Z

<!-- session-meta
task_id: W144.1
tier: STANDARD
timestamp: 2026-12-05T07:36:41Z
commit: c6e8d4a
one_line_summary: W144.1 NFL coverage/pressure candidate splits (nflcov_*, switch OFF, untested) from weekly Sharp captures; PREREG + look-back.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1, D5(b) NFL, D6 layer 3
gap_delta: none yet: leaves untested and flag off; D5(b) stays interpreted until judged (judged n unreachable in 2026-27)
pattern_sweep: n/a (no defect fixed; filter_supply consumers grepped, full suite green)
surface_delta: 0
-->

**Trigger:** operator-initiated /session-end. **Last commit:** `c6e8d4a` on branch session/20261204T234240Z-w144-1-nfl-coverage-splits (PR #715).

## Strategic Decisions This Session
| Decision | Rationale | Reference | Owner |
|---|---|---|---|
| Candidate splits registered in code (PAM_CELLS style), not as kept:false rows | filter_splits.json holds scored entries; a miss is already untested | DECISION_LOG 2026-12-05 W144.1; PREREG | DS |

## What changed
- `decision_trees/nfl_coverage_splits.py` (new), `filter_supply.py` (+ `_with_nfl_coverage`, `nflcov_` prefix in candidate_leaves), seats N20/N21, HYPOTHESIS_DOCTRINE row H-DEPTH-NFL-COV-1, PREREG, look-back script + results.
- Tests: 32 new; full suite 7112 passed, 44 skipped, 0 failed.

## NOT verified / process misses
- deploy_truth_read not run; nothing deployed; PM_NFL_COVERAGE_SPLITS OFF (operator turns on in deploy/demo_fill.env).
- No claim row at session start (claim_session.sh not run until close-out; refused under GG-419). Draft PR opened late, not within 30 min.
- QB EPA response by coverage untestable (GAP-1). Season start 2026-09-10 and offence-protection K unverified.
- CLAUDE.md Right-now block RED (wave-close job).
- w120-2-candidate-arms checkout is 1,042 commits behind main with other windows' uncommitted files: untouched.

## ONE THING PENDING
Operator decision: switch PM_NFL_COVERAGE_SPLITS on? Forward rows count only after that. Paper bets vs G6 (30): not re-checked this close-out; no real capital.

## Resume
`bash .claude/hooks/session_guard.sh` then read 12_EXPLORATORY/nfl_coverage_splits/PREREG.md; first look is a descriptive count per leaf once flagged rows exist.
