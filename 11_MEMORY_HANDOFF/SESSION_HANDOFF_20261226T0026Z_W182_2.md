# Session Handoff — 20261226T0026Z (W182.2)

<!-- session-meta
task_id: W182.2
tier: MICRO
timestamp: 2026-12-26T00:26:04Z
commit: 7f1b98c
one_line_summary: W182.2 NBA margin and total terms both fail held out; Kalshi totals ruler built (19.21 vs 18.75); nothing wired
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4
gap_delta: none in price (margin 13.506 -> 13.526, total 18.479 -> 18.554, not adopted); totals now have a Kalshi ruler (RESULT_W182_2.md)
pattern_sweep: eliminated flag compared "SHUT" for "SHUT DOWN" in judge.py only, fixed before commit; 181.1 mislabelled line corrected
surface_delta: 0
-->

## RESULT
12_EXPLORATORY/nba_182/RESULT_W182_2.md, JUDGE.json (commit 7f1b98c). 3,642 games, one season out; squared error, positive is worse.
- Margin: shipped 13.506, new 13.526 RMSE; +0.531 [-0.000, +1.067]. From Feb +0.564 [-0.418, +1.567]. Does not pass.
- Total: shipped 18.479, new 18.554; +2.801 [+1.372, +4.269]. Clearly worse.
- **Weights for the window: none.** 181.1's season weights stand.

Gap to Kalshi 2025-26 (our miss minus theirs, points; beside, not judged):

| month | margin | total |
|---|---|---|
| Oct | - | 0.83 |
| Nov | - | 1.26 |
| Dec | -0.50 | 0.76 |
| Jan | 0.38 | 1.10 |
| Feb | 0.86 | 0.23 |
| Mar | 0.54 | -0.20 |
| Apr | 1.14 | 0.24 |
| all | 0.40 (896) | 0.45 (863) |

## METHODS
M2, M3, M10: one declared version per bar, leave one season out, date-block 95%, Holm over two; variants listed in the result.
LIBRARY: M10 - a late-season totals flag changes sign between NBA seasons and fails held out; unlisted sitters are predictable (2% to 25% by fifth) yet pricing their average made the margin worse.

## TO RUN
Nothing. No box keys, no installs.

## OPEN FOR THE WINDOW
- SPEC step 7 (wire with the switch off) was not done: both terms made the price worse.
- S-07's exit is not met: totals have a ruler but are not better; threes were not in this block.
- Our total sits 1.4 to 2.2 points above Kalshi's from January. A candidate subject, not tested here.

## NOT VERIFIED
No live-against-offline check. Ruler uses only the hour before tip. The scratch model reads Wave 181.1's cache, outside git. No fill or order evidence.
