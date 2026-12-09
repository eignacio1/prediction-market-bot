# Handoff W156.2 (2026-12-09): PROOF P3, B-198(b), GG-2076 / GG-2075

vision_pillar: PROOF (P3) | gap_measure: open GGs | gap_delta: +1 (GG-2077); GG-2075 / GG-2076 stay OPEN (class W, evidence below) | surface_delta: 0 live (one read-only allowlisted box task, not run)
pattern_sweep: sd and cut logic reuse `pooled_1_look.position_net` and `retro_route.dedupe` (pinned by test); no other file restates the rule.

## 1. GG-2076: the number is NOT available yet
`scripts/pooled_1_sd_read.py` (box task `pooled_1_sd_read`, streaming, 120 MB scope, peak RSS printed) measures the equal-weight per-game sd, mean, row-pooled scale and implied n_max (psi 2.5301, n_max = (psi x sd / 0.03)^2) on pre-cut games, in-sample / held-out labelled, under two cut policies side by side. Fixtures pass (9). The frozen PREREG is untouched.
Impact when it runs: n_max scales with sd squared. Frozen 0.287 -> 583.7 games; +10 / +15% sd -> 710 / 775 games, look 5 moves from about 01-26 to about 02-02 (PREREG's own line). Any re-plan is an addendum ruled before F = 12-14T00:00Z.
**TO RUN (window, one at a time, outside 16Z-04Z, by 12-12): `pooled_1_sd_read`.** Then rule on the n_max addendum, logged, before 12-14.

## 2. H-POOLED-2 table: `12_EXPLORATORY/pooled_forward_2/CANDIDATE_TABLE.md` (+ RESULT.md)
Totals: negative on every arm and pool. Moneylines: RIDE +0.045, MOMENTUM +0.021, MOMENTUM_OPEN +0.061 pass the visible-effect test, but each is carried by a lead already scored forward and closed on 12-05 (NFL ML RIDE, NHL ML MOMENTUM); without that sport none is visible. H-EDGE-5's 2025-26 history is negative for RIDE the favourite in mid ML buckets. Alpha: H-POOLED-1's 0.05 is frozen, so a family-wise level binds H-POOLED-2 only (0.05 -> pair <= 0.10; 0.025 -> <= 0.075).
## 3. Draft or stop: STOP. No PREREG_DRAFT_POOLED_2, so no audit. The ex-closed-lead step was added after I saw the table; the window may overrule it (RESULT.md says which pool to draft then).

## Not verified
- The admissible cut per sport: ADR-0072 epoch 11-06 vs NBA / NHL, L01 10-28 vs the NFL held-out set, no registry-wide sweep (GG-2077). The table is provisional until a cut-parameterised read.
- sd is the row-pooled scale (GG-2076's label), not equal-weight; results_extra.json is on a later corpus than results.json (72 vs 67 games); F2 12-21 and games per week are assumed; the sd read has run on fixtures only.
- A second message arrived mid-session (power-ledger refresh with H-POOLED-1, box counts task). It is a separate deliverable (Hard Rule 11) and is NOT done here; it touches `power_ledger.py`, which this block does not own.
