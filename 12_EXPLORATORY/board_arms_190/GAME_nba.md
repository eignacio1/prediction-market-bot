# NBA 26DEC28CLEBOS, band T2, prices to 2026-12-28T21:48Z

375 lines, 2250 strings, 1595 can act. Each cell is strings that can act / strings. Counts, not results: nothing here is graded.

## By market

| market | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD | REST |
|---|---|---|---|---|---|---|
| nba_game_total | 29/29 | 29/29 | 29/29 | 7/29 | 11/29 | 29/29 |
| nba_moneyline | 2/2 | 2/2 | 2/2 | 0/2 | 0/2 | 2/2 |
| nba_player_assists | 42/42 | 42/42 | 42/42 | 9/42 | 19/42 | 42/42 |
| nba_player_points | 55/55 | 55/55 | 55/55 | 10/55 | 15/55 | 55/55 |
| nba_player_pra | 42/42 | 42/42 | 0/42 | 13/42 | 0/42 | 0/42 |
| nba_player_rebounds | 58/58 | 58/58 | 58/58 | 6/58 | 22/58 | 58/58 |
| nba_player_threes | 68/68 | 68/68 | 66/68 | 8/68 | 30/68 | 67/68 |
| nba_spread | 33/33 | 33/33 | 33/33 | 6/33 | 12/33 | 33/33 |
| nba_team_total | 38/38 | 38/38 | 38/38 | 6/38 | 15/38 | 38/38 |
| nba_win_margin | 8/8 | 8/8 | 0/8 | 4/8 | 5/8 | 0/8 |

## By band

| band | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD | REST |
|---|---|---|---|---|---|---|
| T2 | 375/375 | 375/375 | 323/375 | 69/375 | 129/375 | 324/375 |

## Why a string cannot act

| arm | strings | reason |
|---|---|---|
| MODEL_FADE | 50 | no price of ours |
| MODEL_FADE | 2 | too few drawn games decide the line |
| MOMENTUM | 306 | the price has not moved |
| POT_OF_GOLD | 246 | no longshot side |
| REST | 50 | no measured rule, and no price of ours |
| REST | 1 | no measured rule, and too few drawn games decide the line |

## Notes carried on strings that can act

| arm | strings | note |
|---|---|---|
| MODEL_FADE | 62 | neither side clears its cost: the measured worth does not apply |
| MOMENTUM | 4 | earlier price is h old, not the previous row |
| POT_OF_GOLD | 129 | measured with the pinned W92 fee |
| POT_OF_GOLD | 129 | today's fee used here |
| REST | 324 | may never fill |
| REST | 324 | edge counts only if filled |
| REST | 298 | no measured rule |
| REST | 26 | our price does not pick this side |

## One line, six trades: `KXNBA3PT-26DEC28CLEBOS-BOSJWALSH27-4`

| arm | side | how | pays | fee | ours | edge |
|---|---|---|---|---|---|---|
| RIDE | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| FADE | YES | take | 0.05 | 0.00333 | 0.026 | -0.0273 |
| MODEL_FADE | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| MOMENTUM | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| POT_OF_GOLD | YES | take | 0.05 | 0.00333 | 0.026 | -0.0273 |
| REST | NO | rest@0.95 | 0.95 | 0.0 | 0.974 | 0.024 |
