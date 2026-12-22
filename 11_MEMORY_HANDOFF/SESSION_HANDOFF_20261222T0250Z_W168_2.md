<!-- session-meta
task_id: W168.2
tier: STANDARD
timestamp: 2026-12-22T04:10:00Z
commit: 17cb898
one_line_summary: W168.2: board challenger rows can now be settled and scored forward; none settled or scored yet (ledger is box-only)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1
gap_delta: none (tooling only; 0 rows settled or scored here)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 cron / service; +3 manual box keys
-->
# W168.2 handoff — 2026-12-21

**Strategic decisions this session**
| Decision | Kind |
|---|---|
| Ledger v2 settles from the Kalshi market result by ticker; logged rows are never rewritten; sealed spread / puck line results are never requested | judgment call (DECISION_LOG) |

**Changed:** `scripts/board_ledger_settle.py`, `12_EXPLORATORY/board_forward/` (scorer + RESULT_W168_2.md, which holds the method and the 167.4 comparison), settlement field names in `challenger.py`, three box keys, 5 tests. prepush CLEAN. PR #844; #842 has merged.

**Counts:** 0 settled, unsettled unknown; forward table n = 0 in every family.

**Not verified:** no real ledger or live Kalshi response; box memory / run time; whether the box holds any rows (runner unscheduled).

**Bet count vs G6:** not re-checked this close-out.

**One thing pending:** after #844 merges and the box pulls, outside 16Z-04Z, one per push: `board_ledger_settle_run`, `board_ledger_settle_read`, `board_forward_score_read`.

**Resume:** "W168.2 follow-up: read this handoff, run the three keys, fill RESULT_W168_2.md."
