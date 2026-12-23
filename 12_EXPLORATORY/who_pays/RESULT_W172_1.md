# W172.1 — who pays: taker vs maker on Kalshi sports trades

EXPLORATORY, 2026-12-23. Spec: `SPEC.md` (committed before any pull). Code: `pull.py`, `score.py`, `checks.py`. Tables: `games.parquet`, `cells.csv`, `accounting.json`.

## Answer first

**One family holds a pool: NHL game totals.** 2 of 190 testable cells pass the bar (maker net above zero on fit and judge, judge interval clear of zero after BH). They overlap, so this is one pool, not two.

| Cell (KXNHLTOTAL) | games fit / judge | maker ¢/contract fit → judge (90%) | all makers, $/night (90%) | share of family volume |
|---|---|---|---|---|
| taker print under $10 | 27 / 58 | +3.6 → **+4.2** (2.5 to 6.1) | **6,600** (3,500 to 10,000) | 8.9% |
| taker price 0–10¢ (overlaps the row above) | 24 / 57 | +1.3 → +2.9 (1.7 to 4.1) | 4,000 (1,800 to 6,600) | 7.9% |

Two limits on using it:

- **A resting order cannot choose who takes it.** NHL totals as a whole paid makers +0.6¢ (90% −5.0 to +5.7), not distinct from zero. The under-$10 pool describes who loses; it is not a quote we can post. The 0–10¢ price is something a maker can choose.
- **The 0–10¢ pass is the weaker one.** Makers lost in 0 of 24 fit games and 3 of 57 judge games. A t-test on that payoff shape (many small wins, rare large losses) overstates the evidence. Weighting games equally cuts judge from +2.9¢ to +0.8¢.

A pool is what **all** makers earned together. It is not what we would have earned: queue position and fill odds are not in public prints.

## The payer (NHL totals, under-$10 prints, judge)

- **Who:** very small bettors, mostly in game. The median such order was **$1.32** (16,472 sampled orders); 68% of the cell's contracts came from orders under $10 in total, the rest are slices of larger orders. Average price paid 23.6¢.
- **Size of the payment:** they staked about $37,000 a night and lost about $7,900 (21%) including the taker fee. Makers kept about $6,600 (maker fee on NHL totals is zero); the difference is fees.
- **Where:** in game $5,000 a night (+3.4¢), 0–6 h before $1,100 (+13.8¢), earlier $500 (+15.4¢). Taker YES (over) $5,200, taker NO $1,400. On fit, taker NO was −$260, so the pool is mainly **over** buyers.
- **Why they keep doing it (inference, not measured):** a $1 ticket on "one more goal" is bought for the game, not for price; a 4¢ overpayment is invisible at that size.
- **What would make it stop:** more makers competing the spread down, a Kalshi maker fee on NHL totals, or a schedule change. At the price paid, a 0.0175 maker fee (about 0.3¢) would not remove it.
- **Without the best 3 judge games** the pool is still $3,800 a night. Equal-game mean +3.4¢. Makers lost in 17 of 58 games.

## Held on fit, failed on judge

82 testable cells had maker net above zero on fit and did not pass. The largest by fit dollars:

| Cell | maker ¢ fit → judge |
|---|---|
| Pooled NBA+NFL+NHL, taker NO | +3.0 → +2.0 (interval spans zero) |
| Pooled, favourite (taker price 50¢+) | +3.1 → −4.2 |
| Pooled, 60–75¢ | +15.8 → −3.9 |
| Pooled, 50–60¢ | +4.5 → −8.7 |
| KXNFLTD, in game | +9.7 → −6.9 |
| KXNFLTOTAL, 60–75¢ | +29.8 → −7.9 |
| KXNFLTD, 0–10¢ (closest near miss) | +1.4 → +2.7 (−0.06 to 4.6), p 0.026, fails BH; $186,000 a night |

Cells that cleared zero on judge without the BH correction, and were positive on fit: KXNHLTOTAL $10–100 and 10–25¢, KXNBATEAMTOTAL under $10, KXNBAREB 60–75¢. Candidates for a new pre-registration only.

## Family totals (maker net per contract, judge)

| Family | judge games | ¢ (90%) |
|---|---|---|
| NBA total / team total / PTS / REB | 58–59 | +1.7 / +4.2 / +1.7 / +2.7, each spans zero |
| NBA 3PT | 59 | **−6.7** (−12.5 to −1.3) |
| NHL total / team total / goal | 58 | +0.6 / +1.6 / −0.8, each spans zero |
| NFL total / team total / TD | 49 | −2.3 / +1.2 / −6.1, each spans zero |
| NBA / NFL / NHL winner | 18 | **−9.8** / **−13.5** / +7.8 (NHL spans zero) |
| Pooled NBA+NFL+NHL | 462 | −7.4 (−12.3 to −2.5) |

In this window makers as a group did **not** collect from takers overall. The pooled loss is contract-weighted and carried by in-game winner volume from 18 games a sport, so read it as this window, not as a law. Published work on Kalshi across all categories finds a favourite-longshot bias with makers doing better than takers ([Bürgi, Deng, Whelan](https://www.ifo.de/en/cesifo/publications/2026/working-paper/makers-and-takers-economics-kalshi-prediction-market)); the longshot cells here point the same way, the family totals do not.

MLB has no judge games (season over): fit only, counts for nothing.

## How it was measured

- **Methods:** M7 (who is on the other side), M3 (taker and maker accounting on every print), M4 (BH at q 0.10, game-clustered bootstrap). Chosen because the question is a transfer between two sides of one trade; no forecast is involved.
- **Sample:** seed 172, games drawn uniformly, one market per game drawn by volume. 1,042 of 1,158 planned games, 806,106 prints, 132M contracts, 2,900 of 2,900 calls.
- **Fees (W172 addendum, not `money.fee()`):** taker 0.07·p(1−p) every series; maker 0.0175·p(1−p) on KXNBAGAME, KXNBATOTAL, KXNFLGAME, KXNFLTOTAL, KXNHLGAME, KXMLBGAME; zero on the rest. $0.0001 round-up.

## Failure modes checked

- Taker gross + maker gross = 0 on every print (largest residual 1.5e-11).
- Fee vector against exact decimal arithmetic: 1,720 checks, 0 mismatches.
- Side convention: taker-YES prints sit a median 1.0¢ above taker-NO prints in the same window (79% of 1,468 windows above, 14% below).
- Weights: estimated contracts against listed volume are within about 20% for most cells; game winners range 0.56–1.57 and KXNFLTD fit is 1.98. Winner and NFL TD dollar figures are rough.
- Skew and concentration: leave-best-3-out and equal-game weighting on the passing cells (above).
- Sealed H-POOLED-1 games excluded by `seal.py`. No block trades appeared in the sample.

## Not verified

- Queue position, fill odds, or what a new maker would earn.
- Settlement values are the API's; not cross-checked against box scores.
- MLB start times come from the ticker and were not independently checked.
- A slice with thousands of prints within seconds would be truncated without a count (not expected at these sizes).
- The addendum's fee schedule was taken as given.
- Short of the block's aim of 60+ judge games: NBA and NHL ladder families reached 55–59; winners 18.
- The time strata before 3 h are an addition to the block's design (declared in `SPEC.md`).

## Consequence

A forward, pre-registered test of resting on the NHL-total 0–10¢ side against takers, on games after 12-22, measuring fills as well as settlement. Until then nothing routes on this. The under-$10 finding is a description of the payer, not a leaf.
