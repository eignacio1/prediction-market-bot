# Box task `conviction_board_read` — 20261224T044854Z_conviction_board_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T044854Z_conviction_board_read.toml`
- note: SW-12: rerun with games kept apart
- ran: 2026-12-24T04:49:39Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/conviction_board.py --box`

```
[mem-wait] waited 0s; MemAvailable=545MB floor=250MB max_wait=40s
# Conviction board (EXPLORATORY, look back at the ask, no fills)

- rows read: 245406
- held back: a frozen test could own it: 131819
- priced by nba_pregame_v1: 16619
- priced by nfl_pregame_v1: 6385
- priced by nhl_pregame_v1: 4080
- priced by mlb_game_pregame_v1: 783
27867 contracts, 41 nights, 547 games. One best bet a game competes for the list.

### Ranked by raw gap

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 1-3 | 123 | 123 | 38% | 40c | +19.3c | -3.0c [-10.1c, +4.1c] | -8% |
| 4-10 | 250 | 250 | 48% | 49c | +9.3c | -2.9c [-7.8c, +1.9c] | -6% |
| 11+ | 166 | 166 | 56% | 56c | +4.6c | -1.7c [-7.3c, +3.9c] | -3% |
| the ten | 373 | 373 | 45% | 46c | +12.6c | -3.0c [-7.0c, +1.1c] | -6% |
| everything with a gap | 15515 | 539 | 47% | 50c | +6.3c | -4.6c [-6.8c, -2.4c] | -9% |

Nights with a full list of 10: 29 of 41. Nights with nothing on it: 0.

### Ranked by gap marked down by track record

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 1-3 | 113 | 113 | 36% | 43c | +1.9c | -8.6c [-15.7c, -1.5c] | -20% |
| 4-10 | 82 | 82 | 41% | 47c | +0.7c | -6.8c [-14.9c, +1.3c] | -14% |
| 11+ | 3 | 3 | too few | | | | |
| the ten | 195 | 195 | 38% | 45c | +1.4c | -7.8c [-13.2c, -2.5c] | -17% |
| everything with a gap | 15515 | 539 | 47% | 50c | +6.3c | -4.6c [-6.8c, -2.4c] | -9% |

Nights with a full list of 10: 3 of 41. Nights with nothing on it: 1.

### Track record: how much of our gap came true (1 = all of it, 0 = none, below 0 = the opposite happened)

| | games | share [90%] |
|---|---|---|
| MLB game total | 24 | -0.19 [-1.06, +0.67] |
| MLB moneyline | 24 | +1.42 [-1.56, +4.41] |
| MLB run line | 24 | +0.35 [-1.30, +1.99] |
| MLB team total | 24 | -0.10 [-0.79, +0.59] |
| NBA game total | 163 | +0.21 [-0.08, +0.49] |
| NBA moneyline | 163 | -0.02 [-0.45, +0.40] |
| NBA spread | 163 | +0.08 [-0.21, +0.36] |
| NBA team total | 163 | +0.35 [+0.16, +0.55] |
| NFL game total | 87 | -0.62 [-1.28, +0.04] |
| NFL moneyline | 87 | +0.07 [-0.74, +0.88] |
| NFL spread | 87 | +0.01 [-0.58, +0.60] |
| NFL team total | 87 | -0.21 [-0.69, +0.28] |
| NHL game total | 272 | +1.02 [+0.96, +1.08] |
| NHL moneyline | 272 | +0.64 [-0.08, +1.36] |
| NHL puck line | 272 | +0.51 [+0.06, +0.96] |

### By market (every contract with a gap)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| MLB game total | 213 | 24 | 38% | 39c | +7.8c | -2.8c [-13.0c, +7.3c] | -7% |
| MLB moneyline | 34 | 17 | too few | | | | |
| MLB run line | 118 | 24 | 23% | 26c | +3.7c | -4.3c [-13.7c, +5.2c] | -16% |
| MLB team total | 271 | 24 | 36% | 38c | +6.9c | -4.0c [-11.2c, +3.3c] | -10% |
| NBA game total | 2465 | 138 | 48% | 52c | +5.5c | -5.0c [-9.7c, -0.4c] | -10% |
| NBA moneyline | 281 | 145 | 49% | 52c | +10.9c | -5.2c [-11.2c, +0.8c] | -10% |
| NBA spread | 3255 | 156 | 44% | 49c | +8.2c | -5.9c [-10.5c, -1.3c] | -12% |
| NBA team total | 2663 | 153 | 49% | 53c | +6.5c | -6.1c [-9.7c, -2.5c] | -11% |
| NFL game total | 1333 | 87 | 44% | 48c | +5.5c | -5.4c [-11.0c, +0.3c] | -11% |
| NFL moneyline | 151 | 77 | 39% | 41c | +7.7c | -4.3c [-12.7c, +4.2c] | -10% |
| NFL spread | 1816 | 87 | 38% | 41c | +6.5c | -4.0c [-8.9c, +1.0c] | -10% |
| NFL team total | 1552 | 87 | 52% | 54c | +5.1c | -3.1c [-6.8c, +0.7c] | -6% |
| NHL game total | 572 | 201 | 57% | 58c | +2.7c | -1.4c [-5.6c, +2.7c] | -2% |
| NHL moneyline | 346 | 186 | 59% | 54c | +4.7c | +2.7c [-3.1c, +8.5c] | +5% |
| NHL puck line | 445 | 205 | 70% | 70c | +3.0c | -0.9c [-4.6c, +2.8c] | -1% |

### By what we paid (every contract with a gap)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 10-25c | 2537 | 319 | 14% | 17c | +6.7c | -3.9c [-6.4c, -1.4c] | -23% |
| 25-50c | 4406 | 431 | 33% | 38c | +8.5c | -6.5c [-9.4c, -3.5c] | -17% |
| 50-75c | 3833 | 484 | 56% | 61c | +7.3c | -6.4c [-9.6c, -3.2c] | -10% |
| 75c up | 3749 | 503 | 87% | 88c | +2.9c | -1.7c [-3.8c, +0.5c] | -2% |
| under 10c (+900 up) | 990 | 249 | 5% | 7c | +4.3c | -2.3c [-4.2c, -0.3c] | -34% |

### By how big we said the gap was (one bet a game)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 10c up | 215 | 215 | 38% | 41c | +17.9c | -4.1c [-9.5c, +1.4c] | -10% |
| 2-5c | 119 | 119 | 57% | 56c | +3.6c | -0.0c [-6.8c, +6.7c] | -0% |
| 5-10c | 151 | 151 | 46% | 48c | +7.4c | -2.9c [-9.2c, +3.3c] | -6% |
| under 2c | 54 | 54 | 72% | 72c | +1.2c | -1.3c [-9.8c, +7.3c] | -2% |

### Are we too timid? YES side, one row a contract: the market's price, ours, and how often it happened

| | contracts | games | market | we said | happened |
|---|---|---|---|---|---|
| MLB 10-25c | 234 | 24 | 17% | 25% | 16% |
| MLB 25-50c | 251 | 25 | 36% | 45% | 34% |
| MLB 50-75c | 157 | 25 | 61% | 68% | 65% |
| MLB 75c up | 117 | 24 | 86% | 87% | 92% |
| NBA under 10c | 2064 | 160 | 6% | 9% | 7% |
| NBA 10-25c | 3737 | 163 | 17% | 19% | 14% |
| NBA 25-50c | 4362 | 163 | 37% | 40% | 34% |
| NBA 50-75c | 3685 | 163 | 62% | 68% | 62% |
| NBA 75c up | 2771 | 160 | 84% | 88% | 84% |
| NFL under 10c | 940 | 87 | 6% | 7% | 5% |
| NFL 10-25c | 1406 | 87 | 17% | 19% | 15% |
| NFL 25-50c | 1670 | 87 | 38% | 39% | 38% |
| NFL 50-75c | 1181 | 87 | 61% | 58% | 64% |
| NFL 75c up | 1188 | 87 | 89% | 88% | 89% |
| NHL under 10c | 101 | 89 | 7% | 7% | 6% |
| NHL 10-25c | 955 | 271 | 19% | 15% | 18% |
| NHL 25-50c | 1374 | 272 | 37% | 31% | 34% |
| NHL 50-75c | 978 | 272 | 59% | 68% | 74% |
| NHL 75c up | 672 | 217 | 85% | 87% | 92% |

### The matrix: market by price, made per contract (games)

| | under 10c (+900 up) | 10-25c | 25-50c | 50-75c | 75c up |
|---|---|---|---|---|---|
| MLB game total | (16) | -6.4c (24) | -0.6c (24) | -2.2c (22) | (18) |
| MLB moneyline | - | - | (16) | (1) | - |
| MLB run line | - | -5.5c (24) | -3.7c (24) | (7) | - |
| MLB team total | (8) | -5.9c (21) | -9.3c (24) | +2.3c (24) | (14) |
| NBA game total | +0.7c (50) | -2.6c (91) | -9.5c (121) | -8.5c (127) | -0.3c (121) |
| NBA moneyline | - | (9) | -10.4c (58) | -10.5c (55) | +14.0c (27) |
| NBA spread | +0.6c (96) | -2.4c (108) | -7.3c (146) | -8.2c (143) | -6.7c (116) |
| NBA team total | -4.1c (28) | -6.2c (85) | -7.6c (143) | -7.8c (143) | -2.2c (131) |
| NFL game total | -3.4c (65) | -4.8c (75) | -7.3c (78) | -7.6c (78) | -1.5c (82) |
| NFL moneyline | - | (13) | -8.9c (45) | (19) | (3) |
| NFL spread | -4.4c (65) | -4.5c (87) | -4.4c (87) | -5.7c (75) | -0.1c (66) |
| NFL team total | -5.3c (62) | -4.0c (84) | -3.8c (86) | -2.4c (85) | -1.9c (87) |
| NHL game total | -5.0c (23) | -2.7c (61) | +1.3c (105) | -6.5c (101) | +1.3c (137) |
| NHL moneyline | - | - | +4.0c (71) | +1.2c (115) | (5) |
| NHL puck line | +0.7c (20) | (18) | -7.1c (34) | -1.5c (84) | +0.6c (173) |


```
