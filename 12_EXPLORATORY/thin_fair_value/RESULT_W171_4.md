# W171.4: thin-book fair value from the liquid rungs (thesis T3)

**Nothing survives: of 17 family cells, none passes the bar.** Hypothesis closed (T3 on these families, parked for R&D). EXPLORATORY look-back,
one look at the judge set (games from 2026-12-01), no capital, kelly 0. Spec: `SPEC.md` (committed before any score). Code: `run.py`,
numbers: `results.json`.

## What it means
- Building a fair price for a wide-spread rung from the tight rungs beside it did not beat that rung's own mid, family by family, after counting
  17 tries. No cell passed both the blend test and the money test at the touch.
- Where the fair value disagrees with the thin mid, the disagreement is mostly **my curve**, not a careless book. The method misses liquid rungs
  by 1.0 to 1.7c on average and thin ones by 1.3 to 2.3c, so most of the gap is method error.
- **Much of the thin board cannot be priced this way at all:** 9,102 of 41,059 thin rows got a fair value. A rung is usually thin together with its
  neighbours. Steals: 17 filled of 3,478. NHL assists: none of 1,620. 2D / 3D have no ladder.

## Judge set, every tested cell
Gain = log-loss gain per row over the thin mid, **in thousandths**, 90% game-clustered interval. Net = cents per contract, 90% game interval.
"From mid" is the honest second number: it needs a resting order that nothing here shows would fill.

| cell (series, method) | train rows / games | judge rows / games | w | gain x1000 | p | trades / games / per night | net at touch | net from mid |
|---|---|---|---|---|---|---|---|---|
| KXNBA3PT ladder | 274 / 83 | 82 / 46 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 35 / 28 / 1.7 | +1.9 [-9.3, +12.5] | +5.8 [-5.5, +16.6] |
| KXNBAAST ladder | 131 / 73 | 60 / 41 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 25 / 22 / 1.2 | +7.6 [-4.3, +20.0] | +11.3 [-0.8, +23.6] |
| KXNBAPRA ladder | 33 / 26 | 21 / 18 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 1 / 1 / 0.0 | -21.1 [-21.1, -21.1] | -17.5 [-17.5, -17.5] |
| KXNBAPRA pra_parts | 410 / 108 | 108 / 44 | 0.21 | +3.04 [-0.18, +6.12] | 0.063 | 14 / 11 / 0.7 | +9.6 [-10.5, +29.6] | +13.7 [-6.5, +33.9] |
| KXNBAPTS ladder | 66 / 45 | 29 / 23 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 7 / 7 / 0.3 | -19.7 [-27.5, -10.3] | -15.9 [-23.5, -6.7] |
| KXNBAREB ladder | 224 / 91 | 81 / 43 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 21 / 16 / 1.0 | -6.5 [-16.1, +2.8] | -2.4 [-11.8, +6.8] |
| KXNBASPREAD ladder | 318 / 46 | 203 / 25 | 0.90 | +18.21 [+1.50, +31.73] | 0.037 | 37 / 11 / 1.8 | +1.0 [-8.8, +6.2] | +6.1 [-3.8, +11.5] |
| KXNBATEAMTOTAL ladder | 1703 / 146 | 252 / 54 | 0.10 | +0.20 [-0.08, +0.47] | 0.118 | 1 / 1 / 0.0 | +4.7 [+4.7, +4.7] | +7.5 [+7.5, +7.5] |
| KXNBATEAMTOTAL tt_cross | 3073 / 151 | 747 / 54 | 0.93 | +3.05 [-1.13, +7.55] | 0.131 | 0 | n/a | n/a |
| KXNBATOTAL ladder | 384 / 43 | 488 / 52 | 0.90 | +4.00 [-0.35, +8.38] | 0.067 | 0 | n/a | n/a |
| KXNFLPASSYDS ladder | 25 / 15 | 34 / 19 | 1.00 | -5.73 [-13.67, +4.62] | 0.836 | 1 / 1 / 0.1 | -26.3 [-26.3, -26.3] | -22.5 [-22.5, -22.5] |
| KXNFLRECYDS ladder | 255 / 39 | 439 / 42 | 1.00 | -18.65 [-38.08, -0.51] | 0.955 | 112 / 32 / 10.2 | +0.1 [-4.9, +4.5] | +3.5 [-1.6, +7.8] |
| KXNFLREC ladder | 77 / 36 | 182 / 37 | 0.72 | -7.36 [-18.96, +3.80] | 0.847 | 41 / 27 / 3.7 | -5.0 [-9.6, -1.5] | -2.2 [-6.7, +1.3] |
| KXNFLRSHYDS ladder | 124 / 31 | 191 / 36 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 67 / 21 / 6.1 | -3.7 [-13.8, +3.9] | -0.5 [-10.7, +7.1] |
| KXNFLTEAMTOTAL ladder | 120 / 32 | 72 / 24 | 1.00 | +12.30 [+0.46, +28.25] | 0.042 | 2 / 2 / 0.2 | +0.9 [+0.9, +0.9] | +3.5 [+3.5, +3.5] |
| KXNFLTEAMTOTAL tt_cross | 156 / 33 | 88 / 21 | 0.00 | +0.00 [+0.00, +0.00] | 1.000 | 3 / 3 / 0.3 | +9.1 [+4.4, +13.8] | +12.5 [+7.7, +17.3] |
| KXNHLTEAMTOTAL tt_cross | 330 / 85 | 298 / 38 | 1.00 | +2.31 [-1.19, +5.77] | 0.140 | 0 | n/a | n/a |

- **BH q 0.10 over 17 cells: 0 pass.** Smallest p is 0.037 (NBA spread, w 0.90); the cut for the best of 17 is 0.006.
- One cell has net at the touch above zero with its interval: NFL team totals from total + spread, **3 trades**, and its train w is 0. Not evidence.
- NFL receiving yards is worse than the mid with its whole interval below zero (w 1.00 fitted on 39 train games did not hold).
- Not tested (under 15 games on a side): every MLB cell (no judge games), NFL pass TDs, TD, pass attempts, rush attempts, rush+rec, NFL spread and
  total, NBA steals, NHL goals and team-total ladder.

## Side views (same code, same look)
- **Stale under 300 s** (thin row and every neighbour): only 3 cells have enough games (NBA team total ladder and cross, NBA total). None passes.
  Capture runs about every 20 minutes, so this is a small slice.
- **2h + 30m only:** NBA team totals from total + spread passes BH (gain +2.51 x1000 [+1.64, +3.25], 40 judge rows, 16 games) and has **no trade
  that clears half spread plus fee**. Fails on money.
- **Spread capped at 10c:** none pass.

## Control: the same method on liquid rungs (each held out)
Expected about zero, and it mostly is. Exceptions, all tiny or small-sample: NBA 3PT and steals slightly worse than the mid; NBA total slightly
better (+0.08 x1000, interval just above zero); on the fresh view NFL team total cross +5.7 x1000 on 17 games.

| cell | judge rows / games | w | gain x1000 |
|---|---|---|---|
| KXNBA3PT ladder | 16693 / 139 | 0.17 | -0.39 [-0.61, -0.17] |
| KXNBAAST ladder | 8529 / 139 | 0.20 | +0.08 [-0.34, +0.52] |
| KXNBAPRA ladder | 4894 / 138 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNBAPRA pra_parts | 10455 / 139 | 0.10 | +0.06 [-0.07, +0.18] |
| KXNBAPTS ladder | 11393 / 139 | 0.06 | -0.06 [-0.12, +0.01] |
| KXNBAREB ladder | 14950 / 139 | 0.04 | +0.00 [-0.06, +0.07] |
| KXNBASPREAD ladder | 5632 / 72 | 0.55 | +0.04 [-0.17, +0.24] |
| KXNBASTL ladder | 959 / 122 | 0.54 | -2.84 [-5.31, -0.29] |
| KXNBATEAMTOTAL ladder | 12989 / 139 | 0.87 | +0.01 [-0.09, +0.11] |
| KXNBATEAMTOTAL tt_cross | 6079 / 72 | 0.59 | -0.35 [-1.22, +0.48] |
| KXNBATOTAL ladder | 9665 / 139 | 0.36 | +0.08 [+0.01, +0.16] |
| KXNFLPASSATT ladder | 118 / 38 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNFLPASSCOMP ladder | 76 / 36 | 0.18 | +0.30 [-3.09, +3.90] |
| KXNFLPASSTDS ladder | 570 / 45 | 0.79 | +0.07 [-6.25, +6.40] |
| KXNFLPASSYDS ladder | 1715 / 46 | 1.00 | +0.26 [-1.36, +1.91] |
| KXNFLRECYDS ladder | 10813 / 46 | 0.01 | -0.00 [-0.02, +0.01] |
| KXNFLREC ladder | 5859 / 46 | 0.26 | -0.10 [-0.58, +0.37] |
| KXNFLRRYDS ladder | 145 / 40 | 1.00 | -3.06 [-10.47, +4.64] |
| KXNFLRSHATT ladder | 169 / 43 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNFLRSHYDS ladder | 4560 / 46 | 0.44 | -0.62 [-1.75, +0.49] |
| KXNFLSPREAD ladder | 1570 / 28 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNFLTD ladder | 307 / 45 | 1.00 | -5.75 [-18.09, +7.13] |
| KXNFLTEAMTOTAL ladder | 2108 / 46 | 0.63 | -0.22 [-0.89, +0.46] |
| KXNFLTEAMTOTAL tt_cross | 1254 / 28 | 0.45 | +0.22 [-1.57, +2.29] |
| KXNFLTOTAL ladder | 1867 / 46 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNHLAST ladder | 327 / 97 | 1.00 | -1.82 [-12.50, +9.96] |
| KXNHLGOAL ladder | 624 / 133 | 0.00 | +0.00 [+0.00, +0.00] |
| KXNHLTEAMTOTAL ladder | 4396 / 159 | 0.11 | -0.01 [-0.12, +0.09] |
| KXNHLTEAMTOTAL tt_cross | 2754 / 98 | 0.57 | -0.60 [-1.75, +0.55] |
| KXNHLTOTAL ladder | 4777 / 159 | 0.16 | -0.14 [-0.59, +0.33] |

## The hand read (54 trades)
**Deviation from SPEC:** its rule picks NBA PRA-from-parts as best (14 trades) and NFL passing yards as worst (1 trade), too few to read 20. I read 20
from the best and worst cells **with at least 20 trades** (NBA assists, net +7.6c; NFL receptions, net -5.0c), plus all 14 PRA trades and saw the
single passing-yards loss only as its total.

- **NFL receptions (worst), 20 read.** Almost all from extrapolating a normal curve past the last tight rung of a count ladder. 13 are NO bought at
  96 to 99c to win 1 or 2c (12 won; one lost 99c). 5 are NO against a favourite rung (mid 89.5 to 94.5c): all 5 lost. The normal shape is too thin at
  both ends of a small count. **Method artifact, not mispricing.**
- **NBA assists (best), 20 read.** 15 are interpolations across a wide hole (tight rungs at 2+ and 6+ or 10+, nothing between), mostly YES longshots on
  "4+" that lost small and won big a few times. 5 are extrapolations. The interval spans zero. The straight probit line across a hole is a shape
  assumption; nothing here shows the book was careless.
- **NBA PRA parts, 14 read.** All NO (fair below mid on every one), 8 won. The rung's own ladder neighbours are mostly thin too, so the price comes from
  my sum of three fits.
- **Stale / timing:** one clear timing case in the sample (MIAJWRIGHT5-4: 24h thin mid 8.5c, fair 14.6c, 30m tight mid 15.5c; the rung later agreed with
  its neighbours, and the bet still lost). One wide-quote case (INDANEMBHARD2-4: mid fell to 87.5c on a 13c spread after trading 93c tight).
- **Scratches:** none identifiable. Player status is not in the inputs, so a ruled-out player could not be ruled in or out.

## M7: who leaves money there
Nobody shown. A thin rung sits in a thin neighbourhood, and where tight neighbours exist the thin mid already agrees with them to within the method's own
error. A resting order at the mid would look better ("from mid" column), but that is a fill assumption, and H-EXEC-4 (sealed) is the test of fills.

## Methods, failure modes checked, not verified
- **M1** (log loss against the mid): train / judge split by date; w from train only; games, not rungs, are the unit; money at the touch with fee.
- **M4** (BH q 0.10, game bootstrap): all 17 tested cells in one family; cells fixed by series x method before scoring; side views do not rescue.
- **M7**: the losers read by hand; CLV is not used as profit.
- **Method literature:** searched after the run, so it could not steer it. Nothing found on count-market tail fits; related:
  [Kalshi ladder to distribution](https://eprints.gla.ac.uk/390184/1/390184.pdf),
  [Kalshi implied distributions](https://www.federalreserve.gov/econres/feds/files/2026010pap.pdf).
- **Not verified:** queue position or fill at the touch size (no depth in the data); player status; a count-shaped (Poisson / negative binomial) ladder fit,
  which is the obvious reopen: it would need a new SPEC and games after 2026-12-22. NFL spread judge games stop at 12-13 (sealed rows).

**Reopen if:** a count-shaped fit is pre-registered on new games, or a depth capture shows thin rungs filling at the mid.
