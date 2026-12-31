# W190.1 SPEC: every line, every arm, each at its own side and price

## Expert sheet
- Discipline: market making on binary contracts. Terms: string (one line, one arm, one side, one way in, one price); take; rest (a bid that may never fill).
- Method: one string per arm per line, each priced at what that trade would really pay with its own fee. Rejected: one mid price per line with arms as labels (a taker and a maker would look equal).
- Evidence: price, fee and edge checked by arithmetic (20 strings a sport). Nothing is graded on results. Reference class: a quoting desk's book of possible orders.
- Likely failures here: (1) two arms quoted at one price; (2) an arm silently missing; (3) a resting bid read as if it always fills.
- Data: saved quotes and saved games. Missing: the previous row's price (day-earlier proxy, named on the string), saved player games for NFL and NHL, a measured waiting rule outside NBA T2 four props.
- Practice checked: fill probability and return after the fill run against each other (Albers et al., https://arxiv.org/abs/2502.18625); one-sided flow hurts makers on prediction markets (https://conference.nber.org/conf_papers/f243677.pdf, search summary only). So a rest string carries "may never fill" and its fill rate only where measured.

## The six arms, on a game line, a player bet or a combo leg

Every arm needs a two-sided book (0 < bid <= ask < 1). Taking pays the ask (NO pays 1 - bid). Fees are the live Kalshi fee for the series and the way in.
`edge` = our price of that side - entry - fee; empty without a price of ours.

| Arm | Side | Way in | Refused when | Rule measured? |
|---|---|---|---|---|
| RIDE | favourite (mid >= 0.5 is YES) | take | no book | yes, `retro_route.arm_nets`, on saved rows |
| FADE | the other side | take | no book | yes, same |
| MODEL_FADE | side whose edge net of taker fee is larger | take | no book, no price of ours | yes; its worth applies only where edge > 0, said on the string |
| MOMENTUM | sign of the move since the ticker's previous row, if at least 0.005 | take | no earlier price, or no move | yes; a day-old earlier price is a different rule, said on the string |
| POT_OF_GOLD | the cheap side of a 1-15c or 85-99c line | take | mid outside those bands | yes, with the pinned W92 fee; live fee used here, said on the string |
| REST (measured) | NO at 1 - ask + 0.01 | rest | spread under 2c, or too close to start for the cancel | NBA points, rebounds, assists, threes at T2 only; needs no price of ours; carries fill rate, start, cancel |
| REST (plain) | side our price prefers, at that side's own best bid | rest | no price of ours, or a locked book | no: "no measured rule" |

- A parlay is one row with legs: all six arms refused, "a parlay has no order book here".
- In-play bands (T4*, T5): same side rules; no arm's worth was measured there, said on the string.
- Several prices or longshots on a ladder are several strings: the ticker and `how` tell them apart.
- Extra key `note` on each string names every difference from the measured rule.

## The caller, `scripts/run_game_board.py`
Newest row per (ticker, band), before and during the game; `game_path.decide` asked with the switch on (the row is not changed); one record per line with its arms
inside, written only when a price, a fact or a side changed; a reader restores the strings exactly. Bar: under 20 MB a night at a full slate, under 150 MB memory.
