# Session Handoff — 2026-12-22T19:35Z

<!-- session-meta
task_id: W170.1
tier: STANDARD
timestamp: 2026-12-22T19:35:00Z
commit: 57247de
one_line_summary: W170.1 market calibration: one thin net survivor (NFL team total 90-100c, 2h); CONFIRM prereg drafted, not frozen
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1/P3 (exploratory; no scored look)
gap_delta: none (no P measure moved; +1 DESK thesis DESK-FLB, theses.toml)
pattern_sweep: n/a (no shipped defect fixed)
surface_delta: 0 running components; +1 on-demand box key flb_confirm_read
-->

## Result (EXPLORATORY; 12_EXPLORATORY/market_calibration/RESULT_W170_1.md)
501,335 rows; 1,642 net tests, BH q=0.10, game-clustered.

| Survivor (YES, NFL_TEAMTOTAL 0.9-1, 2h) | n | games | net/contract |
|---|---|---|---|
| all | 148 | 33 | +0.031 [+0.017,+0.039] |

Robustness: Nov +0.025, Dec +0.039; NFL only; 30m same cell +0.018, fails net BH. Likely game selection.

Leaf: -0.083 [-0.224,+0.058] on 18 games since its look (box read 12-17); not a calibration survivor.

## Method
M1, M7, M4. Checked: clustering, mid vs touch, month split, multiplicity.

## Not verified
Fills; clustering beyond game; P&L of 14 demo leaf orders; H-FLB-TT-1 overlap with LEAF-MAP-FWD.

## Strategic decisions
One DECISION_LOG row (recommend not freezing).

## Capital
None. Paper bet count not re-checked.

## One thing pending
Window/SW-12: freeze or drop PREREG_H-FLB-TT-1. TO RUN after merge: flb_confirm_read.

## Resume
/session-start, read this file.

## Follow-up (same day)
CI `test` failed on PR 859: `rows.parquet` was ignored by `*.parquet`, so it was never committed. Fixed with a folder negation.
`flb_confirm_read` is TO RUN outside 16Z-04Z.
Unlanded branches seen, not touched: data/nba-injury-reports; sessions w150-1, w152-3, w160-3, w165-4, w166-2/3/4, w167-1/2/3/4/5, w1676.
