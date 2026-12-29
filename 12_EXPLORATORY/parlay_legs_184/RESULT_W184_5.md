# W184.5: one parlay ticket priced both ways

Exploratory. Demo and shadow only. No order, no install, nothing switched on. Kelly 0.

## Answers

1. **On the same tickets, market legs beat our simulated game.** 2 and 3 legs.
2. **Adding the links to market legs does not measurably beat plain multiplying** on short NBA tickets. The bar as written is **not met** against multiplying.
3. **About half of the 4.2c on public tickets is those tickets' own legs priced too low.** The rest (2.2c, interval -1.1 to +5.4) cannot be told from zero.
4. **No refit of the links was accepted.** `LINKS` is unchanged.
5. **No kind of 8+ leg ticket returned something distinguishable from positive after fees.** One 2-leg kind did on the sell side, at a modelled price.

## The same tickets, three ways

Last season's NBA props and lines, built by a fixed rule (`SPEC.md`), priced 15 to 60 cents, 209 nights. Night is the unit. Log loss, lower is better.

A = market legs multiplied. B = market legs with tested links. C = our simulated game.

| Set | Legs | Tickets | Hit | Price A / B / C | Log loss A / B / C | B - A | B - C (90%) |
|---|---|---|---|---|---|---|---|
| priceable | 2 | 26,995 | .269 | .269 / .268 / .262 | .56807 / .56797 / .57717 | -.0001 (-.0005 to .0003) | -.0092 (-.0125 to -.0060) |
| priceable | 3 | 18,280 | .196 | .198 / .198 / .168 | .48759 / .48758 / .49616 | -.00001 (-.0001 to .0001) | -.0086 (-.0131 to -.0045) |
| wide | 2 | 43,619 | .289 | .288 / .288 / .280 | .57942 / .57947 / .59039 | +.00004 | -.0109 |
| wide | 3 | 37,653 | .211 | .209 / .209 / .184 | .50759 / .50758 / .51635 | | |
| cross-game | 2 | 7,480 | .286 | | .57592 / .57597 / .58879 | | |
| cross-game | 3 | 6,760 | | | .51391 / .51388 / .52225 | | |

- What could be seen was stated before scoring: the expected gain over multiplying (.00044) was below the smallest difference the sample shows (.00055). So "links add nothing" is not shown either. Three legs cannot be told apart.
- The hit rate minus price B on 2 legs is +.0003 (-.0035 to +.0039).
- `price()` still answers "unproven" for three NBA legs.
- 183.3's switch (`PM_ONE_MACHINE_PLAYERS`) judges parlays on market legs. The legs' prices **are** better than the simulated game on the same tickets, so that is not a reason to keep it off. Turning it on is the window's call.

## Why the public tickets show 7c and our link shows nothing (teammates' points)

| Test | Both hit minus price, cents (90%) | Reading |
|---|---|---|
| Last season's own quoted legs, against multiplying (6,117 pairs, 170 nights) | -2.0 (-3.4 to -0.5) | opposite sign to the public +7 |
| Same, against linked price | -1.8 (-3.2 to -0.3) | |
| Quoted 4 h out / 60 min out | -1.6 / -1.7 | late news is not the cause |
| Both legs 50c+ / one each / both under 50c | -0.75 / -2.1 / -2.1 | no side choice flips it |
| Star out (n=266) / nobody out | -9.0 (-14.6 to -3.6) / -1.45 | |
| Public tickets (537 pairs, 32 nights) | +7.2 (2.0 to 12.4) | |
| Public, once per player pair / once per game | +6.1 (-3.4 to 13.8) / +5.1 (0.25 to 10.7) | repeats explain some, not all |

Split added after the first test: of the public teammate gap, the legs' own miss explains **2.6c (1.6 to 3.6)** and **4.6c (-0.3 to 9.6)** is left. Over all accepted pairs (2,277), 4.2c = **2.0c from the legs (1.5 to 2.6)** + 2.2c left (-1.1 to 5.4).

**Named cause:** people's tickets hold legs that were cheaper than they should have been. The leg correction was computed on the same public legs, so it is in-sample and likely flatters the legs' share.

## Links before and after

Refit on games up to 01-31, judged from 02-01 (pair log loss, new minus current; negative is better).

| Pair | Fit n | Current rho | Refit rho | Judged | Decision |
|---|---|---|---|---|---|
| points x points, opponents | 766 | .0194 | -.0553 | +.0013 (.0004 to .0022) | worse |
| points x points, teammates | 649 | -.0136 | .0114 | +.0005 | worse |
| points x rebounds, teammates | 1,120 | .0156 | .0114 | -.00003 | no difference |
| assists x rebounds, same player | 519 | .2265 | .1413 | -.0031 (-.0058 to -.0002) | better |

On whole tickets the refit moves nothing (2 legs 0.0000, -.0003 to .0003; 3 legs +.0003). **Not accepted.** Limit: the fit window holds only about a tenth of the pairs (649 of 6,117 teammate pairs) because early prop quotes are thin. The cut was not moved after looking.

Parked for R&D: assists x rebounds (same player) may be too strong; points x threes (same player) hits 6.4c (4.5 to 8.2) above the unlinked price and has no tested link. Both are read on pairs that include the legs' own miss.

## Both sides, after fees

Fee is `0.07 q (1-q)`, **not verified for combos**. Cents per ticket, 90% by night.

**2 and 3 legs.** No traded 2 or 3 leg ticket has a leg list, so the price is **modelled** (our price plus a markup of 1.23c / 1.05c). This is not evidence about real quotes.

| Kind | Pass | Buys, return | Sells, return | Buy everything | Sell everything |
|---|---|---|---|---|---|
| priceable 2 | 24,417 | 694: -0.5 (-3.6 to +2.7) | 1,884: +2.0 (0.3 to 3.7) | -2.6 (-3.0 to -2.2) | -0.15 (-0.5 to +0.2) |
| priceable 3, cross-game | all | none | none | -2.4 to -2.9 | about 0 |
| wide 2 | | 125: -2.8 | 320: -0.6 | | |

All 1,884 sells are one kind: same player, assists NO with rebounds YES. That is the link flagged above as possibly too strong, so do not act on it.

**Longshots, the pot-of-gold arm** (1,635 tickets people really traded, 8+ legs, 44 nights; price 2.67c, ours 2.37c, hit 2.63c). These were already read by 183.3 and were read a second time here. Nothing was fitted on them.

| Kind | Tickets | Buys | Sells, return | Buy everything | Sell everything |
|---|---|---|---|---|---|
| all | 1,635 | 3: -28.9 | 70: -0.3 (-7.3 to 6.4) | -0.2 | -0.1 |
| under 10c | 1,542 | 1 | 43: -1.9 | +0.1 (-1.0 to 1.8) | -0.35 |
| 10c and up | 93 | 2 | 27: +2.1 (-12 to 14.5) | -5.8 | +3.7 (-6.9 to 12.4) |

Multiplying instead of linking picks the same tickets. For shorter real combos, W169.1 (`pot_of_gold/RESULT_W169_1.md` section 2, 13,877 combos) has 2 legs price .293 hit .288, 3 legs .211 / .210, 8+ .033 / .024 with the other side +0.73c (0.11 to 1.28).

## The log now keeps the legs

`scripts/run_parlay_log.py` already saved each leg, its quote, both ticket prices and what was paid. Added:

- **Results:** each run settles the last 7 night files into `settled-<date>.jsonl.gz` (ticket result and each leg's). Night files are never rewritten.
- **Check:** NBA, NFL and NHL replay with real public settle reads: 323 of 323 settled, 12 calls, peak memory **63.7 MB** (bar 150). Ticket result agreed with its legs on 323 of 323.
- **Not covered:** `scripts/combo_rfq_demo.py` quotes do not save legs (not owned by this block).

## The switch and one night

`PM_PARLAY_LINKS_V2`, default **OFF**. On: each logged row also says buy, sell or pass (market legs with links against the ticket's price, 1c after fees). Off: rows are byte-identical. It carries no new link. The parlay log is not installed.

Night 2026-02-01, 183 two-leg NBA tickets, modelled price (`night.json`):

| | Buy | Sell | Pass | Summed return of the picks |
|---|---|---|---|---|
| Before (simulated game) | 37 | 74 | 72 | -412.6c |
| After (market legs with links) | 6 | 21 | 156 | +103.0c |

109 tickets changed pick. The NBA parlay cell's own choice is NO_BET on 183 of 183 before and after. One night is one sample; the returns prove nothing.

Example: Claxton under 7.5 rebounds with 4+ assists (02-01, BKN at DET). Price 20.5c (modelled), simulated game 28.6c, market links 16.0c: **buy before, sell after**; it did not hit.

Football and hockey: on the replayed night the switch gave NFL 2 buys and 2 sells of 223 rows, NHL none of 33. There is no earlier decision to compare (the log decided nothing) and no past season of quotes to judge them on.

## Not verified

- The combo fee.
- Any 2 or 3 leg price really offered; all are modelled.
- The settle step and memory on the server.
- Football and hockey links: not refitted, not scored.
- Reasons for absence January to April are thin (GG-2174).
- To check the settle step, public results of the replayed night's tickets and legs (games after 11-01) were read. Nothing was fitted on them and no frozen test's rows or scores were read.

## Open for the window

1. `combo_rfq_demo.py` should save the legs and both prices for every quote: it is the only source of real 2 and 3 leg prices.
2. Whether to turn `PM_ONE_MACHINE_PLAYERS` on, given the same-ticket result above.
3. `parlay_log_install` is still waiting; nothing accumulates until it runs.
