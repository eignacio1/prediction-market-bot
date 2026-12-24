# Session Handoff — 2026-12-24T01:13:59Z — W176.5

<!-- session-meta
task_id: W176.5
tier: STANDARD
timestamp: 2026-12-24T01:13:59Z
commit: 4961a38
one_line_summary: W176.5: scorer resting bid: give-up -0.33c, gap +2.1c (new games -2.7c); no pull rule beat none; stream stays OFF
gg_touched: none
adr_touched: ADR-0072
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2, E3
gap_delta: none (no order placed; replay: give-up -0.33c [-0.65,-0.02] on 112 worst-place fills, RESULT_W176_5.md)
pattern_sweep: grep cancel_order/halt_reason in src scripts: fixed the scorer stream only (block: never touch another stream's path); whether demo_fill_policy's resting orders cancel on a halt was not checked
surface_delta: 0
-->

## RESULT
Stream stays OFF; do not install. Source: `12_EXPLORATORY/scorer_rest/RESULT_W176_5.md`, `results_w176_5.json`, bids `bids_w176_5.csv` (871).
Worst-place, 90% game-clustered, cents. Filled: give-up -0.33 (-0.65..-0.02), 112 fills. Unfilled: last mid minus our price +2.65 (+2.28..+3.05), 759.
New games: give-up -0.79 filled, +3.45 unfilled. Gap NHL+NFL +2.13 (+0.50..+3.88); new games only -2.70 (-7.34..+2.49).
Pull rules on new games, saved per bid placed against none: cancel at 2 h +0.05, step down +0.06, others-fall 0.00. On old games each was worth
less per bid placed than no rule (0.23-0.27c against 0.31c), so none ships. Worst night at $1: 1-in-100 -$15.43.
Stream changes (tests in test_w175_4_scorer_rest.py, test_gg1771_no_side_pricing.py): halt cancels resting bids on the next run; each order
carries `expiration_time` = start - 5 min (`KalshiClient.submit_order` optional argument).

## METHODS
Net split into give-up (small swing) and gap; rules chosen on old games by value per bid placed, judged once on new (M4); both queue bounds
(M3); game-clustered bootstrap. Failure modes checked: a rule winning by never filling; fills after a cancel; non-binary settlements (old
count moved, sensitivity -0.12c reported); the gap being borrowed from the lead's games (new rows apart).
LIBRARY: M3 - score a pull rule per bid PLACED, not per fill: both rules that improved the fills lost value through the fills they removed.

## TO RUN
No box key. No install. Next step is a public-data read, not a box action: freeze `PREREG_DRAFT_SCORER_REST_1.md`, then pull games from
2026-11-01 (neither scorer_props nor W175.4 read NHL/NFL games from that date; other readers not checked).

## OPEN FOR THE WINDOW
- Freeze or amend the re-drafted H-SCORER-REST-1 before anyone reads games from 11-01.
- The halt cancels within one 5-minute run, not 60 s (ADR-0072 addendum draft); accept or ask for faster.

## NOT VERIFIED
`expiration_time` on a real demo order; venue reply when cancelling an expired order; real queue place; lineup-news timing. The before-fill
move read used old and new fills (spec said old). About 4 of ~1,277 Kalshi calls were by hand. prepush: 1 PRE-EXISTING failure,
test_prepush_selects_data_tests.py::test_a_broken_data_file_or_a_leftover_marker_is_refused (fails on origin/main too); 5 data-reader tests cut.
