# Session Handoff — 2026-12-26T05:02Z (W182.1, NBA prop ruler)

<!-- session-meta
task_id: W182.1
tier: MICRO
timestamp: 2026-12-26T05:02:00Z
commit: c68520d
one_line_summary: W182.1: NBA prop ruler built; no simple fix clear of zero; our price's weight is mostly from wide-spread quotes
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF,DEPTH
gap_measure: P1,D6
gap_delta: none (P1 / D6 counts unchanged; description only, no cell scored or wired)
pattern_sweep: exec() and writes outside 12_EXPLORATORY in this folder; fixed in price.py and pull.py; tests/test_exploratory_isolation.py 630 passed
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/nba_props_tree_182/RESULT_W182_1.md` (build list first). 13,665 judged quotes, 1,021 games, 2025-26.
- Kalshi's middle is ahead of our price by 24.1 (Brier x10,000; 95% 7.9 to 39.9).
- No simple fix gains anything clear of zero. Best: threes three-input fix +1.2 (90% -2.5 to 4.7), star out +0.8.
- 80% of the miss is per-minute rate. Forcing players to sum to our team price loses 97 to 122.
- Team sums are 3+ points from our team price in 87% of team games; the team price is nearer.
- Weight .36 (.24 to .49) on all quotes, but .13 (-.04 to .31) on spreads of 4c or less (cut added after the first look).
- Tree: 0 bets in six blocks; shuffle 20/20 armed nothing; planted 3c found 50/50. Hypothesis closed (W182.1, parked for R&D).

## METHODS
Game-clustered bootstrap; fixes and tree fitted on five date blocks, graded on the sixth; hierarchical leaves; ask plus fee.
Checked: mid treated as a fill, choosing and judging on the same games, props from one game counted as independent.

LIBRARY: M10 - a season-end playoff falls wholly in one date block, so a playoff-only fix cannot be tested held out. M3 - cut any weight on a mid by bid/ask width before reading it.

## TO RUN
Nothing. No box keys, no installs, no orders.

## OPEN FOR THE WINDOW
- The next NBA block is written from section 1 of the result. Under the 12-25 17:49 PT ruling (no new building after 182 until what is owned is connected), that list is a record for later.
- Playoffs carry 14.0 of the 24.1 and need their own test design.

## NOT VERIFIED
- The served-code price check was not re-run; it rests on Wave 180's PARITY.json.
- v2's chance-to-play rates come from 2025-26.
- Team table labels every game regular season, so team sums have no playoff cut.
- prepush_check cut 53 tests of modules that read a changed file.
- The pull overran: about 25,900 calls (16,000 planned), about 2.5 hours.
- `pull.py` was not re-run after its output path changed.
