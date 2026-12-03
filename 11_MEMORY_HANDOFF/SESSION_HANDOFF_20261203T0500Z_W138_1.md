# Session Handoff — 2026-12-03T0510Z (W138.1)

<!-- session-meta
task_id: W138.1
tier: STANDARD
timestamp: 2026-12-03T05:10:00Z
commit: 814b675
one_line_summary: W138.1 funnel measured: ~8 games/wk is FADE filled games, loss is sent-to-filled (market); no flag; GG-2031, GG-2032
gg_touched: GG-2031, GG-2032
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3 (dates a leaf can earn its first arm) / E1 fill rate
gap_delta: none - no flag shipped; calendar dates unchanged (arm_funnel_read 20261203T045524Z, FUNNEL.md)
pattern_sweep: caps on the demo path: grep ARM_BOOK_CAPS, daily_breaker, MAX_DAILY_LOSS_PCT in src/ scripts/ tests/ deploy/; arm-order book clean; ride_orders.py:40-41 still carries real-money values (GG-2032, unmeasured, not changed)
surface_delta: 0 running components; +1 read-only box task (arm_funnel_read)
-->

## Strategic Decisions This Session
| Decision | Where |
|---|---|
| No flag shipped: no live cap or bug costs games | DECISION_LOG 2026-12-03 W138.1 |

## What changed
- `scripts/arm_funnel_read.py` + box task `arm_funnel_read` (#667, #671), 8 tests; `12_EXPLORATORY/evidence_rate/FUNNEL.md` has every number and the calendar.
- The ~8.24 games/wk is H-EXEC-2's FADE filled games. Sent games run 10-37/wk per arm x family; the loss is sent -> filled (market, class d). Caps (day 9,486 rows) and ERROR/UNROUTED (11,913 rows) are fixed: 0 rows after 11-18.
- GG-2031: 24% of the slate never reaches the router (cause unknown, owner 138.2). GG-2032: ride-board demo caps carry real-money values.

## Not verified
Cause of GG-2031; 8.24 = FADE filled games is my match, not a re-derivation; event/cluster cap derivations.

## Mistake
#671 merged with W138.3's test red (main already red on it). Logged WINDOW_ERROR_LOG W80. W138.3 must fix `test_flag_off_is_byte_identical_to_pre_wave`.

## For B-141
No W138.1 switch. Turning off the NFL per-leaf withholding adds orders to H-EXEC-4's population: operator decides after Look 2 (12-08) or accepts that.

## One thing pending
Fix main's red test (W138.3); then 138.2 on GG-2031.

Resume: read FUNNEL.md, then the ACTIVE_QUEUE W138 block.
