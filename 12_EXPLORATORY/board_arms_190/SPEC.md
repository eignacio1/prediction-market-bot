# W190.1 SPEC: every line, every arm, each at its own side and price

## Expert sheet
- Discipline: market making on binary contracts. Terms: string (one line, one arm, one side, one way in, one price); take; rest (a bid that may never fill).
- Method: one string per arm per line, each priced at what that trade would really pay with its own fee. Rejected: one mid price per line with arms as labels (a taker and a maker would look equal).
- Evidence: price, fee and edge checked by arithmetic (20 strings a sport). Nothing is graded on results. Reference class: a quoting desk's book of possible orders.
- Likely failures here: (1) two arms quoted at one price; (2) an arm silently missing, or removed because we hold no price; (3) a resting bid read as if it always fills.
- Data: saved quotes and saved games. Missing: the previous row's price (day-earlier proxy, named on the string), saved player games for NFL and NHL, a measured waiting rule outside NBA T2 four props, any live sportsbook price.
- Practice checked: fill probability and return after the fill run against each other (Albers et al., https://arxiv.org/abs/2502.18625); one-sided flow hurts makers on prediction markets (https://conference.nber.org/conf_papers/f243677.pdf, search summary only). So a rest string carries "may never fill" and its fill rate only where measured.

## Five arms, two ways in, on a game line, a player bet or a combo leg (rewritten after the 12-31 addendum)

Options are routed, never removed. Our price is one view, not an entry ticket. A string cannot act only when the trade does not exist at this moment.
Taking pays the offer of the side bought (NO pays 1 - bid). Resting joins that side's own best bid, or bids 1c when nobody is bidding, and may never fill.
Fees are the live Kalshi fee for the series and the way in. `edge` = a view's price of that side - entry - fee; empty without a view.

| Arm | Side | No side when | Rule its worth was measured with (`retro_route.arm_nets`) |
|---|---|---|---|
| RIDE | favourite (mid >= 0.5 is YES) | no quote on either side | same |
| FADE | the other side | same | same |
| MODEL_FADE | side with the larger edge net of the taker fee, one string a view | no view | same; its old worth applies only where edge > 0, said on the string |
| MOMENTUM | sign of the move since the ticker's earlier price, if at least 0.005 | no earlier price, or no move | same; a day-old earlier price is a different rule, said on the string |
| POT_OF_GOLD | the cheap side of a 1-15c or 85-99c line | mid outside those bands | same, with the pinned W92 fee; live fee used here, said on the string |

| Way in | Price | Does not exist when |
|---|---|---|
| take | the offer of that side | nothing is offered on that side |
| rest, measured rule | that side's own bid + 1c, with its start and cancel minutes and past fill rate. NBA points, rebounds, assists and threes at T2, spread 2c or more, only the rule's side | too close to the start to cancel (the plain bid is listed then) |
| rest, plain | that side's own best bid; 1c when there is none. "no measured rule" | locked book: a bid there would take |

- A parlay is one row with legs: every arm refused, "a parlay has no order book here".
- In-play bands (T4*, T5): same side rules; no arm's worth was measured there, said on the string.
- Several waiting prices or longshots on a ladder are several strings: the ticker and `how` tell them apart.
- Extra key `note` on a string names every difference from the measured rule; `rest` carries the measured rule's numbers.

## Views (only MODEL_FADE needs one)

| View | Where it comes from | Which markets have it |
|---|---|---|
| our game | `game_path.decide` | the markets a game model answers at that band (listed on each page) |
| ladder | the same game's other lines, `line_answers.ladder_gap_of`: this mid minus the gap, quotes within 90 minutes | winner, spread, game total, team total. Not player bets |
| books | nothing holds a live sportsbook price: `book_gap` is a question name in `one_machine.QUESTIONS` with no writer and no row field | none. Unfilled |

## The caller, `scripts/run_game_board.py`
Newest row per (ticker, band), before and during the game; `game_path.decide` asked with the switch on (the row is not changed); one record per line with its arms
inside, written only when a price, a fact or a side changed; a reader restores the strings exactly. Bar: under 20 MB a night at a full slate, under 150 MB memory.
