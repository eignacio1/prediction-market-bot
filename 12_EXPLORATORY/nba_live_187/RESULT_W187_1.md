# W187.1 — the NBA second price: trim, threes, memory, rounding

2026-12-30. Challenger only, Kelly 0, every new switch default OFF. Numbers from the files in this folder.

## Verdict
- **Trim: bar NOT passed.** Every squared miss is better, stars' 20+ is nearer, but stars' 25+ is 29.0 said against 36.5 happened (bar: within 3). `PM_NBA_TRIM_CENTRE` stays OFF for points.
- **Memory cut: done.** Peak 217.3 MB on a 12-game night (Mac), identical rows. Under the existing `PM_BOARD_LOW_MEM`.
- **Threes:** the price was never high; the draw was low (round-down of points // 3). `PM_NBA_THREE_FLOOR` passed on fit seasons.
- **Rounding:** `PM_PROP_TIE_TOL` built (GG-2212).

## The judge (one run, JUDGE.txt)
2026-27 to 12-27, 10,821 player-games, 533 games; stars 1,376. New = centred trim + three floor. Squared miss, 90% interval by game.

| Stat | today | new | change |
|---|---|---|---|
| points, all | 35.181 | 34.107 | -1.074 [-1.225, -0.923] |
| rebounds, all | 5.893 | 5.851 | -0.042 [-0.076, -0.009] |
| assists, all | 3.260 | 3.193 | -0.068 [-0.085, -0.050] |
| threes, all | 1.555 | 1.524 | -0.031 [-0.039, -0.023] |
| points, stars | 64.051 | 60.044 | -4.007 [-4.867, -3.146] |
| rebounds, stars | | | -0.202 [-0.358, -0.047] |
| assists, stars | | | -0.293 [-0.386, -0.199] |
| threes, stars | | | -0.002 [-0.036, +0.031] |

| Stars' chance | happened | today | new |
|---|---|---|---|
| 20+ | 59.4 | 45.8 | 51.1 |
| 25+ | 36.5 | 24.5 | 29.0 |
| 30+ | 18.5 | 11.5 | 14.3 |

Stars' points said minus happened: today -2.24, new -1.20, the price itself +0.01. Minutes drawn minus priced: -2.71 to -0.10.
Fit seasons agree: points -1.357 (2023-24), -1.431 (2024-25); stars' 25+ 29.9 said / 39.8 happened and 27.9 / 37.0.

**What is left:** with minutes centred, the draw's stars still score about 1.2 under the price that feeds it. Cause not found.

## Memory (Mac, not the server)

| Slate | produce off > on (MB) | challenge off > on | rows, identical |
|---|---|---|---|
| 4 games | 269.2 > 211.2 | 177.1 > 142.3 | 1,556 |
| 6 games | 287.1 > 214.7 | 191.4 > 154.3 | 2,354 |
| 12 games (cloned) | 287.3 > 217.3 | 220.0 > 176.4 | 3,900 |

The 4-game line is from the first pass; 6 and 12 were re-run at close (two passes differed by up to 12 MB).

## One slate, 12-28, bundle on, three switches off > on (SLATE.txt, BYHAND.txt)
- 1,556 rows; 888 moved 0.1c or more; **no choice changed** (all no-bet before and after).
- Team totals, totals, spreads, winners, winning margins: none moved.
- Model side changed on 259 rows: 232 had an unchanged price and today's side came from rounding; 27 are real rebound sides. Rebounds route on the engine, so their routed price moves (163 rows). Points routed prices did not move.
- Pairs: 924 priced, 873 moved, mean 1.70c, largest 8.0c. Jokic 20+ and Denver win .280 > .318.
- Jokic by hand: priced 33.32 minutes, drawn 33.23. Mean drawn points 18.45 > 19.33, rebounds 8.34 > 9.18, assists 7.86 > 8.80. Engine 20+ .403 > .455, 25+ .176 > .210; routed 20+ unchanged at .737.

## Across
A text search of `nfl_engine` and `nhl_engine` found no blowout cut of player time like the NBA's (football's mentions are game script). Not traced further.

## Not verified
- Server memory. The old bundle measured 296.8 of 300 there; `bundle_nba_dry` is the check.
- Identity needs `PYTHONHASHSEED=0`: without it, last-digit float noise from set order.
- The research walk and the live forecaster differ on Jokic: 19.86 v 19.40 points (opponent term -0.036 v -0.056; PARITY.txt).
- The judge's team draws are stand-ins (margin from point differences); 113 short boxes had free throws and turnovers imputed.
- Truth check: 100 of 100 quotes agree, compared by script, not read by eye.
- A long star on a minutes limit: not checked.
