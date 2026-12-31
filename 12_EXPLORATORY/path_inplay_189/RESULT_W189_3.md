# W189.3 - in-game cells start from our saved game

Built, OFF (`PM_GAME_PATH`; this part is `inplay`). Shadow only, no order reads it, no live row changed. SPEC.md was committed before code.
Code: `decision_trees/game_path/inplay.py`, one call in each of the two in-game scripts. Everything below: `replay.py`, on the Mac.

**In short:** 15 cells answer from our start. Our football start scored worse than the market line's at kickoff and half; hockey's cannot be told
apart. The frozen price stays the only one read. The first-minute bar is not met on football spread and team-total lines.

## Cells
- **Joined, 15:** football moneyline, spread, team total x T4NFL-ARITH, T4NFL-FLOW, T5 (9); hockey moneyline, puck line, total x T4NHL-ARITH, T5 (6).
- **Out, 3:** football game total x ARITH, FLOW, T5. `p_total_gt` takes a pre-game total and no margin, so nothing of ours is in it.
- Hockey FLOW cells are not built and not covered.

## First minute and last minute (20 past games a sport: 2024 football, 2024-25 hockey)
Gap between the kickoff / puck-drop in-play price and the saved game, mean and max.

| sport, line | n | mean | max | over the bar |
|---|---|---|---|---|
| football winner | 120 | .0000 | .0000 | 0 over 1c |
| football spread | 600 | .0143 | .0375 | **21 over 3c** |
| football team total | 480 | .0200 | .0429 | **105 over 3c** |
| hockey winner | 40 | .0000 | .0001 | 0 over 1c |
| hockey spread 1.5 | 40 | .0211 | .0287 | 0 over 3c |
| hockey total | 80 | .0045 | .0132 | 0 over 3c |

Football by line (mean/max): spread 2.5 .0257/.0285, 3.5 .0034/.008, 6.5 .0046/.0134, 7.5 .0206/.0375, 10.5 .0175/.0355; team total 17.5 .025/.0429, 20.5 .018/.0312, 23.5 .0082/.019, 27.5 .0286/.0424.
**The football bar on other lines is not met.** A normal curve cannot bend to the simulation's key numbers. Named, not tuned.

Last minute = the result: football 1200 of 1200 exact; hockey 0 of 214 off by more than 1c (3 overtime games left out of the winner).

## Do the cells answer (replayed rows, quotes made up at 1c either side of the frozen price)
| | hockey | football |
|---|---|---|
| rows priced | all (no `no_price`) | all |
| leans with a side | 234 of 320 | 1728 of 2400 |
| lean changes when our price moves 3c | 212 of 320 | 1755 of 2400 |
| lean changes when our pre-game is pushed (+3 points / +0.3 goals) | 71 of 160 | 594 of 1200 |

The quotes are synthetic. These counts show the lean moves with our game. They are not how often a real in-game quote would be taken.

## How it unfolds (100 past games a sport, log loss, our start minus market-line start, 90% interval; below zero = ours better)
Hockey 2025-26, read once:

| checkpoint | winner | total at closing line |
|---|---|---|
| puck drop | +.0057 [-.0148, +.0263] | +.0041 [-.0124, +.0207] |
| end P1 | +.0079 [-.0081, +.0242] | +.0053 [-.0084, +.0193] |
| end P2 | +.0014 [-.0098, +.0131] | +.0021 [-.0071, +.0112] |
| 10:00 left | -.0020 [-.0105, +.0071] | +.0025 [-.0039, +.0089] |
| 2:00 left | +.0011 [-.0048, +.0074] | +.0031 [-.0008, +.0074] |

Cannot be told apart at any checkpoint. The point estimate favours the market-line start at most.

Football 2025, read once:

| checkpoint | winner | spread at closing line |
|---|---|---|
| kickoff | **+.0383 [+.0055, +.0744]** | +.0338 [-.0033, +.0746] |
| end Q1 | +.0259 [-.0035, +.0587] | +.0238 [-.0082, +.0596] |
| half | **+.0217 [+.0029, +.0411]** | +.0194 [-.0008, +.0410] |
| end Q3 | +.0143 [-.0005, +.0317] | +.0120 [-.0008, +.0274] |
| 5:00 left | +.0019 [-.0041, +.0080] | +.0004 [-.0033, +.0039] |

**Our football start is worse than the market line's** (winner at kickoff and at half: interval above zero; the rest lean the same way).
The gap closes as the score takes over. The frozen price stays the only one read; a lean from our start is a record of where we disagree, not
a reason to act.

## One game a sport
"Frozen" is the row's own price from the market-line start. "Better" moves our pre-game toward the result and shows what a pre-game gain does in play.

Football, KXNFLGAME-26JAN04GBMIN-MIN (home margin +13); 'better' = our pre-game moved +3.0 toward the result

|minutes left|score h-a|frozen price|ours, lean|with a better pre-game|
|---|---|---|---|---|
|60|0-0|0.814|0.462 NO|0.514 NO|
|55|3-0|0.839|0.518 NO|0.568 NO|
|50|3-0|0.822|0.508 NO|0.555 NO|
|45|3-0|0.843|0.559 NO|0.604 NO|
|40|3-0|0.798|0.511 NO|0.553 NO|
|35|3-0|0.900|0.701 NO|0.735 NO|
|30|13-0|0.968|0.876 NO|0.894 NO|
|25|13-0|0.981|0.924 NO|0.935 NO|
|20|13-0|0.973|0.912 NO|0.924 NO|
|15|13-0|0.992|0.971 -|0.975 -|
|10|13-0|0.995|0.985 -|0.987 -|
|5|13-0|1.000|1.000 YES|1.000 YES|
|0|16-3|1.000|1.000 YES|1.000 YES|

Hockey, KXNHLGAME-26FEB28EDMSJ-SJ (final 5-4); 'better' = our pre-game moved +0.3 toward the result

|minutes left|score h-a|frozen price|ours, lean|with a better pre-game|
|---|---|---|---|---|
|60|0-0|0.409|0.425 -|0.467 YES|
|55|0-0|0.395|0.410 -|0.450 YES|
|50|1-0|0.601|0.620 -|0.652 YES|
|45|2-1|0.596|0.615 -|0.645 YES|
|40|3-1|0.771|0.790 -|0.808 YES|
|35|3-1|0.793|0.811 -|0.826 YES|
|30|3-1|0.817|0.834 -|0.846 YES|
|25|3-1|0.845|0.860 -|0.869 YES|
|20|3-2|0.701|0.718 -|0.733 YES|
|15|3-3|0.454|0.462 -|0.484 YES|
|10|5-4|0.794|0.807 -|0.814 -|
|5|5-4|0.874|0.883 -|0.885 -|
|0|5-4|0.999|0.999 YES|0.999 YES|

## Time and memory a pass
| | switch off | first pass after a saved game is made | every later pass |
|---|---|---|---|
| football, 14 live games, 840 rows | 0.03 s | **2.35 s** | 0.20 s |
| hockey, 14 live games, 112 rows | 0.10 s | **1.71 s** | 0.21 s |

Peak memory of one process: 530.6 MB off, 533.3 to 535.6 MB on (+3 to +5 MB; bar 20). Measured on the Mac; the server is slower and was not measured.
The first pass is over the 1 s bar: each saved game is loaded and solved once (about 0.1 to 0.17 s a game), then kept in
`<draws>/_inplay_start/` because every cron pass is a new process. A note is dropped after as long as a saved game is kept (`store.RETENTION_DAYS`).

## Found on the way
- **The frozen hockey in-game total leaves out the overtime / shootout goal Kalshi counts.** It moves lines 2.5, 4.5, 6.5, never 5.5. Not edited (EXP-NHLINPLAY owns it). Our price includes it.
- The hockey installer only appends missing cron lines; a changed line would be added beside the old one (see TO RUN below).

## Not verified
- No real in-game quote and no box row: nothing ran on the server.
- Nothing about a bet: no fill, price path or live outcome was read.
- Hockey saved games for past seasons were rebuilt from walk-forward numbers with a 20,000 sample, not read from files the box wrote.
- A goalie or quarterback who leaves mid-game stays in the start.

## TO RUN (window; installs, approved by name)
The switch is an environment value on two cron lines, and neither file is this block's. To turn it on: add `PM_GAME_PATH=inplay` to
`deploy/cron.nfl_inplay` and `deploy/cron.nhl_inplay`, then `nfl_inplay_switch_install` (replaces the line) and, for hockey, a replacing install
(`nhl_inplay_install` only appends, which would leave two lines). Then `nfl_inplay_rows_read` / `nhl_inplay_readback`, and one row with `game_decision`.
