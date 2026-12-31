# NBA 26DEC28CLEBOS, band T2, prices to 2026-12-28T21:48Z

375 lines, 3350 strings, 2746 can act. Each cell is strings that can act / strings. Counts, not results: nothing here is graded.

Each arm has two ways in (take, rest). MODEL_FADE has one pair a view; a books price is not held for any line.

## By market

| market | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| nba_game_total | 58/58 | 58/58 | 116/116 | 14/36 | 22/40 |
| nba_moneyline | 4/4 | 4/4 | 8/8 | 0/2 | 0/2 |
| nba_player_assists | 84/84 | 84/84 | 84/84 | 18/51 | 38/61 |
| nba_player_points | 110/110 | 110/110 | 110/110 | 20/65 | 30/70 |
| nba_player_pra | 84/84 | 84/84 | 0/42 | 26/55 | 0/42 |
| nba_player_rebounds | 116/116 | 116/116 | 116/116 | 12/64 | 44/80 |
| nba_player_threes | 136/136 | 136/136 | 132/134 | 16/76 | 60/98 |
| nba_spread | 66/66 | 66/66 | 132/132 | 12/39 | 24/45 |
| nba_team_total | 76/76 | 76/76 | 152/152 | 12/44 | 30/53 |
| nba_win_margin | 16/16 | 16/16 | 0/8 | 8/12 | 10/13 |

## By band

| band | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| T2 | 750/750 | 750/750 | 850/902 | 138/444 | 258/504 |

## By way in

| way | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| no side | 0/0 | 0/0 | 0/52 | 0/306 | 0/246 |
| rest | 375/375 | 375/375 | 425/425 | 69/69 | 129/129 |
| take | 375/375 | 375/375 | 425/425 | 69/69 | 129/129 |

## Model arm, by view

| view | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| (other arms) | 750/750 | 750/750 | 0/0 | 138/444 | 258/504 |
| None | 0/0 | 0/0 | 0/52 | 0/0 | 0/0 |
| ladder | 0/0 | 0/0 | 204/204 | 0/0 | 0/0 |
| our game | 0/0 | 0/0 | 646/646 | 0/0 | 0/0 |

## Why a string cannot act

| arm | strings | reason |
|---|---|---|
| MODEL_FADE | 50 | no game model answers this market at this band |
| MODEL_FADE | 2 | too few drawn games decide the line |
| MOMENTUM | 306 | the price has not moved |
| POT_OF_GOLD | 246 | no longshot side |

## Notes carried on strings that can act

| arm | strings | note |
|---|---|---|
| RIDE | 375 | may never fill |
| RIDE | 375 | edge counts only if filled |
| RIDE | 353 | no measured rule |
| RIDE | 22 | measured waiting rule, from 240 to 30 min before the start |
| FADE | 375 | may never fill |
| FADE | 375 | edge counts only if filled |
| FADE | 371 | no measured rule |
| FADE | 4 | measured waiting rule, from 240 to 30 min before the start |
| MODEL_FADE | 425 | may never fill |
| MODEL_FADE | 425 | edge counts only if filled |
| MODEL_FADE | 408 | no measured rule |
| MODEL_FADE | 312 | neither side clears its cost: the measured worth does not apply |
| MODEL_FADE | 17 | measured waiting rule, from 240 to 30 min before the start |
| MOMENTUM | 69 | may never fill |
| MOMENTUM | 69 | edge counts only if filled |
| MOMENTUM | 61 | no measured rule |
| MOMENTUM | 8 | measured waiting rule, from 240 to 30 min before the start |
| MOMENTUM | 8 | earlier price is h old, not the previous row |
| POT_OF_GOLD | 258 | measured with the pinned W92 fee, today's fee used here |
| POT_OF_GOLD | 129 | may never fill |
| POT_OF_GOLD | 129 | edge counts only if filled |
| POT_OF_GOLD | 127 | no measured rule |
| POT_OF_GOLD | 2 | measured waiting rule, from 240 to 30 min before the start |

## One line, every trade: `KXNBA3PT-26DEC28CLEBOS-BOSJWALSH27-4`

| arm | view | side | how | pays | fee | ours | edge |
|---|---|---|---|---|---|---|---|
| RIDE | our game | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| RIDE | our game | NO | rest@0.95 | 0.95 | 0.0 | 0.974 | 0.024 |
| FADE | our game | YES | take | 0.05 | 0.00333 | 0.026 | -0.0273 |
| FADE | our game | YES | rest@0.04 | 0.04 | 0.0 | 0.026 | -0.014 |
| MODEL_FADE | our game | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| MODEL_FADE | our game | NO | rest@0.95 | 0.95 | 0.0 | 0.974 | 0.024 |
| MOMENTUM | our game | NO | take | 0.96 | 0.00269 | 0.974 | 0.0113 |
| MOMENTUM | our game | NO | rest@0.95 | 0.95 | 0.0 | 0.974 | 0.024 |
| POT_OF_GOLD | our game | YES | take | 0.05 | 0.00333 | 0.026 | -0.0273 |
| POT_OF_GOLD | our game | YES | rest@0.04 | 0.04 | 0.0 | 0.026 | -0.014 |
