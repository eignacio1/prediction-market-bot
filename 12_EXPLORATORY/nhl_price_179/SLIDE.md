# W179.3 step 2: why the winner gain over a flat guess fell (SPEC.md)

| season | games | flat loss | gain today (coef. from other seasons) | gain own-season fit | ceiling, unseen dates | ceiling, in sample | gain, coef. from two earlier seasons |
|---|---|---|---|---|---|---|---|
| 2022-23 | 1312 | 0.6920 | +0.0322 | +0.0359 | +0.0376 | +0.0506 | n/a |
| 2023-24 | 1312 | 0.6898 | +0.0235 | +0.0261 | +0.0279 | +0.0416 | n/a |
| 2024-25 | 1312 | 0.6853 | +0.0172 | +0.0198 | +0.0132 | +0.0321 | +0.0189 |
| 2025-26 | 1312 | 0.6922 | +0.0083 | +0.0087 | +0.0061 | +0.0210 | +0.0075 |

Ceiling gain by ridge strength (the best per season is used): 2022: 0.5=+0.0376, 1=+0.0376, 2=+0.0376, 4=+0.0376, 8=+0.0375 -> 2; 2023: 0.5=+0.0277, 1=+0.0278, 2=+0.0278, 4=+0.0278, 8=+0.0279 -> 8; 2024: 0.5=+0.0129, 1=+0.0129, 2=+0.0130, 4=+0.0130, 8=+0.0132 -> 8; 2025: 0.5=+0.0057, 1=+0.0057, 2=+0.0058, 4=+0.0059, 8=+0.0061 -> 8

## The split (95% by resampling dates within season)
| part | log loss | share of S | 95% interval |
|---|---|---|---|
| S: the slide, 2022-23 minus 2025-26 | +0.0239 | +100% | +0.0122 to +0.0355 |
| A: league more even (ceiling fell) | +0.0314 | +132% | +0.0138 to +0.0490 |
| B: frozen coefficients do not fit the season | -0.0033 | -14% | -0.0079 to +0.0014 |
| I: our inputs capture less of what is there | -0.0042 | -18% | -0.0171 to +0.0088 |
| arithmetic: flat yardstick change | -0.0001 | -1% | -0.0040 to +0.0037 |
| inside I: xG matchup contributes less | +0.0225 | +94% | +0.0124 to +0.0334 |
| inside I: goalie contributes less | +0.0011 | +5% | -0.0015 to +0.0038 |
| inside I: rest contributes less | +0.0018 | +8% | -0.0018 to +0.0057 |

Check: A + B + I = +0.02390, S = +0.02390.

## Every season beside 2022-23 and 2025-26: does the gain slide because of the ends chosen?
| season | gain today | gain own-season fit | ceiling |
|---|---|---|---|
| 2022 | +0.0322 +0.0322 [+0.0227, +0.0411] | +0.0359 [+0.0249, +0.0462] | +0.0376 [+0.0224, +0.0513] |
| 2023 | +0.0235 +0.0235 [+0.0154, +0.0315] | +0.0261 [+0.0161, +0.0361] | +0.0279 [+0.0144, +0.0415] |
| 2024 | +0.0172 +0.0172 [+0.0089, +0.0253] | +0.0198 [+0.0105, +0.0290] | +0.0132 [+0.0011, +0.0252] |
| 2025 | +0.0083 +0.0083 [-0.0001, +0.0166] | +0.0087 [+0.0031, +0.0141] | +0.0061 [-0.0038, +0.0163] |

## (c) Inputs by season
| season | sd of expected goals (log, lx) | mean lx | sd previous-goalie score | share previous goalie = 0 | previous starter also starts | share back-to-back sides | goals / xG | share past regulation | home win rate | sd of expected margin (today) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2022 | 0.1261 | 1.0977 | 0.00707 | 1.2% | 44.5% | 15.6% | 1.014 | 23.0% | 0.524 | 0.580 |
| 2023 | 0.1152 | 1.0272 | 0.00579 | 0.0% | 41.9% | 13.7% | 1.070 | 20.7% | 0.541 | 0.487 |
| 2024 | 0.1027 | 0.9688 | 0.00583 | 0.0% | 42.2% | 15.2% | 1.109 | 20.7% | 0.562 | 0.442 |
| 2025 | 0.1002 | 1.0277 | 0.00619 | 0.0% | 40.5% | 16.4% | 1.069 | 24.8% | 0.522 | 0.418 |

Team id by code (a changed id restarts a team's rating from the league mean): codes with more than one id: {'UTA': {2024: [59], 2025: [68]}}; codes first seen after 2021: {'UTA': 2024}.

Own-season coefficients [intercept, lx, home, b2b_own, b2b_opp, gs_own, gs_opp], k, overtime home share, tie odds:
- frozen (live artifact): [0.265, 0.794, 0.057, -0.076, 0.049, 1.349, -4.922], inf, 0.523, 1.47
- 2022: [0.005, 1.014, 0.036, -0.083, 0.088, -1.131, -7.301], inf, 0.520, 1.59
- 2023: [0.119, 0.927, 0.065, -0.059, 0.037, 2.642, -4.346], inf, 0.551, 1.36
- 2024: [0.385, 0.678, 0.088, -0.088, 0.062, 3.02, -6.218], inf, 0.539, 1.32
- 2025: [0.287, 0.779, 0.038, -0.071, 0.011, 0.901, -1.128], inf, 0.491, 1.68

## (d) Kalshi and the sportsbook close, 2025-26 (same games)
| price | games | winner log loss | gain over flat [95% by date] | sd of home probability |
|---|---|---|---|---|
| our engine | 1309 | 0.6839 | +0.0084 [+0.0000, +0.0168] | 0.0654 |
| Kalshi mid at start | 1309 | 0.6819 | +0.0104 [-0.0004, +0.0213] | 0.0938 |
| sportsbook close | 1309 | 0.6817 | +0.0106 [+0.0003, +0.0209] | 0.0887 |
