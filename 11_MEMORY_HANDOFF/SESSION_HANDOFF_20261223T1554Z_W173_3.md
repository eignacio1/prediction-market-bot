# Session Handoff — 2026-12-23T15:54Z

<!-- session-meta
task_id: W173.3
tier: MICRO
timestamp: 2026-12-23T15:54:36Z
commit: 1e16389
one_line_summary: W173.3: MLB engine adds nothing detectable to Kalshi's 2026 price; model side -2.5c a game; tree routes no leaf
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: one held-out verdict added (W173.3 test (a): -2.5c [-5.0, -0.1], 729 games; 12_EXPLORATORY/tree_refit_mlb/results.json)
pattern_sweep: n/a (no defect fixed on main)
surface_delta: 0
-->

## 1. RESULT
**Does the MLB engine know anything Kalshi's price does not? Nothing we could detect**, engine as built. Hypothesis closed, parked for R&D.
- Engine side, judge: -2.5c a game, 90% [-5.0, -0.1], 729 games. Original draw alone: -2.7c [-6.8, +1.2].
- Weight beside the price: c = -0.48 [-1.05, +0.13]. Price move 2 h to last toward the engine: 0.006 of the gap [-0.004, +0.017].
- Tree: all 153 leaves no bet on fit, so its one test routes nothing. Serving map on the same rows: -3.8c [-6.6, -0.9] (not held out for it). Pot of gold: not tested, no 92-98c rows.
- 2027 DRAFT list: entry timing inside 6 h; pooled forward test of L01/L02/R03/R04; rebuilt engine with lineups as known at quote time.
- Games: fit 246, judge 186 plus 600 added. Calls: 3,570 main, 1,199 extra.
- All in `12_EXPLORATORY/tree_refit_mlb/RESULT_W173_3.md`.

## 2. METHODS
M5, M1, M4: same-row comparisons, correction fit held out and frozen, detectable effect (about 3.4c) first. Checked: lineup leak, same-game clustering, level bias, one look.
LIBRARY: M1 - an engine run on as-played lineups makes a price-move test from before lineups post look positive (6 h slope 0.042, 2 h slope 0.006).

## 3. TO RUN
Nothing. No box work, no install, no switch.

## 4. OPEN FOR THE WINDOW
- The queue lists 173.3 as PARKED (12-22 22:21 PT). The operator then said "Continue" in this terminal on 12-23 and the block is finished.
- The three 2027 questions are DRAFT; question 3 needs lineup post times recorded from Opening Day.
- `money.fee` fails on this Mac's system Python 3.9 (used a 3.11 environment; code not touched).

## 5. NOT VERIFIED
- Lineup post times (2 h assumed after them); whether the cap cut the 1,200th extra contract; hourly quotes only, no depth or fills.
- Disclosure, before Amendment 1: a code test joined real results to prices in a scratch file, outcomes shuffled before computing; a settlement check printed ticker, result and box score for ten contracts. No price-move or engine number was seen.
