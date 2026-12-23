# Session Handoff — 2026-12-23T18:13Z

<!-- session-meta
task_id: W174.2
tier: MICRO
timestamp: 2026-12-23T18:13:00Z
commit: 302430d
one_line_summary: W174.2: scorer YES loses 1.75c at the ask (90% -3.13 to -0.37, 2,016 contracts); +1.48c at the mid only
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: one verdict added (scorer YES at the touch, not shown; 12_EXPLORATORY/scorer_props/RESULT_W174_2.md)
pattern_sweep: n/a (only a defect in this block's own new matcher, fixed before landing)
surface_delta: 0
-->

## RESULT
- Primary, buy scorer YES at the ask, NHL + NFL, after taker fee: **-1.75c a contract, 90% [-3.13, -0.37]**; 2,016 contracts, 677 games (`scorer_props/scores.json`).
- By sport: NHL -2.42 [-4.63, -0.20]; NFL -1.27 [-3.03, +0.49].
- By price (mid): 3-10c -0.67; 10-20c -0.11; 20-40c -3.89.
- At the mid: +1.48 [+0.10, +2.86]; 10-20c +3.29. NO at the bid -4.51.
- Did not play: 49 rows, at settled value (46 fair price, 3 zero), shown apart; never a plain miss.
- Dollars a night: none at the touch. No book snapshot or forward test (SPEC: only if above zero).
- Calls: 3,600 of 3,600.

## METHODS
M7, M1, M4: one primary, game-clustered; cuts described only. Checked: did-not-play scored as a loss; mid gain on untradeable books; selection by volume, result or the lead's rows.
LIBRARY: M7 - a mid longshot gap can vanish at the ask; check early-season books are two-sided before counting games toward power.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- Mid-only gap (NHL depth scorers +5.6c at mid) is a resting-order lead. Worth a forward test only with real fills.
- 2025-26 NHL goal books before February were mostly one-sided: any block sizing on that season should count March on.

## NOT VERIFIED
Fills, depth, adverse selection; whether hourly candles miss later quotes; the three zero-settled did-not-play rows; W173.2's exclusion was reproduced from its seed, not read from its saved lists (gone). Power: about 2.1c detectable, sample 2,016 of 3,600 planned.
