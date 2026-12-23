# Session Handoff — 2026-12-23T16:15Z

<!-- session-meta
task_id: W173.6
tier: MICRO
timestamp: 2026-12-23T16:15:00Z
commit: dd6f6a8
one_line_summary: W173.6 serving NFL map made -1.77c on unseen 2025 (claimed +3.19c); the 2025 refit did not beat it on 2026
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: none (exploratory look, no cell verdict; RESULT_W173_6.md)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/tree_refit_nfl/RESULT_W173_6.md` (`part1.json`, `judge.json`). Net per contract after today's fee, 90% game-clustered.
- Serving map on 2025 (284 games, 3,177 bets): **-1.77c [-3.34, -0.28]**, claimed +3.19c. Totals -3.58c [-5.81, -1.49]; spreads +0.35c [-1.89, +2.51]. Total ride -6.63c [-9.74, -3.42].
- Leaves passing the pre-stated rule: 7, all spread ride, resting on one pooled bound (+0.89c). On 2026 they made -0.20c [-4.01, +3.81] (post hoc).
- Refit minus serving, 2026 Sep-Oct (106 games): **-0.87c [-2.58, +0.83]**, detectable 4.5c. Refit hypothesis closed, parked for R&D.
- Calls: 3,000 of 3,000.

## METHODS
M10 (one look, replay), M5 (leaf trees on logged prices), M4 and M1 (partial pooling, BH q 0.10). Checked: fit/judge leakage, strikes counted as games, rung selection on later prices, settlement against scores (0 mismatches in 6,172 rows).
LIBRARY: M10 - report a map's claimed net against what it made on unseen games before trusting a leaf claim.

## TO RUN
Nothing. No box keys, no installs.

## OPEN FOR THE WINDOW
- The serving map still arms NFL total ride in demo, which lost on 2025. A map change is yours; this block made none. 2026 totals did not lose (+0.75c [-2.00, +3.66]).
- W173 siblings also add rows to the hypothesis registry table; keep all rows on conflict.

## NOT VERIFIED
- Fills (touch takes assumed; no depth check).
- Wind is realised, and missing for 31 of 75 outdoor 2026 games.
- QB change uses actual starters.
- 2026 starts are nflverse kickoffs.
- Cap left 5 of the 2026 game ladders unpulled.
- Pooled lower bound ignores dependence between leaves.
