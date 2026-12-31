# NFL 27JAN03BUFMIA, band T2, prices to 2026-12-28T14:30Z

49 lines, 501 strings, 452 can act. Each cell is strings that can act / strings. Counts, not results: nothing here is graded.

Each arm has two ways in (take, rest). MODEL_FADE has one pair a view; a books price is not held for any line.

## By market

| market | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| nfl_game_total | 38/38 | 38/38 | 38/38 | 24/31 | 12/25 |
| nfl_moneyline | 4/4 | 4/4 | 8/8 | 0/2 | 4/4 |
| nfl_spread | 56/56 | 56/56 | 112/112 | 32/44 | 26/41 |

## By band

| band | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| T2 | 98/98 | 98/98 | 158/158 | 56/77 | 42/70 |

## By way in

| way | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| no side | 0/0 | 0/0 | 0/0 | 0/21 | 0/28 |
| rest | 49/49 | 49/49 | 79/79 | 28/28 | 21/21 |
| take | 49/49 | 49/49 | 79/79 | 28/28 | 21/21 |

## Model arm, by view

| view | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD |
|---|---|---|---|---|---|
| (other arms) | 98/98 | 98/98 | 0/0 | 56/77 | 42/70 |
| ladder | 0/0 | 0/0 | 98/98 | 0/0 | 0/0 |
| our game | 0/0 | 0/0 | 60/60 | 0/0 | 0/0 |

## Why a string cannot act

| arm | strings | reason |
|---|---|---|
| MOMENTUM | 21 | the price has not moved |
| POT_OF_GOLD | 28 | no longshot side |

## Notes carried on strings that can act

| arm | strings | note |
|---|---|---|
| RIDE | 49 | no measured rule |
| RIDE | 49 | may never fill |
| RIDE | 49 | edge counts only if filled |
| FADE | 49 | no measured rule |
| FADE | 49 | may never fill |
| FADE | 49 | edge counts only if filled |
| MODEL_FADE | 102 | neither side clears its cost: the measured worth does not apply |
| MODEL_FADE | 79 | no measured rule |
| MODEL_FADE | 79 | may never fill |
| MODEL_FADE | 79 | edge counts only if filled |
| MOMENTUM | 56 | earlier price is h old, not the previous row |
| MOMENTUM | 28 | no measured rule |
| MOMENTUM | 28 | may never fill |
| MOMENTUM | 28 | edge counts only if filled |
| POT_OF_GOLD | 42 | measured with the pinned W92 fee, today's fee used here |
| POT_OF_GOLD | 21 | no measured rule |
| POT_OF_GOLD | 21 | may never fill |
| POT_OF_GOLD | 21 | edge counts only if filled |

## One line, every trade: `KXNFLSPREAD-27JAN03BUFMIA-BUF2`

| arm | view | side | how | pays | fee | ours | edge |
|---|---|---|---|---|---|---|---|
| RIDE | our game | YES | take | 0.91 | 0.00573 | 0.8043 | -0.1114 |
| RIDE | our game | YES | rest@0.84 | 0.84 | 0.00235 | 0.8043 | -0.0381 |
| FADE | our game | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| FADE | our game | NO | rest@0.09 | 0.09 | 0.00143 | 0.1957 | 0.1043 |
| MODEL_FADE | our game | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| MODEL_FADE | our game | NO | rest@0.09 | 0.09 | 0.00143 | 0.1957 | 0.1043 |
| MODEL_FADE | ladder | NO | take | 0.16 | 0.00941 | 0.130828 | -0.0386 |
| MODEL_FADE | ladder | NO | rest@0.09 | 0.09 | 0.00143 | 0.130828 | 0.0394 |
| MOMENTUM | our game | YES | take | 0.91 | 0.00573 | 0.8043 | -0.1114 |
| MOMENTUM | our game | YES | rest@0.84 | 0.84 | 0.00235 | 0.8043 | -0.0381 |
| POT_OF_GOLD | our game | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| POT_OF_GOLD | our game | NO | rest@0.09 | 0.09 | 0.00143 | 0.1957 | 0.1043 |
