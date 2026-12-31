# W189.3 - in-game cells start from our saved game (SPEC, committed before code, 2026-12-30)

## Expert sheet

Role: head of live trading at a sportsbook. What that person would reject: an in-game price that forgets who is in goal; a lean on a quote older
than the last score; a "our start is better" claim read off one game; a calibration done on the games it is judged on.

**What each cell starts from today, and what our game gives instead**

| cells | today | ours |
|---|---|---|
| football moneyline, spread, team total x ARITH, FLOW, T5 (9) | the pre-game market line (margin, total) | our rating margin (`inputs_stamp.game_rating_margin`, the saved game's own centre), the saved game's total (Kalshi's) |
| football game total x ARITH, FLOW, T5 (3) | market total | **out**: `p_total_gt` takes a total and no margin; nothing of ours is in it |
| hockey moneyline, puck line, total x ARITH, T5 (6) | the pre-game run's two goal rates | the saved game's two rates (`inputs_stamp.rates`), goalie and form shifts included |

COVERS is 15 cells. Only the start changes: the state, the clock and the formula that unfolds the game are the scripts' own, imported.

**The start (calibrate, M1).** One margin / two rates cannot match every line of a simulation.
- Football: the start margin M* is solved so the kickoff in-play winner price equals the saved game's winner price. The variance stays frozen.
- Hockey: (lam_h, lam_a) are solved so the puck-drop in-play price matches the saved game's winner price and its over 5.5 price.
- Reported on 20 games a sport: the first-minute gap against the saved game, by line. Bar: winner 1 cent, other lines 3 cents. A line that misses is
  named, not tuned away.
- Final minute: with no time left the price is the result (checked on 20 games a sport).

**Quote rule (amended after the scripts were read, before any replay).** No lean when quote and state are more than 60 seconds apart, when the
quote is older than the last play (football carries the play's time), or, with no play time (hockey, whose script fetches the quote before the
state), when the quote is older than the state and the previous pass's score differs or is unknown. Our price is still logged.

**Hockey totals.** Ours counts the goal Kalshi adds for overtime or a shootout; the frozen price is regulation goals only. They differ only
where a tied regulation total sits just under the line (2.5, 4.5, 6.5), never at 5.5.

**Look-ahead.** The saved game is made before the game; the part refuses one whose `as_of` is after the row's time minus the game clock. Past
games use walk-forward numbers only (football `nfl_rating_180/judge_games.csv`; hockey `nhl_who_plays/yardstick.csv.gz`, coefficients from the
other seasons). No 2026-27 live row and no frozen test's outcome is read.

**Failure modes checked:** wrong side (home/away, team codes); market price used twice (football total is Kalshi's and said so); a stale saved
game (row says its `as_of`); one reused T5 / FLOW decision from the ARITH row; a pass slowed by loading the draws each row (one load a game a
pass, timed).

**Known blind spots, said not fixed:** a goalie pulled hurt mid-game or a quarterback who leaves stays in the start; the saved game is a
simulation; football's curve is normal and misses key numbers; hockey's is Poisson and the saved game is not.

## Judge (M10), a report and not a verdict on a bet

100 past games a sport, five checkpoints (football: kickoff, end Q1, half, end Q3, 5:00 left; hockey: puck drop, end P1, end P2, 10:00 left, 2:00
left). Log loss of the winner, and of the spread and total at the closing line, from our start against from the market-line start (football
`close_margin` / `close_total`; hockey the sportsbook close in `archive_nhl_xg/priced_games_2025_26.csv.gz`, inverted to two rates). Difference
with a 90% interval, whole games resampled. Seasons: 2025 (football), 2025-26 (hockey), read once after the code is fixed. The 20-game start
check uses 2024 (football) and 2024-25 (hockey), so nothing is calibrated on the judged games.

## Row

One new field, `game_decision`, only with `PM_GAME_PATH` naming `inplay` (or `on`). `pick` = NO_BET (no cell has earned an arm here), `lean`
from `game_path.lean` with the live fee, `orders` "off". FLOW football = ARITH; hockey FLOW cells are not built and are not covered. Cut order
if time runs short: team totals, named.
