# W179.3 RESULT: the NHL price, why it faded, and one version with form and who is out

**Last reviewed:** 2026-12-24. DEPTH D4 (NHL). EXPLORATORY challenger. `PM_NHL_TEAM_FORM` ships OFF. No orders, Kelly 0, nothing installed.
No result of a game on or after 2026-11-01 fitted, chose or judged anything. SPEC.md (with three amendments) was committed ahead of each step.

## In short
- **Why it faded:** hockey teams got more even from 2022-23 to 2025-26, so even a team-strength model fitted to the season itself, scored on
  dates it had not seen, had far less to find. Our coefficients and inputs did not get worse.
- **Form plus who is out passes, held out** (four seasons, 4 of 4, on both margin and total). It wins back about .004 of winner log loss a
  season, against a slide of .024. It does not undo the slide.
- **Distance to Kalshi before and after: 0.388 to 0.354 goals of margin** (2025-26, 1,309 games, as the price actually moves).
- Matching Kalshi is the floor. Nothing here is a betting result.

## Step 2: the four suspects (SLIDE.md)
The slide is the gain over a flat home rate, 2022-23 minus 2025-26: **+0.0239** log loss [+0.0122, +0.0355]. By season: .0322, .0235,
.0172, .0083.

| suspect | part of the slide | share | 95% interval | reading |
|---|---|---|---|---|
| (a) league more even (the ceiling fell) | +0.0314 | 132% | +0.0138 to +0.0490 | **the cause** |
| (b) frozen coefficients aged | -0.0033 | -14% | -0.0079 to +0.0014 | not shown |
| (c) inputs capture less of what is there | -0.0042 | -18% | -0.0171 to +0.0088 | not shown |
| flat-yardstick arithmetic | -0.0001 | -1% | -0.0040 to +0.0037 | nothing |
| (d) the market shrank its spread too | cannot be answered | | | one season of Kalshi prices only |

- The first four rows add to the slide exactly. The wave's bar (three quarters named) is met by (a).
- Ceiling by season: .0376, .0279, .0132, .0061.
- Inside (c): expected-goals matchup adds less (+0.0225) because there is less to add; the spread of expected goals fell .126 to .100. UTA's
  team id changed (59 to 68) in 2025 and restarted its rating; too small to show here.
- (d), what 2025-26 can say: gain over flat ours +.0084, Kalshi +.0104 [-.0004, +.0213], sportsbook +.0106. The market found little too.
- **Weakness of the measure:** the "ceiling" knows team results only, and our engine beats it in 2024-25 and 2025-26. It measures how much
  team strength separates games, not the most any model could do.
- No step-2 fix joins the price (Amendment 2): a more even league is not a model fault.

## Step 3: form (FORM.md)
Last-25 leftover goals per team, `sum / (n + 25)`. Margin squared error, leave one season out (goals^2, negative is better).

| version | pooled | seasons below 0 | rule |
|---|---|---|---|
| v1 raw leftover (listed) | -0.0343 [-0.0601, -0.0091] | 4/4 | n/a |
| v2, shooting and save luck counted at w = .25 (judged) | -0.0706 [-0.1066, -0.0346] | 4/4 | **PASS** |

## Step 4: form and who is out in one fit, judged once (JOIN.md)
| version | margin sq. error | total log loss | winner log loss |
|---|---|---|---|
| **judged: form + absences, skater capped** | -0.0807 [-0.1215, -0.0403] | -0.00172 [-0.00325, -0.00016] | -0.00429 [-0.00651, -0.00195] |
| listed: form alone | -0.0706 | -0.00010 [-0.00040, +0.00021] | -0.00367 |
| listed: absences alone, capped | -0.0146 [-0.0324, +0.0032] | -0.00162 | -0.00082 |
| listed: form + absences, uncapped | -0.0822 | -0.00201 | -0.00436 |

- **PASS** on margin and on total, 4 of 4 seasons each. Goals likelihood -0.00755 [-0.01125, -0.00377] per game.
- Smallest change these games could show (80% power): margin .050, total .0020, winner .0029. The total gain is just under that size.
- Form carries the margin; absences carry the total.
- **As the price actually moves** (AS_PRICED.md; the expected margin moves 0.936 of the tested shift): margin -0.0809 [-0.1190, -0.0430],
  PASS. Winner log loss by season -.0035, -.0061, -.0032, -.0043.
- **Goalie and skater:** one skater is capped at .19 goals of value / 1.8 (the goalie's 95th percentile in W178.5's units). With the weights
  fitted here that is at most .17 goals on the margin but **.23 on the total**, above the goalie's 95th percentile (.19) and below the
  goalie's largest (.41). A third-line winger is nowhere near it.

## Step 5: against Kalshi, 2025-26 (KALSHI.md)
Log loss, ours minus the market's (negative means ahead).

| family | priced by | games | gap today | gap with the judged version |
|---|---|---|---|---|
| winner | Kalshi | 1309 | +0.0020 [-0.0045, +0.0086] | -0.0023 [-0.0081, +0.0036] |
| total | sportsbook close (stand-in) | 1263 | +0.0049 | +0.0027 [-0.0025, +0.0081] |
| puck line | sportsbook close (stand-in) | 1309 | +0.0035 | -0.0035 [-0.0129, +0.0062] |

- Winner and puck line move from behind the market to slightly ahead of it, neither beyond chance. Only the winner has a Kalshi price.
- Spread of the home win probability: ours .065 to .089, Kalshi .094.
- The margin gap to Kalshi narrows in 5 of 7 months (not in October or February).
- Form alone sits closer to Kalshi (.344 as tested) than the judged version (.362 as tested, .354 as priced): Kalshi appears to weigh
  absences less than we do. Results say keep them; the total needs them.

## What the price still misses, in order (add-in)
Gap = Kalshi's margin minus ours. Size = goals per one standard deviation of the factor, one at a time.

| rank | what | goals | share of gap variance | t |
|---|---|---|---|---|
| 1 | the same team missed again (diagnosis only: uses Kalshi's price) | +0.201 | .33 | +25.8 |
| 2 | tonight's starter against the previous starter | +0.132 | .14 | +15.5 |
| 3 | last season's goal margin | +0.127 | .13 | +12.6 |
| 4 | who is out, left over (we weigh it more than Kalshi) | -0.102 | .08 | -11.7 |
| 5 | our margin late in the season | -0.088 | .06 | -8.7 |

Then: size of favourite -0.079 (t -8.6), this season's goal margin +0.043 (t +4.5), rest days -0.019 (t -2.2).

**The one build (starter swap):** closer to Kalshi (.3537 to .3465) but not to results: margin squared error +0.0011 [-0.0057, +0.0075].
Hypothesis closed (W179.3 starter swap, parked for R&D). Not wired. Last season's margin (rank 3) is the next thing to declare.

## Step 6: wiring
- `nhl_engine/team_form_nhl.py`: `shift(home, away, game_date, as_of, inputs)`; `for_game` is the box hook. Live weights are fitted on all
  four seasons: w .25, form 1.115, absences 1.645 (margin) and 2.133 (total), skater cap .19 / 1.8, last 25, shrink 25.
- One switch, `PM_NHL_TEAM_FORM`, OFF. Off: nothing is read and the draws are identical (tested). On: it replaces the W178.5 `who_out` path.
  With it off, `PM_NHL_WHO_PLAYS` now has its box hook in `box_sources.py`.
- Live against study, 2025-26, 1,312 games (LIVE_CHECK.md): luck identical; leftover margin correlates .9967. The live path uses the frozen
  fit, the study the other seasons' fit, and this check could not load the prior season.
- **The box must hold:** the NHL event store for the current and previous season (schedule, events, box players, rosters), the committed
  `12_EXPLORATORY/nhl_who_plays/values.csv.gz`, and the Muse `nhl:injuries` files.
- **TO RUN (outside 16Z-04Z):** box task `nhl_team_form_box_check`. Read-only. On the main checkout's store it found all files, 231 games of
  form, an 11-game next slate and 150 MB peak memory; there were no injury files there.

## Not verified
- The box has not run any of this.
- No past injury report exists. The study's "out" means missed the previous game and this one; a live report also names players who played
  the previous game, so the live absence effect is not the tested one.
- Muse's hockey injury file names and status words are unseen until real files arrive (unknown ones are counted, not guessed).
- The form idea was seen on all four seasons before this wave; leave-one-season-out covers the weights, not the choice of idea.
- Totals and puck line have no Kalshi prices; the sportsbook close stands in.

## Reproduce
From the repo root, `PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/nhl_price_179/<script>`: `slide.py <store>`, `form.py <store>`,
`join.py <store>`, `as_priced.py`, `kalshi.py <store>`, `live_check.py <store>`, where `<store>` is the NHL event store.
