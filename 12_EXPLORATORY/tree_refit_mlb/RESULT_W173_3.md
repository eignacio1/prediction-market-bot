# W173.3: the MLB engine and tree against Kalshi's 2026 prices (EXPLORATORY)
**Last reviewed:** 2026-12-23. SPEC.md (with Amendments 1 and 2) was committed before the look; `results.json` holds every number. One judge look.

## Does the MLB engine know anything Kalshi's price does not?
**Nothing we could detect, on totals, team totals, run lines and the winner, engine as built.** Hypothesis closed (EXP W173.3, parked for R&D).
Judge = games after 2026-07-15 (186 drawn plus 600 added). Intervals are 90%, clustered by game. Cents a contract, after spread and today's full fee.

| Question | Number | Reading |
|---|---|---|
| (a) Take the side the corrected engine prefers (the one test) | **-2.5c [-5.0, -0.1]** a game, 729 games | loses |
| Same, original draw alone | -2.7c [-6.8, +1.2], 185 games | same direction, wider |
| Same, uncorrected engine | -2.7c [-5.0, -0.3] | the correction does not rescue it |
| Engine added to the price (`c`, fit games, last quote) | -0.48 [-1.05, +0.13] | no weight; `c` had to be above zero |
| Judge log loss with the engine, minus without | +0.0006 [-0.0016, +0.0028] | no improvement |
| Price move 2 h to last, as a share of the engine-price gap (the reading that counts) | 0.006 [-0.004, +0.017] | the price does not move toward it |
| Same, 6 h to last (lineup-contaminated) | 0.042 [0.027, 0.058] | not evidence: the engine held lineups the price had not seen |
| Same, 24 h to last (lineup-contaminated) | 0.15 [0.11, 0.19] | the same |

The price also has the lower Brier score in all four families (point estimates, no interval): total .2447 vs .2479, team .2495 vs .2511,
run line .2293 vs .2312, winner .2387 vs .2429. The families for test (a) are descriptions: winner -4.4c [-7.9, -0.7]; the other three span zero.
Smallest effect test (a) could see: about 3.4c. A smaller positive one is not ruled out by the SPEC's power, though this interval sits below zero.

**Correction applied** (logit shift per family, fit on 1,444 fit-period store games, no price): total +0.33, team total +0.15, run line +0.08, winner +0.09.
Raw engine over 7.5 / 8.5 / 9.5 pooled was 41.5% against 49.3% real in the fit period.

## The tree
**It routed nothing: all 153 leaves are no bet on fit** (246 fit games, 6,816 rows). The one primary test therefore has zero routed contracts.
The best leaf's pooled lower bound was -1.2c. Pooled over every fit row: ride -5.3c, fade -1.0c, follow -2.4c, model -5.5c.

| Arm | MLB on this 2026 data |
|---|---|
| Ride | not routed |
| Fade | not routed |
| Follow | not routed |
| Model | not routed |
| Pot of gold (fade at 92-98c) | **not tested**: these fixed strikes gave no rows there (85-92c: 4 fit rows, 1 judge row) |

This closes this map on these eight contracts, not an arm.

- **Against the serving map, same judge rows:** the serving map took 653 rows in 110 games at -3.8c [-6.6, -0.9]. No bet beats it by 0.46c a
  row [0.14, 0.79]. The serving map was fit on 2026 rows, so this is not held out for it, which leans in its favour.
- **Described only, found after looking:** favoured 65-80c, fade on judge +3.3c [-2.2, +8.8]; 80-85c rests on 7 rows. Neither is a finding.
- **L01, L02, R03, R04** were found on 2026 data and are not confirmed here. The one related cut printed: riding totals late in a tight book,
  fit -4.3c [-7.3, -1.3], judge -3.6c [-7.4, -0.0].
- Median spread was 2c at 24 h and 1c from 6 h in.

## 2027 questions (DRAFT: nothing here is pre-registered)
1. **Should an MLB entry wait at all inside 6 h?** 2026: waiting from 6 h to last saves 0.31c [0.14, 0.48] (W172.4). Sample: 2027's 2,430
   games detect about 0.11c. Changes: the router's entry time (enter any time inside 6 h, or wait).
2. **Do the ride and longshot cells found on 2026 hold on new games, pooled?** 2026: R03 +8.7c on 117 games, R04 +21.7c on 30 (BUDGET.md),
   both found on that data. Sample: about one position a game over 2027 detects about 2.3c. Changes: whether those leaves get a ride or fade arm.
3. **Does a rebuilt engine (home-field term, current-season league rates, lineups as known at quote time) add to the price?** 2026: `c` = -0.48
   [-1.05, +0.13] on 246 games. Sample: a full season would narrow that interval to roughly a third (square-root rule, not simulated).
   Changes: whether MLB gets a model arm. It needs lineup post times recorded from Opening Day.

## Counts and limits
- Games: 1,038 pulled, 6 doubleheaders dropped, 0 settlement disagreements. Fit 246, judge 186 original plus 600 added. 4,633 contracts, 16,757 quote rows.
- Calls: 3,570 main, 1,199 extra. 1,775 contract-times had no usable quote, mostly at 24 h. Last-quote median age 0.25 h.
- **Not verified:** lineup post times (2 h is assumed to be after them); whether the 1,200th extra contract was cut by the cap; hourly candles only, no depth and no fill.
- **Disclosure (before Amendment 1):** a code test joined real results to pulled prices in a scratch file, shuffling outcomes before computing; a
  settlement check printed ticker, result and box score for ten contracts. No price-move or engine number was seen.

## Method
M5 (engine side, tree and serving map on the same rows), M1 (correction and coefficients fit held out, frozen before judge), M4 (detectable
effect stated first). Expert's first rejection: the 6 h price move, because of the lineup leak; fixed by Amendment 2 before any judge number.
Failure modes checked: lineup leak (2 h is the reading); contracts of one game clustered; level bias corrected on fit games only; one look.
Not handled: lineup timing is assumed; families carry no multiple-test correction.
LIBRARY: M1 - an engine run on as-played lineups makes a price-move test from before lineups post look positive (6 h slope 0.042, 2 h slope 0.006).
