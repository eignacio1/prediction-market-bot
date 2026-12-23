**Pooled answer: prices did not overshoot. After an in-game jump of 8c or more, fading it lost 1.46c a contract [-2.49, -0.48] and following it lost 2.56c [-3.53, -1.52] (4,266 jumps, 1,536 games after 7/1, 90% game-clustered intervals, net of the touch and the taker fee).**

# W172.3: in-game overshoot event study (EXPLORATORY, 12-22 PT)

Challenger only. Kelly 0, no order, no switch. Rules and definitions: `SPEC.md`, committed before any jump was computed.

## Pooled, held to settlement
| set | jumps / games | fade | follow | smallest net effect detectable |
|---|---|---|---|---|
| fit (before 7/1) | 3,111 / 1,128 | -3.20c [-4.26, -2.10] | -1.42c [-2.51, -0.30] | 1.71c |
| **judge (after 7/1)** | 4,266 / 1,536 | **-1.46c [-2.49, -0.48]** | **-2.56c [-3.53, -1.52]** | **1.53c** |
| judge, one minute later | 4,264 / 1,536 | -1.38c [-2.41, -0.39] | -2.60c [-3.59, -1.56] | 1.53c |

(Follow has a few fewer jumps: 3,109 fit, 4,263 judge, where that side could not be bought.)

Closing early is worse, because it pays the spread and the fee twice. Judge, out after 10 minutes: fade -3.72c, follow -4.09c. After 30: -3.71c, -3.75c.

## After a jump to price p, how often does that side win?
It wins as often as the price says. Judge: mean mid 59.0%, win rate 58.7% (gap +0.3c [-0.8, +1.3]). No price tenth has a clear gap
(largest +1.7c, all intervals span zero). Fit showed the opposite of overshoot, a small under-reaction (mid 59.4%, win rate 60.6%,
gap -1.3c [-2.4, -0.2]). That is below the cost of following it, and it did not show up in the judge games.

Fade plus follow is -4.0c on the judge games, so one side of this trade costs about 2c. An overshoot would have to be larger than that.

## Where it lives
96 cells (16 levels x fade / follow x settle / 10 min / 30 min). 3 had fit net above zero and were tested once on judge. **0 survive** (BH q 0.10).

| chosen cell (held to settlement) | fit | judge | judge, one minute later |
|---|---|---|---|
| size 20c+, fade | +2.35c [-3.04, +7.55] | +0.54c [-4.27, +5.62], 192 games | +0.70c |
| quarter 4, follow | +2.22c [-2.48, +7.14] | -4.02c [-8.82, +0.75], 171 games | -4.00c |
| spread 2c, follow | +1.15c [-1.65, +3.96] | -2.03c [-7.25, +3.32], 180 games | -2.18c |

The 20c+ fade is the only one still positive. Its judge interval is about +/-5c and the cell could only have seen a 7c effect, so it is
neither shown nor ruled out. No cell of the 96 has a judge interval above zero.

Judge by sport, held to settlement (description; none was chosen on fit):

| sport | fade | follow | games with a jump |
|---|---|---|---|
| NBA | -1.12c [-3.18, +0.96] | -2.82c [-4.88, -0.75] | 408 |
| NHL | -2.61c [-4.03, -1.11] | -1.41c [-2.91, +0.02] | 586 |
| NFL | -3.15c [-6.17, -0.25] | -0.82c [-3.74, +2.23] | 196 |
| MLB | +0.93c [-1.41, +3.11] | -5.02c [-7.19, -2.70] | 346 |

Jump size, favourite / underdog, quarter and spread at entry, fit and judge, are all in `results.json`.

## Could we have done it?
Nothing survived, so there is no order to judge. For scale: entry is 60 s after the minute that shows the jump ends, so 1 to 4 minutes
after the move began. Median contracts traded in the entry minute about 5,000 (10th percentile about 520); median spread 1c. Waiting one
more minute changes the pooled numbers by under 0.1c.

## Games
| sport | pulled | fit | judge |
|---|---|---|---|
| NBA | 824 | 389 | 435 |
| NHL | 1,000 | 411 | 589 |
| NFL | 223 | 0 | 223 |
| MLB | 730 | 382 | 348 |

All current-season NBA, NHL and NFL games, then a seeded random draw from MLB 2026 and 2025-26 NBA and NHL to 2,800 calls. No pull
errors, no empty games. 5 MLB 2026 games dropped for a start time that did not match (the other starts missing are 2025 MLB, outside the sample).

## Fees used
Taker `0.07 x p x (1-p)` a contract for all four sports, MLB at full fee (the operator's 12-23 correction, applied before anything was
scored). `money.py` and `kalshi_fees.json` were not used or edited. No per-order rounding, which slightly flatters both sides.

## Method and checks
M7 event study (does the move survive costs on held-out games), M1 (calibration after the move), M4 (one primary test, BH on the rest),
chosen because the question is one reaction with many possible places to look. Checked: the fit / judge split is by date and judged once;
games, not jumps, are the cluster; scoring is net at a price that was quoted after the jump; the family count is reported.
Web check: published in-play soccer work reports both under- and over-reaction after goals, mostly corrected within minutes.

## Not verified
- Depth at the touch and fills. Candles carry no size.
- Anything faster than a minute. A spike that reverts inside a minute is invisible here.
- Game clock and score. "Quarter" is elapsed wall time, and a jump is not tied to a named goal or run.
- Markets other than game winner (spreads, totals, props).
- NFL has no fit games. MLB and the older NBA / NHL seasons are random subsets.
- The start rule was checked against stored start times (NHL 678/678, NBA 626/628, NFL 190/198, MLB 50/56), not for every game.

Code: `pull.py`, `score.py` (`--from-table` re-scores from `jumps.csv`). Table: `jumps.csv`. Output: `results.json`.
