# Session Handoff — 2026-12-23T15:58:59Z

<!-- session-meta
task_id: W173.2
tier: MICRO
timestamp: 2026-12-23T15:58:59Z
commit: be8509e
one_line_summary: W173.2 NHL: buying NO on cheap overs -3.3c, routed tree -3.2c; both hypotheses closed, parked for R&D
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: two named tests scored once, neither passed (12_EXPLORATORY/tree_refit_nhl/RESULT_W173_2.md); no cell or serving map changed
pattern_sweep: book.py write not routed through safe_out(), caught by prepush; grep write_text in 12_EXPLORATORY/tree_refit_nhl, the other writers already use safe_out
surface_delta: 0
-->

## RESULT
All from `12_EXPLORATORY/tree_refit_nhl/RESULT_W173_2.md`, judge 2026-02-01 to end of playoffs, 90% intervals.
- **Overs: no.** Buy NO at the touch -3.3c (-6.2 to -0.8), 806 rows / 469 games. At the mid -2.1c. Detectable 4.1c. Totals -2.4c, goal rungs -7.9c.
- **Tree:** -3.2c (-7.6 to +0.9), 353 rows / 195 games, detectable 6.1c. No leaf passes BH. Tree minus serving map +0.6c (-1.5 to +3.0).
- Flips: 25 of 136 splits flipped a leaf in fit, 8 held sign on judge. None applied.
- Games 764: fit 241 of 752 eligible, judge 523 of 523. Calls 3,545 + 1,167, about 8 probes.
- Both: hypothesis closed (EXP-W173.2, parked for R&D).

## METHODS
Realised net at the taker's price, clustered by game, since a gap at the mid cannot be traded. One look per named test. Fit/judge by date, BH on leaves, standard-error floor on all-winner leaves (M1), no volume_fp selection (M5), reread without the best three games (M7).
LIBRARY: M7 - cheap NHL overs were not too high pre-game in 2025-26; W172.1's maker gain on small in-game prints does not carry to a pre-game taker.

## TO RUN
None. No box key, no install.

## OPEN FOR THE WINDOW
- The queue block says about 650 judge games; this season has 523.
- Untested lead: goal-scorer YES side (rungs hit 15.5% against an 11.2c mid, 139 rows, by-family split). Needs a pre-registration; forward slate from 12-26.

## NOT VERIFIED
Fills at the quoted touch; resting size (no open markets at the 12-23 snapshot); starter announced before the 2 h quote; historical fee table (today's used); goal settlements against box scores.
