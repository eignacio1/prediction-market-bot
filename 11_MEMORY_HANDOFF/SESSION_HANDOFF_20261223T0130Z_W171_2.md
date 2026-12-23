<!-- session-meta
task_id: W171.2
tier: MICRO
timestamp: 2026-12-23T01:30:00Z
commit: c6ded69
one_line_summary: W171.2: combo-sell kill rule does not fire (7 own-game trades); draft prereg written, park recommended
gg_touched: GG-2167, GG-2168
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P1 / P3
gap_delta: none (one hypothesis drafted, not frozen; nothing logging; 12_EXPLORATORY/pot_of_gold/RESULT_W171_2.md)
pattern_sweep: grep for combo tickers passed to fee_rate in src/ found none; other readers of the W169.1 sample not restated (GG-2168)
surface_delta: 0
-->

# W171.2 handoff (long combos: is the markup real?) — 2026-12-22

## RESULT
**DRAFT written because the kill rule does not fire; recommendation: park, do not freeze.** Cents per contract, seller, 90% night-clustered.
- Markup over leg product: own-game 0.08 (n 1,100 strict, 1,410 carried); shared 0.23 strict (n 97), 0.16 carried (n 513).
- Shared-game realised minus P: -0.37 [-0.81, 0.03] strict; -0.18 [-0.42, 0.13] carried. Overcharge for correlation: neither shown nor refuted.
- 1c seller after fee, won | not won: own strict +6.57 [3.6, 10.5] (7) | +0.77; own carried -8.51 (20) | +0.99; shared strict -1.22 (24) | -0.69; shared carried -2.82 (125) | +0.88.
- Worst night (1 contract): -$2.70 on 11-15 carried, one leg 56% of its gross loss; -$0.87 on 11-09 strict.
- The W169.1 sample dropped `scalar` payouts: 8+ payouts $39,189 → $45,269 (GG-2168).

## METHODS
M6, M3, M4; failure modes checked are listed in RESULT_W171_2.md. 12 cells on won trades, 1 with a lower bound above 0.

## TO RUN
Nothing. No box change.

## OPEN FOR THE WINDOW
- Park or freeze `PREREG_DRAFT_COMBO_SELL_1.md`.
- Restate or mark numbers quoted from the short W169.1 sample (PDTP T1, H-COMBO-FADE-1).
- PRs #865 / #866 also touch HYPOTHESIS_DOCTRINE and DECISION_LOG: keep both sides.

## NOT VERIFIED
Own-game (same-slate) dependence; queue position or acceptance of a real quote; combo maker fee multiplier against a fill; full-pagination rate of won trades.
