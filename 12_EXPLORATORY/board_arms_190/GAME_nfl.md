# NFL 27JAN03BUFMIA, band T2, prices to 2026-12-28T14:30Z

49 lines, 294 strings, 207 can act. Each cell is strings that can act / strings. Counts, not results: nothing here is graded.

## By market

| market | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD | REST |
|---|---|---|---|---|---|---|
| nfl_game_total | 19/19 | 19/19 | 0/19 | 12/19 | 6/19 | 0/19 |
| nfl_moneyline | 2/2 | 2/2 | 2/2 | 0/2 | 2/2 | 2/2 |
| nfl_spread | 28/28 | 28/28 | 28/28 | 16/28 | 13/28 | 28/28 |

## By band

| band | RIDE | FADE | MODEL_FADE | MOMENTUM | POT_OF_GOLD | REST |
|---|---|---|---|---|---|---|
| T2 | 49/49 | 49/49 | 30/49 | 28/49 | 21/49 | 30/49 |

## Why a string cannot act

| arm | strings | reason |
|---|---|---|
| MODEL_FADE | 19 | no price of ours |
| MOMENTUM | 21 | the price has not moved |
| POT_OF_GOLD | 28 | no longshot side |
| REST | 19 | no measured rule, and no price of ours |

## Notes carried on strings that can act

| arm | strings | note |
|---|---|---|
| MODEL_FADE | 6 | neither side clears its cost: the measured worth does not apply |
| MOMENTUM | 28 | earlier price is h old, not the previous row |
| POT_OF_GOLD | 21 | measured with the pinned W92 fee |
| POT_OF_GOLD | 21 | today's fee used here |
| REST | 30 | no measured rule |
| REST | 30 | may never fill |
| REST | 30 | edge counts only if filled |

## One line, six trades: `KXNFLSPREAD-27JAN03BUFMIA-BUF2`

| arm | side | how | pays | fee | ours | edge |
|---|---|---|---|---|---|---|
| RIDE | YES | take | 0.91 | 0.00573 | 0.8043 | -0.1114 |
| FADE | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| MODEL_FADE | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| MOMENTUM | YES | take | 0.91 | 0.00573 | 0.8043 | -0.1114 |
| POT_OF_GOLD | NO | take | 0.16 | 0.00941 | 0.1957 | 0.0263 |
| REST | NO | rest@0.09 | 0.09 | 0.00143 | 0.1957 | 0.1043 |
