# W187.4: game-line arms move with their own results (written 2026-12-30, before any code)

## Expert sheet
1. **Discipline:** online learning with noisy payoffs; the head of a trading desk's performance group would reject worths that chase a week's luck, and a replay that knows how the season ended.
2. **Terms:** a *cell* is a market type in a time band. A *leaf* is our gap to the market (under, near, over) crossed with the gap to the game's other lines (agree, disagree, unknown). A *lesson* is one night's result for one cell, leaf and arm. A *worth* is what an arm is expected to pay after costs.
3. **Method and rejected:** the 185.5 rule, unchanged: the file's worth as a prior, nights weighted with a half-life, a cap on the weekly move, a running count of losses that switches an arm off, pooling inside the family that moves worths and never switches. Rejected: refitting the choices nightly (retraining, Hard Rule 4); a looser rule for lines so more arms move (chases luck); scoring the change against the committed files (they were fitted on the season being replayed).
4. **Evidence:** 45,546 past line rows (NHL, NBA, NFL), 185.5's replay and planted arm on props, 183.2's line miss of about 5c a leaf. Outcomes are Kalshi settlements; 0 of 2,526 differ from final scores (12-29).
5. **Reference class:** props replay 185.5 (frozen +1.15c, moving +1.87c; planted 2c loser off in a median 22 nights; an honest winner stayed on 94 of 100).
6. **Likely failures:** an answer filled with today's price or ladder (look-ahead); counting a night the file already holds; rows of one game counted as separate games; a 9 spread cell reached through the seal; football "not tested" read as "no worse"; a memory jump on the server.
7. **Have / lack:** have the arms, gaps and payoffs per past row, the nightly job, the reader. Lack: gap answers on server rows logged before PM_ONE_MACHINE, our own price on football rows re-centred on the market, past rows for six football cells.

## The lesson
One row per (slate day, sport, cell, arm, leaf label), value = mean over games of the arm's net after costs, games, se (game-clustered), with a count by price range (`by_price`: under 15.5c, middle, 84.5c and over). The row says its `gap` and `ladder_gap` range through the label.
Answers are the row's own, as of its own time:
- **gap** = our price minus the mid. Our price is the board row's `engine_p` when the saved game was not re-centred on the market; otherwise the same ticker's logged `our_p` at or before the row (within 90 minutes), or the saved game with the same `as_of` and model. Otherwise: unanswered, counted by reason, and the row teaches nothing.
- **ladder_gap** = the other rungs' mids of the same game, period and band, at or before the row and within 90 minutes, through the same function the live reader uses. None available: the leaf is "lines_unknown", which is a real leaf.
- Never today's answer.

## Limits
Unchanged from 185.5: prior weight min(file games, 180); half-life 60 nights; at most 1c a week; off at a running count H = 4.8, on again after 30 nights off at 2H; an arm never picked needs 30 nights of its own and net minus 1.645 se above zero; a night on or before the file's `as_of` never counts.

**One difference for lines, declared here:** a leaf reached with no price of our own (`when` = {}) never carries a bet. It answers NO_BET under PM_ONE_MACHINE, whatever the file or the nights say. Reason: the block; a leaf with no price has no gap to test. It changes three hockey totals leaves, which rest on playoff games.

Out: the 9 sealed spread and puck-line cells (`is_sealed`), parlay rows, the frozen tests and `leaf_map.json`. No model, split or price moves.

## The noise test (before the replay)
Per sport, the per-game noise of a line arm from `line_choices_183/rows.csv.gz`, then 185.5's planted arm with that noise: a file that says +2c, truth -2c from night 100 (nights to off); an honest +2c (share still on). **Bar:** the loser off within 60 nights nine times in ten, the winner on nine times in ten. A miss is reported; H is not tuned to pass.

## The replay
NBA and NHL. Starting worths refitted with `learn.py`'s `Fit` on games before 2026-01-01 only; then night by night, each night priced with worths known before it. Football has 64 nights on file and an arm needs 30 of its own: not replayed. A sport whose history lacks one-minute prices is named and left out.
**Read:** answers changed (row and arm), and what the changed ones paid, per sport, beside the starting worths, with a game-resampled 90% interval. **Bar:** moving pays no worse than starting. Under 20 changed bets in a sport is "not tested", never "no worse".

## Server
The job stays under 250 MB on the board ledger's size. Readers are behind `PM_FRESH_WORTH` (and `PM_ONE_MACHINE`); off is byte-identical.

## Amendments

- **A1 (2026-12-30, after the noise test, before any replay or worth on past nights).** A line cell's unit noise is `UNIT_NOISE` 0.45 a game, not the file's `se * sqrt(games)`. Reason: the line files' `se` is the pooled (shrunk) error of a leaf, not the noise of its games. It implies 0.08 to 0.18 a game where the rows show 0.29 to 0.47 (`noise_as_built.json`), so the off switch read ordinary luck as evidence: an honest +2c arm stayed on in 0% to 13% of seasons (MOMENTUM, which has no file error and already used 0.45: 100%). 0.45 is 185.5's own declared number for "the file has none of its own"; no new constant, H not touched. Player cells unchanged.
