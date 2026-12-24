# Box task `conviction_board_read` — 20261224T043618Z_conviction_board_read

- request: `04_EXECUTION/BOX_TASKS/requests/20261224T043618Z_conviction_board_read.toml`
- note: SW-12: rank vs result on logged bets, NBA engine by price band
- ran: 2026-12-24T04:37:05Z on root@157.230.91.33:/opt/prediction-market-bot
- exit code: 0
- command (allowlisted, scripts/box_tasks.py): `systemd-run --scope -q -p MemoryMax=300M -p MemorySwapMax=0 env PYTHONPATH=src:. venv/bin/python scripts/conviction_board.py --box`

```
[mem-wait] waited 0s; MemAvailable=574MB floor=250MB max_wait=40s
# Conviction board (EXPLORATORY, look back at the ask, no fills)

- rows read: 245406
- held back: a frozen test could own it: 131819
27867 contracts, 41 nights, 277 games. One best bet a game competes for the list.

### Ranked by raw gap

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 1-3 | 122 | 64 | 44% | 45c | +15.1c | -2.5c [-9.8c, +4.9c] | -5% |
| 4-10 | 188 | 188 | 59% | 58c | +4.2c | -0.2c [-5.5c, +5.1c] | -0% |
| 11+ | 20 | 20 | 80% | 70c | +1.7c | +8.3c [-6.4c, +22.9c] | +12% |
| the ten | 310 | 251 | 53% | 53c | +8.5c | -1.1c [-5.4c, +3.2c] | -2% |
| everything with a gap | 15515 | 271 | 47% | 50c | +6.3c | -4.6c [-5.6c, -3.7c] | -9% |

Nights with a full list of 10: 11 of 41. Nights with nothing on it: 0.

### Ranked by gap marked down by track record

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 1-3 | 89 | 86 | 44% | 46c | +1.8c | -3.5c [-11.9c, +5.0c] | -8% |
| 4-10 | 42 | 42 | 40% | 47c | +0.6c | -8.3c [-19.0c, +2.5c] | -18% |
| 11+ | 0 | 0 | too few | | | | |
| the ten | 131 | 127 | 43% | 46c | +1.5c | -5.0c [-11.7c, +1.6c] | -11% |
| everything with a gap | 15515 | 271 | 47% | 50c | +6.3c | -4.6c [-5.6c, -3.7c] | -9% |

Nights with a full list of 10: 1 of 41. Nights with nothing on it: 3.

### Track record: how much of our gap came true (1 = all of it, 0 = none, below 0 = the opposite happened)

| | games | share [90%] |
|---|---|---|
| MLB game total | 1 | -0.19 [-0.19, -0.19] |
| MLB moneyline | 1 | +1.42 [+1.42, +1.42] |
| MLB run line | 1 | +0.35 [+0.35, +0.35] |
| MLB team total | 1 | -0.10 [-0.10, -0.10] |
| NBA game total | 2 | +0.18 [-0.09, +0.45] |
| NBA moneyline | 2 | -0.00 [-0.30, +0.29] |
| NBA spread | 2 | +0.08 [-0.03, +0.20] |
| NBA team total | 2 | +0.35 [+0.33, +0.38] |
| NFL game total | 2 | -0.57 [-0.74, -0.39] |
| NFL moneyline | 2 | -0.04 [-0.45, +0.37] |
| NFL spread | 2 | -0.02 [-0.19, +0.14] |
| NFL team total | 2 | -0.21 [-0.37, -0.04] |
| NHL game total | 272 | +1.02 [+0.96, +1.08] |
| NHL moneyline | 272 | +0.64 [-0.08, +1.36] |
| NHL puck line | 272 | +0.51 [+0.06, +0.96] |

### By market (every contract with a gap)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| MLB game total | 213 | 1 | too few | | | | |
| MLB moneyline | 34 | 1 | too few | | | | |
| MLB run line | 118 | 1 | too few | | | | |
| MLB team total | 271 | 1 | too few | | | | |
| NBA game total | 2465 | 2 | too few | | | | |
| NBA moneyline | 281 | 2 | too few | | | | |
| NBA spread | 3255 | 2 | too few | | | | |
| NBA team total | 2663 | 2 | too few | | | | |
| NFL game total | 1333 | 2 | too few | | | | |
| NFL moneyline | 151 | 2 | too few | | | | |
| NFL spread | 1816 | 2 | too few | | | | |
| NFL team total | 1552 | 2 | too few | | | | |
| NHL game total | 572 | 201 | 57% | 58c | +2.7c | -1.4c [-5.6c, +2.7c] | -2% |
| NHL moneyline | 346 | 186 | 59% | 54c | +4.7c | +2.7c [-3.1c, +8.5c] | +5% |
| NHL puck line | 445 | 205 | 70% | 70c | +3.0c | -0.9c [-4.6c, +2.8c] | -1% |

### By what we paid (every contract with a gap)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 10-25c | 2537 | 73 | 14% | 17c | +6.7c | -3.9c [-4.5c, -3.4c] | -23% |
| 25-50c | 4406 | 167 | 33% | 38c | +8.5c | -6.5c [-8.6c, -4.3c] | -17% |
| 50-75c | 3833 | 218 | 56% | 61c | +7.3c | -6.4c [-8.2c, -4.6c] | -10% |
| 75c up | 3749 | 242 | 87% | 88c | +2.9c | -1.7c [-3.0c, -0.3c] | -2% |
| under 10c (+900 up) | 990 | 47 | 5% | 7c | +4.3c | -2.3c [-4.2c, -0.3c] | -34% |

### By how big we said the gap was (one bet a game)

| | bets | games | won | paid | we said | it made, per contract [90%] | per $ |
|---|---|---|---|---|---|---|---|
| 10c up | 78 | 28 | 41% | 40c | +19.9c | -0.8c [-12.7c, +11.1c] | -2% |
| 2-5c | 103 | 103 | 59% | 58c | +3.6c | -0.1c [-7.4c, +7.1c] | -0% |
| 5-10c | 96 | 90 | 52% | 50c | +7.2c | +0.2c [-7.9c, +8.3c] | +0% |
| under 2c | 53 | 53 | 72% | 73c | +1.2c | -2.2c [-10.7c, +6.4c] | -3% |

### The matrix: market by price, made per contract (games)

| | under 10c (+900 up) | 10-25c | 25-50c | 50-75c | 75c up |
|---|---|---|---|---|---|
| MLB game total | (1) | (1) | (1) | (1) | (1) |
| MLB moneyline | - | - | (1) | (1) | - |
| MLB run line | - | (1) | (1) | (1) | - |
| MLB team total | (1) | (1) | (1) | (1) | (1) |
| NBA game total | (2) | (2) | (2) | (2) | (2) |
| NBA moneyline | - | (2) | (2) | (2) | (2) |
| NBA spread | (2) | (2) | (2) | (2) | (2) |
| NBA team total | (2) | (2) | (2) | (2) | (2) |
| NFL game total | (2) | (2) | (2) | (2) | (2) |
| NFL moneyline | - | (2) | (2) | (2) | (1) |
| NFL spread | (2) | (2) | (2) | (2) | (2) |
| NFL team total | (2) | (2) | (2) | (2) | (2) |
| NHL game total | -5.0c (23) | -2.7c (61) | +1.3c (105) | -6.5c (101) | +1.3c (137) |
| NHL moneyline | - | - | +4.0c (71) | +1.2c (115) | (5) |
| NHL puck line | +0.7c (20) | (18) | -7.1c (34) | -1.5c (84) | +0.6c (173) |


```
