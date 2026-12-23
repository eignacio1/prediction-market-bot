# W173.2 RESULT - NHL overs test and tree refit (2025-26)

## Written before any outcome was joined (prices only)

- Games pulled 764: fit 241 (of 752 eligible before 02-01; the 3,550-call cap stopped the drawn pull, evenly by month), judge 523 (every eligible game from 02-01; 0 missing). The queue block's "about 650 judge games" does not exist in this season.
- Markets 4,617; 868 had no usable last quote.
- Overs judge: 806 rows, 469 games (667 total rungs, 139 goal rungs). Detectable effect 4.1c a contract (not the 2.5 to 3c the amendment estimated). Half spread plus fee 2.2c.
- Overs fit: 109 rows, 104 games. Detectable effect 9.8c.
- So a true effect of 2.9c at the touch is below what this sample can reliably see.

## 1. The overs test (the answer first)

**No. Taking the under or the no on cheap NHL overs before the game lost money. Hypothesis closed (EXP-W173.2, parked for R&D).**
Buy NO at the last quote before start, judge games (02-01 to the end), one contract, today's fees, 90% interval clustered by game.

| Judge | rows / games | net at the touch | net at the mid (fee paid) | mid, no fee |
|---|---|---|---|---|
| **All (primary)** | 806 / 469 | **-3.3c (-6.2 to -0.8)** | -2.1c (-4.9 to +0.4) | -1.1c (-3.9 to +1.5) |
| Totals 2-25c | 667 / 459 | -2.4c (-5.4 to +0.5) | -1.5c (-4.5 to +1.4) | -0.4c |
| "1+ / 2+ goals" 2-20c | 139 / 127 | -7.9c (-13.3 to -3.1) | -4.9c (-10.2 to -0.1) | -4.2c |

- **It does not fail only at the touch.** It also fails at the mid. The spread takes about 1.2c and the fee about 1.0c, on top of a
  mid that was already not too high: these contracts traded at 17.8c and hit 18.9% of the time.
- By price at the touch: 2-5c -5.8c (28 rows), 5-10c -4.1c (38), 10-15c -4.6c (115), 15-25c -2.9c (625).
- By time to start at the touch: 24 h -6.6c, 6 h -3.8c, 2 h -3.8c, last quote -3.3c.
- Fit games (109 rows, 104 games): -8.9c (-16.4 to -1.5). Same sign.
- Checks: quote at most 1 h old with volume in that hour -3.7c (574 rows); without the best three games -3.6c; without the 5.5 and
  6.5 rungs (only the drawn games have them) -3.3c.
- Detectable effect, from prices alone: 4.1c. A 2.9c gain could have been missed. The measured result is on the other side of zero.
- Not tested: buying the YES on these markets. The goal-scorer rungs resolved yes 15.5% against an 11.2c mid, on 139 rows from a
  by-family split, so it is a lead to pre-register, not a finding.

**Against W172.1:** that gain was makers on taker prints under $10, mostly in game. It does not carry to a taker of the other side
before the game. It neither confirms nor closes the in-game maker result.

## 2. The routed tree

Fit 241 games, judge 221 (the drawn games), 5,231 and 6,171 rows. 118 leaves seen, 12 kept an arm. **Hypothesis closed (EXP-W173.2,
parked for R&D).**

| | rows / games | net at the touch |
|---|---|---|
| **Routed tree (primary)** | 353 / 195 | **-3.2c (-7.6 to +0.9)**; detectable 6.1c |
| puck line | 117 / 92 | -5.2c (-12.0 to +1.8) |
| total | 168 / 129 | +0.6c (-5.9 to +6.8) |
| winner | 68 / 68 | -9.3c (-18.4 to -0.3) |
| Serving `leaf_map.json`, same judge games | 1,467 / 221 | -1.5c (-3.7 to +0.6) |
| Tree minus serving, paired | 1,584 / 221 | +0.6c (-1.5 to +3.0) |

- No leaf passes Benjamini-Hochberg at q 0.10 (10 leaves had 10 judge games). Fit values of +3 to +12c mostly turned negative on judge.
- The serving map is not replaced. `leaf_map_challenger_w173_nhl.json` stays in this folder.
- Serving rows with no point-in-time model probability (MODEL_FADE) score as no bet, and goal markets have no serving cell.

**Can back-to-back, the starting goalie or expected-goals form flip a leaf?** In fit, yes; out of sample, not reliably. 136 splits tried
across five factors, 25 flips, 8 held their sign on judge. For the three asked about: back-to-back 2 of 5, goalie 1 of 1, expected-goals
form 1 of 6. None is applied.

## 3. What it means

- There is nothing to send: no order is proposed, Kelly 0. Cheap-over rows ran about 8 a game night (806 over about 100 nights,
  with only two total strikes on most late games).
- **Dollars resting at those prices: not measured.** There is no book history, and the 12-23 snapshot had no open NHL total or goal
  market. The nearest proxy is contracts traded in the quote's hour, median 63 a market (both sides, not resting size).
- **Forward test:** none is owed, because neither named test passed. If the goal-scorer lead is picked up, pre-register it first, and
  run `book.py` from the next slate (12-26) to get the resting size.

## Method and limits

- Method: realised net at the price a taker pays, clustered by game, because a calibration gap at the mid cannot be traded.
- Games: 764 pulled (241 fit of 752 eligible, stopped by the 3,550-call cap; 523 judge of 523, split on the ET game date). About 111
  games had no total market, all before February.
- Calls: 3,545 main + 1,167 extra, plus about 8 probe and snapshot calls.
- 868 of 4,617 markets had no usable last quote and are not in the overs rows.
- Departures, both in SPEC.md: rungs by fixed strike, not `volume_fp`; a SPEC amendment raised the overs judge sample before any
  outcome was read.
- Not verified: that a quoted touch would have filled; that the starting goalie was announced before the 2 h quote; fees in force on
  the game date (today's table is used); settlement of each goal market against the box score.

`EXP-W173.2 · EXPLORATORY · one look per named test · no capital`
