# Pilots behind Wave 188 (window, 2026-12-30)

Public data and our own committed results only. No sealed outcome was read. The football pilots ran inline and their code was not kept: a block that uses one re-runs it.

## 1. Why the NBA draw still sells its stars short (`nba_star_draw.py`; made-up nine-man team, 200,000 games, team total 115)

| Star priced at | Drawn mean, trim centred (187.1) | Drawn mean, weights solved so each man's mean is his price | 20+ | 25+ | 30+ (centred > solved) |
|---|---|---|---|---|---|
| 22 | 21.69 (-0.31) | 21.96 | .581 > .596 | .322 > .336 | .145 > .154 |
| 27 | 26.57 (-0.43) | 26.97 | .793 > .806 | .564 > .582 | .337 > .354 |
| 32, team's prices add to 114.5 | 30.66 (**-1.34**) | 31.38 | .900 > .911 | .734 > .758 | .519 > .549 |

- The loss is small when the nine prices add to well under the team's total and large when they fill it: the draw shares out a fixed team total, so when the prices do not leave room the star pays most.
- The form term's rounding costs about 0.15 to 0.35 of it. The 42-minute cap costs about 0.1. Neither is the main cause.
- 187.1 measured -1.20 on real stars, so the likely cause is the sum of prices against the drawn team total. **Not checked on real games.**
- Solving the weights is about ten lines. It moves other men too, so the block must judge everyone.
- A 22-point star with the right mean gives .596 / .336 / .154. Last season's stars averaged 22.4 and did .594 / .365 / .185 (187.1). So the mean fixes 20+; some of the 25+ and 30+ gap is width. One man against a mix of men: a hint, not a proof.

## 2. A football total of our own (2,467 games, 2018 to 2026, walk forward, simple team ratings)

| | Root mean squared miss |
|---|---|
| Season average | 13.96 |
| Team ratings | 13.63 |
| Team ratings with weather (dome, wind over 10, cold) | 13.56; weather's gain 1.95 squared [0.64, 3.27] |
| Closing total | 13.19 |
| Closing total and ours mixed | 13.17 |

Weather used here is what it was, not the forecast: a ceiling. **Corrected by the auditor:** Wave 180 already judged our total (13.17 against 12.91 for the close on 678 games, adds nothing) and wind over 10 is already in `game_rating.py`. Not a lead; only dome and cold are new.

## 3. Tried and dropped
- **College stats for rookies** (Muse job K). Draft position helps (receivers' squared miss 1066 to 941). College adds nothing on top: receivers +3.3 worse [0.6, 6.4], tight ends -24 [-54, 6.5], backs -17 [-50, 17].
- **A backup quarterback changes how often his team throws:** 972 games, attempts -0.20, no gain.

## 4. Waiting, what is already seen (committed results of 183 to 186)

| Unders, waiting | Worth an order | Games |
|---|---|---|
| Football receptions 2025-26 / this season to 10-29 | +2.08c (0.78) / +1.50c | 145 / 93 |
| Football receiving yards / rushing yards 2025-26 | +1.38c / +1.14c | see 185.3 |
| Baseball total bases / home runs, 2026 | +3.69c / +2.71c | 384 / 226 |

1,404 matched baseball games of 2026 were never pulled by 186.4. At 186.4's rates that is about 517 games with an order for total bases and 304 for home runs.

## 5. Dates read from the feeds
Baseball's first regular-season day is 2027-03-24, spring games from 2027-02-19 (MLB schedule feed). Football week 18 is all on 2027-01-10 (nflverse schedule); the live ratings date from 12-25 00:00Z and are refused after 9 days (01-03 00:00Z); the who-is-out list after 7.
