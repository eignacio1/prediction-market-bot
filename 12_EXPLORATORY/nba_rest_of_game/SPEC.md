# W176.2 SPEC - price the rest of an NBA game (committed before any code or score)

## Expert sheet
1. Role: in-running NBA pricer at a syndicate. The prior to beat: the W103.3 walk (one variance per minute, fitted 2022-23..2024-25).
2. Known and used: endgame fouling and clock-stopping change the last minutes (Kenter, Berkeley: https://www.stat.berkeley.edu/~aldous/157/Papers/kenter.pdf); possession-level late-game WP conditions on time, margin, possession, spread (JSA-180231: https://content.iospress.com/doi/10.3233/JSA-180231).
3. Also seen: Bayesian in-game WP (https://arxiv.org/pdf/2207.05114), gamma-process in-play score models (https://knowledge.uchicago.edu/record/355). Nothing found that improves on measuring block increments by game state; we do that.
4. Toolbox: `quant/inference.cluster_bootstrap` (by game), `quant/money.fee`, `market_calibration/seal`.
5. Rejected by this expert: one variance for every minute; a half priced as 50% of a total; a late price blind to fouling and benches.
6. Traps: fitting on 2025-26; treating checkpoints or rungs of one game as independent; a half-time gap and move sharing one noisy quote; picking a rung with volume or last price (both see the future).
7. Honest limit: no possession or lineup state in this version; a quarter-break quote 2+ minutes later may already hold the news.

Note on order: the public event-store files (pbp, possessions, schedule, team_box) were downloaded before this sheet was committed. Nothing had been computed or scored from them.

## Data
- Fit: 2022-23, 2023-24, 2024-25 (season labels 2023-2025), regular season and playoffs. Held out: 2025-26 (2026). Never fitted on it.
- Seal: nothing settled from a game on or after 2026-11-01 is read or cached.
- Pre-game means for fit and held-out scoring: walk-forward team ratings (margin as W103.3; total from team scoring ratings), updated only after each game.

## Segments
Blocks of regulation, by clock left: 48-36 (Q1), 36-24 (Q2), 24-12 (Q3), 12-6, 6-2, 2-0. Late blocks (from 6:00 and 2:00) are read by the size of the margin at the block start: close, medium, blowout (6:00: 0-5, 6-14, 15+; 2:00: 0, 1-3, 4-8, 9+). Overtime is drawn separately; it counts in full-game lines, never in halves or quarters.
Measured per block: share of the scoring, spread of the margin change and of the total, the pull of the current margin, and the correlation of the first-half surprise with the second half.

## Model
`rest_of_game.py`: from (pre-game margin and total means, score, clock, table), draw each remaining block, then overtime if tied. Variants allowed, all reported: with and without state-dependent late blocks. No other tuning. At tip the board's existing full-game draws are kept unchanged and periods are split out of them, so switching periods on cannot move a full-game price.

## Comparison 1: against the plain walk (the pass rule)
2025-26, checkpoints end Q1, half, end Q3, 6:00 left, 2:00 left. Markets: home win; home margin over one line per game (rounded pre-game margin + 0.5); total over one line per game (rounded pre-game total + 0.5). The walk gets the same means and its own variances fitted on the fit seasons (margin and total each). Metric: log loss, and calibration by decile. Per checkpoint: mean over the three markets of (new - walk) log loss per game, 90% game-clustered bootstrap interval.
**Pass:** interval wholly below 0 at two or more checkpoints and wholly above 0 at none. Otherwise the walk stays the in-game price and the reason is shown by segment.

## Comparison 2: against the price
About 190 games of 2025-26 drawn with seed 1762 from games that have Kalshi first-half markets. Pre-game means come from Kalshi's last pre-tip mids (winner; one total rung). Tip and break times from `game_stats` wall clocks. At most 1,500 calls, 1.5 s apart.
- (a) One first-half spread rung and one first-half total rung per game, the strike nearest the pre-game mean for a half (chosen without seeing 1H prices). Usable = two-sided with spread <= 10c in the hour before tip; usable counts are reported before scoring. Metric: log loss (ours - mid) on the outcome, 90% game-clustered.
- (b) At half time: gap = our home-win price - winner mid at the half-time minute. Move = winner mid at end of Q3 - winner mid from a different quote at least 2 minutes after the half-time minute. Metric: mean of sign(gap) x move, 90% interval; slope of move on gap beside it.
- The walk runs through (a) and (b) unchanged; only the paired difference is credited to the new model. One settled bet per game at the ask, net of fee, is reported beside and is never the verdict.

A failed comparison closes that hypothesis (W176.2, parked for R&D), nothing else.
