undecided (H-POST-1): no policy survives; settling the pooled number takes about 12,000 worst-case fills (we have 250), which means months of new games

# W172.2: if we posted a price, would anyone good trade with us?

**Last reviewed:** 2026-12-22. EXPLORATORY look-back, one look. No order, no switch, Kelly 0. Rules fixed in `SPEC.md` before scoring.
Methods: M3 (queue bounds, adverse selection, markouts), M5 (replay of a policy not run), M4 (BH, game-clustered).

## Short answer
- **No posted policy is above zero in the worst case on both periods with a judged interval clear of zero.** No survivor.
- **Posted bids earned about nothing.** Join, judge period, all families: net per fill **+0.6¢ [-0.9, +2.1] best**, **-0.3¢ [-4.8, +4.4] worst**.
  Opposite signs, so undecided. Per post: +0.2¢ best, -0.0¢ [-0.3, +0.3] worst.
- **Posting beat taking by about 2¢ per opportunity**, counting the trades it missed as zero: +2.2¢ [+1.7, +2.7] best, +2.0¢ [+1.7, +2.3] worst
  (join, judge). Taking the same side at the same minute lost 2.0¢. This was measured with **no signal** (both sides, every post). With a
  signal, the missed trades may be the good ones; that is not tested here.
- **You do get picked off when you are last in line.** 5 minutes after a worst-case fill the mid is **0.5¢ below** our price [-0.7, -0.4]
  (judge; -0.2¢ [-0.5, +0.1] in fit). First in line it is 0.4¢ above (about the half spread). On posts that did not fill, the price ran 0.9¢ away without us.
- **Held to settlement, filled against unfilled:** judge 0.0¢ best, -1.0¢ [-5.9, +4.0] worst; fit -0.8¢ best, **-7.3¢ [-13.6, -1.0] worst**.
- Improving by 1c: judge all-family +13¢ / +18¢ per fill on 29 / 25 fills, fit -6¢ / -6¢. The two periods disagree, so it is noise until shown otherwise.

## What looks good and is not
- BH q 0.10 passes two cells on the **best** case only: join NBA total (+12.3¢, but fit was -10.4¢) and join NHL team total (+16.9¢, 37 fills).
  Neither passes the worst case. The BH set for the worst case had three judged cells and none passed.
- Improve NBA points has a worst-case judge interval clear of zero (+27.6¢ [+7.3, +52.4]) on **8 fills in 7 games**, under the 20-game floor.
- MLB had no judge games, so no MLB cell could survive.

## What would settle it
About 12,000 worst-case fills to see +1¢ pooled (one-sided 5%, 80% power, scaled from the 250-fill interval), about 48 times this sample.
This is a floor: the sample takes one market per game, and more markets from the same games are correlated, so they add less than 48 times
the information. Past data does not hold enough games, so it takes months of new ones, best recorded as resting orders that show the real
queue position. The likely prize is small: the pooled per-post number is within ±0.3¢ of zero. The more useful next step is the question
this did not ask: post against take **on the trades an arm already wants** (DESK-HOW).

## Both bounds by family (cents per contract, 90% game-clustered)

### JOIN

| family | period | posts | fill rate best / worst | fills (games) best / worst | net per fill, BEST | net per fill, WORST | filled − unfilled, best / worst | post − take per post, best / worst |
|---|---|---|---|---|---|---|---|---|
| NBA-GAME | fit | 204 | 91% / 19% | 186 (34) / 39 (25) | -1.2 [-3.6, +1.0] | -17.2 [-27.9, -7.8] | -15.0 / -21.5 | +0.9 / -1.3 |
| NBA-GAME | judge | 366 | 93% / 25% | 339 (61) / 91 (51) | -0.9 [-2.1, +0.3] | +1.4 [-4.9, +7.7] | -14.0 / +1.7 | +1.2 / +2.4 |
| NBA-TOTAL | fit | 198 | 15% / 6% | 30 (21) / 11 (9) | -10.4 [-22.7, +2.8] | -32.1 [-47.1, -13.1] | -13.3 / -34.9 | +0.8 / +0.6 |
| NBA-TOTAL | judge | 364 | 17% / 6% | 62 (34) / 21 (18) | +12.3 [+4.4, +21.2] | +14.0 [-0.6, +29.3] | +14.0 / +14.1 | +4.1 / +2.8 |
| NBA-TEAMTOTAL | fit | 202 | 5% / 0% | 10 (8) / 0 (0) | +15.2 [-13.3, +42.3] | – | +14.4 / – | +3.3 / +2.6 |
| NBA-TEAMTOTAL | judge | 354 | 7% / 2% | 25 (16) / 8 (8) | +2.1 [-14.6, +18.7] | -23.2 [-50.0, +6.8] | +0.9 / -25.1 | +2.5 / +1.8 |
| NBA-PTS | fit | 188 | 23% / 10% | 43 (25) / 18 (13) | -4.5 [-13.7, +4.8] | -7.3 [-25.5, +8.7] | -8.7 / -10.6 | +2.5 / +2.8 |
| NBA-PTS | judge | 334 | 25% / 10% | 83 (44) / 35 (26) | -2.0 [-9.1, +4.8] | -6.9 [-17.0, +4.2] | -4.1 / -8.9 | +1.7 / +1.5 |
| NHL-GAME | fit | 204 | 75% / 8% | 153 (34) / 17 (14) | +1.2 [-4.0, +6.4] | -5.2 [-26.5, +16.8] | +4.1 / -5.9 | +3.1 / +1.8 |
| NHL-GAME | judge | 360 | 76% / 10% | 274 (60) / 36 (32) | -0.2 [-3.8, +3.2] | +4.7 [-8.3, +18.3] | -1.2 / +5.1 | +2.0 / +2.6 |
| NHL-TOTAL | fit | 194 | 30% / 6% | 58 (25) / 12 (10) | +1.1 [-4.2, +7.0] | +13.3 [-12.9, +37.2] | -1.6 / +11.8 | +3.6 / +4.1 |
| NHL-TOTAL | judge | 338 | 30% / 5% | 100 (38) / 18 (15) | -0.5 [-5.1, +4.6] | -6.8 [-27.1, +14.1] | -1.5 / -7.8 | +1.5 / +1.3 |
| NHL-TEAMTOTAL | fit | 194 | 4% / 1% | 8 (6) / 2 (2) | +18.8 [-12.5, +46.5] | +37.0 [+9.0, +65.0] | +18.6 / +36.4 | +2.8 / +2.4 |
| NHL-TEAMTOTAL | judge | 340 | 11% / 2% | 37 (26) / 6 (5) | +16.9 [+7.1, +25.9] | +12.0 [-39.7, +48.8] | +18.0 / +11.4 | +3.9 / +2.3 |
| NHL-PTS | fit | 192 | 12% / 6% | 23 (16) / 12 (10) | -4.0 [-24.3, +14.4] | +8.9 [-15.7, +30.4] | -7.0 / +7.2 | +3.0 / +4.0 |
| NHL-PTS | judge | 334 | 9% / 3% | 30 (23) / 10 (9) | -5.3 [-22.4, +10.6] | -22.5 [-43.6, +2.1] | -7.0 / -24.3 | +1.9 / +1.7 |
| NFL-TOTAL | fit | 200 | 52% / 6% | 103 (33) / 11 (10) | +2.6 [-0.0, +5.5] | -5.1 [-23.3, +13.1] | +5.0 / -5.6 | +3.1 / +1.4 |
| NFL-TOTAL | judge | 344 | 42% / 5% | 143 (53) / 18 (17) | -2.3 [-5.6, +0.7] | -2.6 [-16.9, +12.5] | -4.5 / -3.1 | +0.7 / +1.5 |
| NFL-TEAMTOTAL | fit | 190 | 16% / 2% | 30 (17) / 3 (3) | +8.9 [-0.7, +20.2] | +13.3 [-42.0, +50.0] | +9.8 / +12.9 | +3.1 / +1.9 |
| NFL-TEAMTOTAL | judge | 336 | 20% / 2% | 68 (36) / 7 (7) | +5.4 [-2.8, +12.9] | +13.4 [-17.0, +43.0] | +5.9 / +13.0 | +2.8 / +1.9 |
| MLB-TOTAL | fit | 268 | 47% / 3% | 125 (41) / 9 (9) | -1.1 [-4.4, +2.1] | +3.2 [-19.6, +25.9] | -3.1 / +2.8 | +1.3 / +1.9 |
| MLB-TEAMTOTAL | fit | 268 | 22% / 5% | 60 (33) / 14 (12) | +4.2 [-5.5, +14.1] | +1.7 [-16.3, +19.9] | +4.5 / +1.0 | +3.0 / +2.2 |

### IMPROVE

| family | period | posts | fill rate best / worst | fills (games) best / worst | net per fill, BEST | net per fill, WORST | filled − unfilled, best / worst | post − take per post, best / worst |
|---|---|---|---|---|---|---|---|---|
| NBA-TOTAL | fit | 72 | 7% / 7% | 5 (4) / 5 (4) | -1.7 [-29.6, +44.6] | -1.7 [-29.6, +44.6] | -2.7 / -2.7 | +3.1 / +3.1 |
| NBA-TOTAL | judge | 72 | 4% / 3% | 3 (3) / 2 (2) | +4.9 [-3.1, +11.8] | +8.9 [+5.9, +11.8] | +4.6 / +8.6 | +2.7 / +2.8 |
| NBA-TEAMTOTAL | fit | 98 | 2% / 2% | 2 (2) / 2 (2) | +31.5 [-6.0, +69.0] | +31.5 [-6.0, +69.0] | +30.9 / +30.9 | +3.9 / +3.9 |
| NBA-TEAMTOTAL | judge | 140 | 4% / 4% | 5 (4) / 5 (4) | -0.6 [-33.0, +33.0] | -0.6 [-33.0, +33.0] | -1.7 / -1.7 | +2.9 / +2.9 |
| NBA-PTS | fit | 104 | 16% / 13% | 17 (13) / 14 (12) | +2.9 [-13.7, +20.1] | +5.6 [-13.3, +23.8] | +0.4 / +3.5 | +5.3 / +5.6 |
| NBA-PTS | judge | 78 | 10% / 10% | 8 (7) / 8 (7) | +27.6 [+7.3, +52.4] | +27.6 [+7.3, +52.4] | +29.3 / +29.3 | +6.3 / +6.3 |
| NHL-GAME | fit | 12 | 58% / 58% | 7 (3) / 7 (3) | -36.4 [-52.4, -30.0] | -36.4 [-52.4, -30.0] | -88.8 / -88.8 | -17.6 / -17.6 |
| NHL-TOTAL | fit | 30 | 7% / 7% | 2 (2) / 2 (2) | -9.0 [-13.0, -5.0] | -9.0 [-13.0, -5.0] | -20.8 / -20.8 | +11.8 / +11.8 |
| NHL-TEAMTOTAL | fit | 44 | 0% / 0% | 0 (0) / 0 (0) | – | – | – / – | +2.6 / +2.6 |
| NHL-TEAMTOTAL | judge | 48 | 4% / 4% | 2 (2) / 2 (2) | +31.5 [-8.0, +71.0] | +31.5 [-8.0, +71.0] | +32.3 / +32.3 | +4.0 / +4.0 |
| NHL-PTS | fit | 94 | 6% / 6% | 6 (6) / 6 (6) | -14.2 [-57.5, +30.3] | -14.2 [-57.5, +30.3] | -17.9 / -17.9 | +3.9 / +3.9 |
| NHL-PTS | judge | 110 | 9% / 7% | 10 (8) / 8 (6) | +10.3 [-16.4, +31.0] | +19.4 [-8.6, +39.1] | +10.2 / +19.8 | +4.1 / +4.6 |
| NFL-TOTAL | judge | 2 | 0% / 0% | 0 (0) / 0 (0) | – | – | – / – | +1.7 / +1.7 |
| NFL-TEAMTOTAL | fit | 12 | 0% / 0% | 0 (0) / 0 (0) | – | – | – / – | +2.5 / +2.5 |
| NFL-TEAMTOTAL | judge | 28 | 4% / 0% | 1 (1) / 0 (0) | -14.0 [-14.0, -14.0] | – | -15.2 / – | +1.8 / +2.3 |
| MLB-TOTAL | fit | 2 | 50% / 50% | 1 (1) / 1 (1) | -2.0 [-2.0, -2.0] | -2.0 [-2.0, -2.0] | -5.0 / -5.0 | +0.7 / +0.7 |
| MLB-TEAMTOTAL | fit | 20 | 0% / 0% | 0 (0) / 0 (0) | – | – | – / – | +2.9 / +2.9 |

## By side, hours to start and spread (net per fill; descriptive, never survivors)

| policy | cut | fit BEST | fit WORST | judge BEST | judge WORST |
|---|---|---|---|---|---|
| join | all | +0.5 [-1.3, +2.3] | -5.9 [-11.8, +0.0] | +0.6 [-0.9, +2.1] | -0.3 [-4.8, +4.4] |
| join | side=yes | -1.2 [-7.3, +5.0] | -12.6 [-23.0, -1.6] | -1.8 [-6.9, +3.2] | -2.3 [-10.4, +6.0] |
| join | side=no | +1.5 [-3.8, +6.8] | -2.5 [-10.7, +5.7] | +2.3 [-2.2, +6.7] | +1.2 [-6.0, +8.5] |
| join | lead=6.0 | +2.4 [-1.8, +6.7] | -9.4 [-25.4, +6.6] | +0.7 [-2.4, +3.9] | +5.8 [-7.6, +19.2] |
| join | lead=2.0 | -0.3 [-3.1, +2.6] | -15.9 [-28.5, -3.1] | +1.2 [-1.0, +3.5] | -4.5 [-13.9, +4.9] |
| join | lead=0.5 | +0.2 [-1.9, +2.2] | -2.0 [-9.1, +5.6] | +0.2 [-1.4, +2.0] | +0.0 [-5.8, +5.9] |
| join | spread=1c | +0.5 [-1.2, +2.2] | -5.3 [-11.8, +1.0] | -0.4 [-1.9, +1.1] | +0.4 [-4.4, +5.4] |
| join | spread=2c | +3.3 [-3.8, +10.7] | -4.6 [-21.3, +12.1] | +6.5 [+0.7, +12.0] | -6.5 [-19.8, +7.2] |
| join | spread=3-5c | -4.3 [-17.3, +9.6] | -4.3 [-28.0, +17.8] | +19.9 [+6.7, +32.2] | +9.0 [-9.1, +22.4] |
| join | spread=6c+ | -10.2 [-48.8, +33.8] | -57.2 [-75.0, -39.4] | +0.0 [+0.0, +0.0] | – |
| improve | all | -6.4 [-17.7, +6.5] | -6.1 [-18.1, +7.4] | +13.3 [+1.1, +25.2] | +18.1 [+5.6, +30.8] |
| improve | side=yes | +29.2 [+7.4, +51.1] | +31.9 [+7.0, +56.4] | -14.0 [-26.6, +0.3] | -14.0 [-29.0, +5.3] |
| improve | side=no | -13.9 [-27.8, +1.1] | -13.5 [-28.0, +2.3] | +18.9 [+4.8, +32.1] | +24.3 [+9.8, +37.4] |
| improve | lead=6.0 | +3.0 [-25.2, +30.5] | +2.0 [-29.7, +32.4] | +18.3 [-3.6, +40.1] | +22.9 [-1.3, +46.7] |
| improve | lead=2.0 | -20.8 [-37.9, -1.8] | -19.6 [-38.2, +1.0] | +10.9 [-22.7, +42.4] | +22.7 [-9.6, +51.0] |
| improve | lead=0.5 | -1.1 [-15.0, +13.2] | -0.7 [-15.5, +14.7] | +11.6 [-2.7, +25.8] | +13.1 [-3.6, +30.1] |
| improve | spread=3-5c | -6.2 [-18.6, +7.3] | -5.3 [-18.3, +8.6] | +13.8 [+1.4, +25.5] | +18.9 [+5.7, +31.2] |
| improve | spread=6c+ | -7.2 [-40.4, +28.5] | -11.2 [-49.8, +32.8] | -1.0 [-1.0, -1.0] | -1.0 [-1.0, -1.0] |

No cut holds its sign across periods under both bounds. Wide spreads do not help by themselves: join at 6c+ was -57¢ worst case in fit.

## Contracts a night
Join, one contract per post, both sides at all three times, on every listed market with volume (judge window, per calendar day; NFL
averaged over all 47 days). This is the count of filled one-contract posts, not what size would fill.

| family | fills a night, best | worst | median contracts traded below our price, per worst fill (judge, join) |
|---|---|---|---|
| NBA-GAME | 74 | 20 | 3,065 |
| NBA-TOTAL | 197 | 67 | 66 |
| NBA-TEAMTOTAL | 105 | 34 | 17 |
| NBA-PTS | 458 | 193 | 55 |
| NHL-GAME | 66 | 9 | 1,819 |
| NHL-TOTAL | 111 | 20 | 608 |
| NHL-TEAMTOTAL | 45 | 7 | 107 |
| NHL-PTS | 155 | 52 | 33 |
| NFL-TOTAL | 100 | 13 | 105 |
| NFL-TEAMTOTAL | 67 | 7 | 219 |
| **all** | **1378** | **420** | |

## Fees used
The 12-23 operator addendum, not `money.fee()` (stale; block 172.6 owns it). Taker 0.07 p(1-p) on every series. Maker 0.0175 p(1-p) on
KXNBAGAME, KXNBATOTAL, KXNFLTOTAL, KXNHLGAME (and the spread series, not used here); zero on team totals, props, NHL total and MLB.
Unrounded: Kalshi rounds up to the cent per order, so a real one-contract order would do slightly worse, on both posting and taking.

## Sample, and where it fell short
1,080 markets pulled, 1,032 with a two-sided quote, 6,938 posts, 2,900 calls (the cap). The SPEC aimed at about 1,400: listing and the
game milestones cost more calls than planned. Cells got 34 fit and 60-61 judge games instead of 45 and 80 (MLB 45 instead of 60). Cells were
pulled round-robin, so the cut is even.

## Not verified
- Our real place in the queue. The two bounds bracket it; cancels ahead of us are invisible in prints.
- That our order would not have changed what others did (one contract).
- Start times are Kalshi milestone `start_date`, not checked against actual tip or first pitch.
- Candidates are settled markets with volume above zero: this selects on trading, not on the result.
- Taker direction was checked against quotes: 99% of YES-taker prints sit at the ask and 99% of NO-taker prints at the bid. YES takers are
  89% of contracts.
- H-EDGE-4 (snapshots 19-30 minutes apart) found quoting lost 8-13¢ gross. This replay on real prints finds about zero. The two were not
  reconciled market by market.

## Reproduce
`python3 score.py --posts` (from the committed `posts.parquet`, gives `results.json` exactly). `python3 pull.py` rebuilds `cache/`.

## Outside practice (10-minute search)
Fill models on prints with queue bounds, and markouts, match current practice:
[PredictionMarketBench](https://arxiv.org/html/2602.00133v1) (Kalshi replay with a queue behind displayed size),
[Albers et al.](https://arxiv.org/html/2502.18625v2) (fill likelihood and post-fill return are negatively related),
[Bartlett and O'Hara on Kalshi adverse selection](https://law.stanford.edu/2026/04/21/adverse-selection-in-prediction-markets-evidence-from-kalshi/).
These were read as search summaries only.
