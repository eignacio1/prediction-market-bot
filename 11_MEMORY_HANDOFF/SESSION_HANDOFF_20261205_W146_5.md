# Session Handoff — 2026-12-05T17:55Z (W146.5)

<!-- session-meta
task_id: W146.5
tier: STANDARD
timestamp: 2026-12-05T17:55:00Z
commit: 9da6a76
one_line_summary: W146.5 gave NBA a second settlement source (Kalshi result): cross-check 0 disagreements on 1,500 of 33,337 markets, fallback built OFF, finals-lag alarm live.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1 (settled rows no longer rest on one free source)
gap_delta: none (no pillar number moved; fallback OFF, would settle 0 rows now, box 12-05 17:46Z)
pattern_sweep: silent str.replace no-match left main() unwired in #727 (box rejected --dry-run); searched my own edit script's replacements, grepped merged files, added entry-point test (#730); no other no-match found (hook, box_tasks, NHL stamp verified by grep/test)
surface_delta: 0 (3 read-only box tasks added to allowlist, no cron/service; finals_lag added to scan)
-->

**Last commit:** `9da6a76` on main (#727 feature, #730 fix); deployed, box verified.

## Strategic Decisions This Session
| Decision | Rationale | Ref | Owner |
|---|---|---|---|
| Fallback ships OFF; window turns it on only after 0 disagreements AND a DECISION_LOG line on how LEAF-MAP-FWD / LEAF-MAP-V2-FWD treat `kalshi_result` rows | pre-committed by W146.5 | PM_NBA_SETTLE_KALSHI_FALLBACK | window |

## What changed
- `kalshi_results.py` (cache, call cap), `finals_lag.py`, `join_row_kalshi`, `settle_source` on NBA + NHL rows, crosscheck covers NBA. Tests: 17 new.
- Box (12-05): cross-check 1,500/33,337 agree, 0 disagree, 263 s; dry-run would settle 0; lag: NBA 0, NFL 0, MLB 32 overdue unsettled (oldest 10-16).

## Not verified
- 31,837 NBA markets unchecked (about 21 more 1,500-call runs; cache persists). No voids/pushes seen yet. MLB 32 rows not investigated. Frozen scorers' treatment of `kalshi_result` rows undecided. Invariants check is a function (`settled_row_violations`), not wired into assert_ledger_invariants.py. Player-prop rows (37k) still alarm unparseable, pre-existing.

**One thing pending:** run `nba_kalshi_crosscheck_read` repeatedly (or raise its cap) to full coverage, then decide the switch.
**Resume:** `gh workflow run box_tasks.yml -f task=nba_kalshi_crosscheck_read`
