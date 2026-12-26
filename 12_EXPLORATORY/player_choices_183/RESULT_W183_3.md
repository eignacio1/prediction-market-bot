# W183.3 - choices for every prop, parlay and team-total cell without a tree

Run 2026-12-26 on a Mac. Declared version: `SPEC.md` (with Amendment 1). BET TEST: routing. Nothing here is a verdict on our price. Demo and
shadow only, Kelly 0, no orders, nothing installed, nothing run on the box.

## Short answer
- All 24 cells now have choices with all five arms listed. **No leaf is armed: every pick is NO_BET, pot of gold included.**
- 12 cells have their own NBA quotes; 12 are borrowed and marked.
- The parlay price's low bias is in the engine's joint chance. Pricing from the legs' market prices does not show it.
- Wired behind `PM_ONE_MACHINE_PLAYERS`, **OFF**. So this is built and passed tests, not finished: the bot does nothing differently today.

## The cells

| Cells | Count | Source |
|---|---|---|
| NBA points, rebounds, assists, threes at T2 and T3 | 8 | own quotes, pooled across the four stats |
| Same four at T1 | 4 | borrowed: the same stat at T2 (no quotes 12-48h out) |
| NBA PRA T1 | 1 | borrowed: the four stats pooled |
| NFL player cells | 9 | borrowed: NBA props by price range |
| NBA same-game parlay T3 | 1 | borrowed: NBA props by price range |
| NHL team total T1 | 1 | borrowed: NBA props; 10-15c from the W122 table |

Keys are `<registry name>|<band>`. Files: `decision_trees/choices/{nba_players,nfl_players,nba_parlay,nhl_teamtotal}.json`, five price leaves
per cell. Data: 13,665 judged quotes, fitted before 2026-03-13, last 30% of games held out. 45 of 433 scored arm entries are above zero;
none has a 90% lower bound above zero. Held out: 47 of 151 above zero.

## What the NBA props say (net per contract after the taker fee, bought at the ask, held; pooled)

| YES price | Buy the favourite (RIDE) T2 / T3 | Buy the underdog (FADE) T2 / T3 | Games to see a true +2c |
|---|---|---|---|
| 15c or under | -8.3c / -12.0c | -1.2c / +1.0c | about 1,100-1,400 (17-26 here) |
| 15-35c | -28.1c / -29.6c | -5.1c / -5.8c | about 800-1,400 (326-378 here) |
| 35-65c | -6.9c / -5.7c | -4.6c / -4.7c | about 200 (675-706 here) |
| 65-85c | -9.1c / -6.5c | -1.5c / -3.1c | about 800-900 (372-441 here) |
| over 85c | +4.9c / -10.9c | -11.3c / +3.9c | about 900-1,200 (7-17 here) |

The large loss on the favourite in the 15-35c row is the book: 20% (T2) and 26% (T3) of those quotes have a YES bid of 5c or less, so the
other side costs 95c or more. Buying at the ask there is not a real option; resting orders were not tested.

Star out (reported, not wired; unknown for much of the season, GG-2174): no arm is above zero with or without one.

## Pot of gold

| Where | Buying the longshot | Selling it |
|---|---|---|
| NBA props 15c or under (T3, pooled) | +1.0c, se 8.8c, 26 games | -12.0c |
| Game lines (W122 table rows), by sport | MLB -4.0c, NBA -7.9c, NFL -5.7c, NHL -3.5c | MLB -3.0c, NBA -10.5c, NFL -2.9c, NHL -9.1c |
| Parlays traded at 15c or under (1,589 tickets, 44 nights) | +0.12c [-1.07, +1.49] | -0.37c [-1.75, +0.82] |

Caveats: the W122 table is a 2026-11-20 re-score and may include games after 11-01, so it is read here, not fitted on. The parlay rows are
post-November and are evaluation only. Cells with a positive mean exist in every game-line row (6, 1, 2, 3 of the bought side); none of
them had passed the table's own test.

## The parlay price

Read on 1,635 settled public tickets (8+ legs, 44 nights). Nothing was fitted.

| Check | Result |
|---|---|
| Each leg hits minus its market price (6,700 market-sides) | +0.31c [-0.62, +1.19] |
| Ticket hit rate / product of legs / product with accepted links / traded price | 2.63% / 2.36% / 2.37% / 2.67% |
| Hit minus the linked price | +0.26c [-1.12, +1.86] |
| Hit minus the plain product | +0.27c [-1.11, +1.86] |
| Same-game leg pairs (9,514): both hit minus product | +1.0c [-1.9, +3.6] |
| Pairs with an accepted link (2,277): both hit minus linked price | +4.2c [+1.5, +6.9] |
| The 125 settled quotes: our price / hit rate | 25.7% / 36.8%, gap +11.1c [+4.1, +18.1] |

Gap on the 125 by leg count: 2 legs +7.7c, 3-4 +19.5c, 5-7 +5.7c, 8 or more -0.4c.

**Before and after: +11.1c with the engine's joint chance (125 quotes) to +0.26c with market legs (1,635 tickets).** These are different
tickets, and the 125 carry no leg list, so they could not be re-priced one by one. That the engine joint is the cause is an inference.

- **Fix:** with the switch on, a parlay is priced from its legs' market mids, with the accepted links when the pairs price exists; the engine
  joint is logged beside it as `engine_joint_p`. A missing leg quote gives no price and no bet.
- Above four legs the production path falls back to the plain product. The two differ by 0.01c here.
- Accepted links look **understated** on the pairs ticket buyers choose (NBA points with points, same team +7.1c; NFL pass yards with
  touchdown +14.8c). Buyer selection and post-November data: a refit candidate on earlier data. No link was changed.
- Fee: `money.fee_rate` for parlays (taker 0.0175) matches the rate `run_parlay_log.py` uses.

## One slate (night 2026-04-12, replay, inside the held-out window)

251 NBA prop rows. All 251 got a choice, 251 changed reason (`no_tested_rule` to `choices_no_leaf_proven`), **0 changed arm**.

Example: `KXNBAPTS-26APR12ORLBOS-ORLWCARTER34-10`, T2, bid 55c ask 75c. Before: NO_BET, no tested rule. After: NO_BET, no leaf proven, with
RIDE -9.1c, FADE -1.5c, MODEL_FADE -1.7c (se 1.8c, 178 games).

No NFL or NHL rows are in the quote file, so none was replayed.

## Wiring

- `board_draws/challenger.py` `prop_decision`: player rows and `NHL_TEAM_TOTAL` read their choices.
- `scripts/run_pot_of_gold.py`, `scripts/run_parlay_log.py`: parlay price and the parlay cell's choices.
- Switch off: rows unchanged. Switch on: a game-line row is byte-identical. Tests: `tests/test_every_cell_has_choices.py`.

## Checks

- 200 settled prop quotes against box scores (before fitting): 0 missing, 0 disagree with Kalshi's settlement.
- Failure modes checked: longshot rule from a few hot nights (Amendment 1), parlay priced by multiplying (reported against links), an arm
  skipped as unlikely (all five on every leaf).

## Also tried
1. First build: armed one leaf, NBA rebounds T2 over 85c, on 4 fit games that all won. Amendment 1 added the error floor.
2. A floor per game instead of per quote: armed nothing, error bars far too wide. Dropped.
3. Declared version (floor per quote): 24 cells, 0 armed.

## Not done, not verified
- Nothing ran on the box; the switch is off and its memory use is not measured.
- Football has no season of prop quotes with results. Its numbers are NBA numbers.
- PRA has no quotes at all.
- No second source checked parlay settlement.
- The parlay log does not know tip time, so it files every NBA same-game ticket under T3.
- Four baseball hit cells: untouched, idle until March.

Re-run: `scripts/build_player_choices.py`; `parlay_gap.py`, `pot_of_gold.py`, `slate.py` in this folder.
