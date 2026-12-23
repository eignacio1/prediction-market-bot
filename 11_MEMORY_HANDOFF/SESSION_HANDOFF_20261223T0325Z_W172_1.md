# Session Handoff — 2026-12-23T03:25Z — W172.1 who pays

<!-- session-meta
task_id: W172.1
tier: MICRO
timestamp: 2026-12-23T03:25:00Z
commit: 22b9787
one_line_summary: W172.1 who pays: one pool passes (NHL game total takers, under $10 and 0-10c); pooled takers did not lose.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: SW-12 goal 1 (who pays); P2 unchanged (exploratory)
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/who_pays/RESULT_W172_1.md`, `cells.csv`, commit 22b9787. 806,106 prints, 1,042 games, 2,900 calls (cap).

2 of 190 testable cells pass (fit and judge above zero, BH q 0.10). Both are NHL game total, so one pool. All makers together, judge:

| Cell | games | ¢/contract (90%) | $/night |
|---|---|---|---|
| taker print under $10 | 58 | +4.2 (2.5, 6.1) | 6,600 |
| price 0-10¢ (overlaps; weaker, skewed) | 57 | +2.9 (1.7, 4.1) | 4,000 |

Payer: small in-game over buyers (median order $1.32). NHL totals as a family: +0.6¢, spans zero. Pooled NBA+NFL+NHL makers: -7.4¢ (-12.3, -2.5), carried by game winners on 18 games a sport.

Held on fit, failed judge: 82 cells (largest: pooled taker NO, favourite, 60-75¢; KXNFLTD in game). Table in the RESULT.

## METHODS
M7, M3, M4: the question is a transfer between two sides of one trade, so no forecast. Checked: gross sums to zero on every print; fee vector against decimal (1,720, 0 mismatches); taker side convention (+1.0¢); weights against listed volume; leave-best-3-out; equal-game weighting; sealed H-POOLED-1 games excluded. Fees: the W172 addendum, not `money.fee()`.

## TO RUN
Nothing on the box. No install, no switch.

## OPEN FOR THE WINDOW
- A forward, pre-registered test of resting on NHL-total 0-10¢ (games after 12-22, fills measured) is the next step, if wanted.
- Under-$10 is a taker attribute; a resting order cannot select it.
- DESK-PAY row added in the doctrine table and `theses.toml`.

## NOT VERIFIED
Queue position and fill odds; settlement against box scores; MLB start times; truncation inside very busy seconds; the addendum's fee schedule. Judge games 55-59 (NBA / NHL ladders), short of 60+; winners 18 (fit 9, untestable); MLB has none. Winner and NFL TD dollar weights are rough (0.56-1.98 of listed volume).
