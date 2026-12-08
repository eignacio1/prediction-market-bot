DESCRIPTIVE - not a test

# What the earned leaf's +0.0750 rests on (W148.4)

Leaf `L|NFL|NFL_SPREAD|T3|4|down`, arm RIDE. Frozen look (read 2026-12-05T08:50Z): +0.0750 [+0.0448, +0.1041], 39 games, 116 rows. This file re-derives the look's rows, cuts them, and compares them with the same rule on rows the look did not use. It is not a second look: nothing here is a verdict, no p-value is read, no PREREG, `LOOKS.json` or frozen file is edited. Intervals are game-clustered 90% bootstraps (seed 111), a description of spread.

Source: box task `earned_leaf_stress_read`, 2026-12-08T04:17:13Z, map 14cb271e963a (matches frozen), peak RSS 30.8 MB of 60.0.

## A. The look's own rows

Reconciles with the recorded look: **yes** (recomputed 39 games, 116 rows, mean 0.075; recorded 39 / 116 / 0.075). All: +0.0750 [+0.0445, +0.1047] | 39 games, 116 rows | win 96.6%, paid 0.883. Distinct tickers: 116.

**Favourite price (mid)**

| Group | Net per contract |
|---|---|
| 80-85c | +0.0735 [-0.0236, +0.1607] | 25 games, 35 rows | win 91.4%, paid 0.831 |
| 85-90c | +0.0923 [+0.0463, +0.1186] | 29 games, 41 rows | win 97.6%, paid 0.876 |
| 90c+ | +0.0584 [+0.0520, +0.0659] | 24 games, 40 rows | win 100.0%, paid 0.938 |

**Backed team home / away**

| Group | Net per contract |
|---|---|
| away | +0.0604 [+0.0024, +0.1128] | 25 games, 57 rows | win 94.7%, paid 0.880 |
| home | +0.0890 [+0.0552, +0.1140] | 28 games, 59 rows | win 98.3%, paid 0.887 |

**Side**

| Group | Net per contract |
|---|---|
| NO | +0.0740 [+0.0433, +0.1043] | 39 games, 114 rows | win 96.5%, paid 0.884 |
| YES | +0.1269 (interval withheld, < 5 games) | 2 games, 2 rows | win 100.0%, paid 0.865 |

**Size of the YES-mid move**

| Group | Net per contract |
|---|---|
| 0.5-1c | +0.0465 [-0.0031, +0.0890] | 30 games, 55 rows | win 94.5%, paid 0.892 |
| 1-2c | +0.0972 [+0.0648, +0.1198] | 30 games, 56 rows | win 98.2%, paid 0.877 |
| 2c+ | +0.1392 (interval withheld, < 5 games) | 4 games, 5 rows | win 100.0%, paid 0.852 |

**Slate week**

| Group | Net per contract |
|---|---|
| wk-1 | +0.0909 [+0.0343, +0.1266] | 13 games, 32 rows | win 96.9%, paid 0.870 |
| wk-2 | +0.0530 [-0.0150, +0.1038] | 12 games, 43 rows | win 95.3%, paid 0.894 |
| wk-3 | +0.0832 [+0.0444, +0.1184] | 13 games, 39 rows | win 97.4%, paid 0.884 |
| wk0 | +0.1316 (interval withheld, < 5 games) | 1 games, 2 rows | win 100.0%, paid 0.860 |

**Leave one slate week out** - 4 groups. Lowest mean after the drop: **-1 +0.0689** (26 games, 84 rows remain). Highest: -2 +0.0879.

**Leave one team out (every game the team plays)** - 31 groups. Lowest mean after the drop: **CIN +0.0704** (36 games, 106 rows remain). Highest: JAC +0.0910.

**Concentration.** The top 5 games hold **31%** of the total net (5 of 39 games = 13% of games). Without them: +0.0652 [+0.0250, +0.1009] | 34 games, 92 rows | win 95.7%, paid 0.884. 112 winning rows (avg +0.1081), 4 losing rows (avg -0.8518) in 3 games; losses sum to -3.4074 against a total of +8.6954.

**Win rate against price.** 96.6% win rate on rows bought at a mean 0.883. RIDE buys at the taker touch and holds to settlement: it wins when the win rate beats the price paid by more than the fee

## C. Favoured-side tally, freeze to the look (counts only)

116 rows in 39 games: NO 114, YES 2. By favourite price: 80-85c 35, 85-90c 41, 90c+ 40. By slate week: wk-1 32, wk-2 43, wk-3 39, wk0 2.

## B. Placebos, same rule, rows the look did not use

Rule: same rule as the leaf: favoured side >= 80c (mid), YES mid fell >= 0.5c since the ticker's previous row; RIDE at the taker touch to settlement. Forward window: games from 2026-11-12T00:25Z to 2026-12-04T15:05Z, never a row of a LEAF-MAP-FWD leaf without a recorded look (33 such leaves), never the earned leaf's own rows. A placebo near +0.075 says the mechanism is broad; near 0 says it is this leaf. Descriptive.

| Cell | Forward, unused | Look-back (before the freeze) | Rows kept out (protected / own leaf) |
|---|---|---|---|
| NFL|NFL_SPREAD|T2 | -0.0150 [-0.1251, +0.0842] | 42 games, 136 rows | win 88.2%, paid 0.891 | +0.0088 [-0.0409, +0.0525] | 78 games, 272 rows | win 90.4%, paid 0.889 | 0 / 0 |
| NFL|NFL_SPREAD|T4 | 0 games | 0 games | 0 / 0 |
| NFL|NFL_GAME_TOTAL|T3 | +0.0260 [-0.0201, +0.0722] | 31 games, 101 rows | win 93.1%, paid 0.898 | -0.0134 [-0.0599, +0.0327] | 47 games, 143 rows | win 88.8%, paid 0.895 | 0 / 0 |
| NFL|NFL_TEAM_TOTAL|T3 | +0.0314 [+0.0000, +0.0620] | 36 games, 141 rows | win 94.3%, paid 0.906 | +0.0082 [-0.0252, +0.0368] | 74 games, 308 rows | win 92.9%, paid 0.915 | 0 / 0 |
| NBA|NBA_SPREAD|T3 | -0.0284 [-0.0667, +0.0082] | 134 games, 739 rows | win 89.4%, paid 0.918 | -0.0045 [-0.0341, +0.0209] | 140 games, 689 rows | win 92.0%, paid 0.920 | 0 / 0 |
| NHL|NHL_PUCK_LINE|T3 | 0 games | 0 games | 0 / 0 |
| NFL|NFL_SPREAD|T3 | (the look's own rows) | +0.0320 [-0.0280, +0.0834] | 68 games, 186 rows | win 92.5%, paid 0.886 | 0 / 116 |
