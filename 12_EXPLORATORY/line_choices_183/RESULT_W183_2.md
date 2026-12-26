# W183.2: the choices of every game-line cell (2026-12-26)

**Built and wired, switch `PM_ONE_MACHINE` OFF. The block's bar is not met.** 33 cells carry choices that ask about the game and start from
their neighbours. Sharing beats learning alone everywhere, but beats assuming nothing only in hockey. No choice rests on our price:
moving it 3 points changes no pick. Shadow log only, Kelly 0, no order, nothing run on the server.

## Miss of the estimates on held-out whole games (cents; lower is better; 40 random halves)

| Sport | Sharing | Alone | Assume nothing | Halves sharing beat nothing | Kept |
|---|---|---|---|---|---|
| NBA | 5.17 | 7.35 | **4.98** | 2 of 40 | no |
| NFL | 6.21 | 8.21 | **6.13** | 14 of 40 | no |
| NHL | **4.12** | 5.47 | 4.17 | 30 of 40 | yes, by 0.05c |

Sharing beat alone in 40 of 40 halves in all three. The pilot's gain (3.24 v 4.28) held against alone, not against nothing.

## The bar

| Bar | Result |
|---|---|
| 33 cells, five arms listed | met; an arm with no past rows is null |
| 6 football moneyline and team-total cells marked borrowed | met (no past rows) |
| Sharing beats alone and nothing, else that sport starts from no bet | NBA and NFL start from no bet; NHL kept |
| Choices that answer to our price at least 15% (from 5.3%) | **not met.** 297 of 330 leaves ask our price; 0 of 200 real rows changed choice on a 3-point move either way (leaves changed on 4 to 10 rows per market each way). `connection_map` still reads 20 of 365: it reads the serving map, not these files |

## What the picks are

- 327 of 330 leaves: no bet. 3 leaves: **RIDE, NHL totals T1 to T3, in the leaf used when we have no price of our own**
  (net +1.8c, one standard error 1.6c, 79 to 82 games). That barely clears the declared rule, one standard error, on 330 leaves tried.
- **Those rows are the 2025-26 playoffs** (all 82 games with no price are playoff games; our base-rate file has none). So the leaf is really
  "playoff totals". Live, any hockey total with no saved game would log RIDE, regular season included. Log only; read it as that.
- Arm counts, chosen on last season's rows (old map: state only, no filters, not a replay of what served):

| Sport | Old map: ride / fade / momentum / no side | New: ride / no bet |
|---|---|---|
| NBA | 925 / 1422 / 1830 / 12052 | 0 / 16229 |
| NFL | 1743 / 1089 / 372 / 2968 | 0 / 6172 |
| NHL | 2292 / 1097 / 3685 / 16071 | 969 / 22176 |

## Returns after costs on held-out halves (reported, not the verdict)

The pick is relearned in each half, before the sport gate.

| Sport | New: bets a half, c a bet | Old map: bets a half, c a bet |
|---|---|---|
| NBA | 52, +0.09 | 2091, -1.88 |
| NFL | 38, -5.57 | 1617, -1.82 |
| NHL | 183, +0.34 | 3514, -1.57 |

By arm in the new choices: NBA price-fade 26 bets +1.7c, fade 18 bets -0.1c; NHL ride 76 bets +2.6c, price-fade 64 bets -2.3c.
No bet returns zero. None of these is large enough to mean anything by itself.

## How far a cell moved

The level above all sports is near zero for ride, fade, momentum and pot of gold, and the median cell weight on its own games is 0 to 0.09.
Only our-price fade has a spread between leaves. The game's reason (injury, pace, quarterback, goalie) added nothing held out
(NBA 6.50 with, 6.49 without; NFL 7.87, 7.86), so no leaf cuts on it.

## Our price

- Brier, ours / market mid: NBA .2123 / .2010, NFL .2314 / .2254, NHL .2184 / .2184. Ours is worse or level, which is why the price-fade
  earns little.
- Saved football games sit on the market's line, so football "our price" is the same games re-centred on our own margin. Football totals
  and team totals have no price of ours live: the question is left unanswered.
- Live, `why` and the book gap are never answered (no leaf reads them). The other-lines question reads this cell's own log, rows 90 minutes
  old or newer.

## One game a sport, every line at T3 (old map -> new)

- **NBA LAC at POR, 04-10:** 11 lines. Old: momentum on POR -11 and total 228, ride on total 213, fade on total 240, no bet on 7. New: no bet on all 11.
- **NFL KC v LAC, 09-05:** 8 lines. Old: ride NO on three spreads, momentum YES on three totals, no bet on 2. New: no bet on all 8.
- **NHL LA at CBJ, 03-09:** 7 lines. Old: momentum on total 7, no bet on 6. New: no bet on all 7.

Full rows: `report.json`.

## Cells with too few games (for 183.4's lessons to fill first)

NFL moneyline and team total (0 games); NBA team total T1 (29), then T2 (217) and T3 (313). Also no other-lines answer for any team total
or the hockey puck line.

## Built

`decision_trees/line_answers.py` (answers, the same for the table and the live row) · `shadow_route.py` logs `router_one_machine` beside
`router`, in its own try; orders read `router` only · `choices/{nba,nfl,nhl}_lines.json` · switch rows in `running_inventory.py` and
`job_memory_fit.py` · asset row `line_choices_shared` · `tests/test_w183_2_lines.py` (7: OFF is byte-identical, price from the saved game
and never the row's `p_yes`, a bad choices file keeps the old answer).

Here: `SPEC.md`, `table.py`, `learn.py`, `report.py`, `halves.py`, `nhl_pull.py`, `rows.csv.gz`, `judge.json`, `report.json`, `halves.json`.

## Departures and what was not verified

- **Judged twice.** A first run used 177 hockey games while the price pull ran: no sport was kept. The final run used the full pull (1,283
  games) with the same code and design. Hockey's "kept" comes from the second run only.
- The hockey pull took about 60 minutes, at the in-session limit.
- The NBA winner rows are quoted from the favourite's side while the ticker names the home team; the table takes the team from the venue.
- Not verified: anything on the server; the switch on a real live row with a real saved game (there is none on this Mac); the log-tail
  lookup on server-sized files; that the NBA margin price was produced without its own game beyond reading how it was built.
- `gap_se` is a declared width, not a measured one.

## Open for the window

- The "no price of ours" leaf mixes "playoffs" with "no saved game". A later pass should not let it carry a bet.
- Turning the switch on only adds a log block. It gives rows to read, not better choices: the choices are no bet almost everywhere.

Hypothesis closed (EXP-W183.2, parked for R&D): shared learning on these leaves does not beat assuming nothing for NBA or NFL game lines.

Sources read for the method: [Toronto lecture on hierarchical models](https://www.cs.toronto.edu/~guerzhoy/1626s26/topics/hierarchical_models.html),
[Gelman CDC talk](https://sites.stat.columbia.edu/gelman/presentations/cdctalk.pdf),
[Stan MRP guide](https://mc-stan.org/docs/2_25/stan-users-guide/multilevel-regression-and-poststratification.html).
