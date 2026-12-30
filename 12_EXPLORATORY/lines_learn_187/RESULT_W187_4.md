# W187.4: game-line arms move with their own results (2026-12-30)

**24 game-line cells can now learn each morning, the same way the 23 player cells do. The past-season replay cannot say whether that helps: too few bets changed. One of the two noise bars fails.** Shadow only; OFF behind `PM_FRESH_WORTH`; no order, no install, $0.

## What was joined
- `results_back.py` writes line cells into the same nightly file, each row answered as of its own time (our price, gap to the game's other lines). Nothing is filled with today's answer.
- `line_answers.live` reads today's worth when `PM_FRESH_WORTH` is on; the row says the frozen worth, today's worth and the nights behind it.
- Out: the 9 spread and puck-line cells (sealed), parlay rows, frozen tests, `leaf_map.json`.

## Two changes to flag
1. **A1 (in SPEC, made after the noise test and before the replay).** A line file's `se` is the pooled error of a leaf, not the noise of its games (0.08 to 0.18 a game implied, 0.29 to 0.47 in the rows). As built, an honest +2c line arm stayed on in 0% to 13% of seasons. Line cells now use the 0.45 a game that 185.5 declared for a file with no error of its own.
2. **A leaf with no price of our own never bets, with the switch off too.** It changes three hockey totals leaves (playoff rows). With the switch off, nothing else differs.

## Noise (`noise.json`; as first built: `noise_as_built.json`)
100 seasons per sport and arm; a file that says +2c.

| Planted arm | Result across sport and arm | Bar | |
|---|---|---|---|
| Honest +2c winner still on at night 170 | 100% | 90% | passes |
| 2c loser **switched off** within 60 nights | 0% to 2% (median: never) | 90% | **fails** |
| 2c loser **no longer bet** within 60 nights (off, or worth at or below 0) | 53% to 69%, median 26 to 57 nights | (not a bar) | |
| Honest +2c winner never stopped being bet | 24% to 46% | (not a bar) | |
| Arm with no pick, truth -2c, ever bet | 0% to 3% | (not a bar) | |
| Arm with no pick, truth +2c, ever bet | 4% to 29% | (not a bar) | |

In words: with 0.3 to 0.5 of noise a game, the off switch almost never fires on a 2c leak in 60 nights. What protects a line cell is the worth itself falling to zero, and that works a little over half the time in 60 nights. H was not tuned. Props saw a median of 22 nights; lines do not.

## Replay (`replay.py`, `replay.json`, `changed.csv.gz`)
Starting worths refitted on games before 2026-01-01 only, then night by night. Sharing across cells was kept on those games for hockey only. Football not replayed (64 nights on file; an arm needs 30 of its own).

| Sport | Rows | Games | Nights | Starting bets | Moving bets | Changed answers | Paid on changed | 90% interval | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| NBA | 7,366 | 809 | 138 | 0 | 0 | 0 | $0.00 | 0 to 0 | not tested |
| NHL | 10,368 | 763 | 130 | 0 | 12 | 1 | -$0.82 (-6.8c a bet) | -$3.21 to +$1.75 | not tested |

- The one answer: hockey winner, T1, our price under the market and agreeing with the other lines: no bet to FADE, April 4 to 9. It was withdrawn before the season ended. All 12 bets were priced 15c to 84c.
- Under 20 changed bets in a sport is "not tested", never "no worse". The bar is neither passed nor failed.
- The auditor's rough run expected about 2 NBA and 4 NHL arms to earn their way on; this found 0 and 1.
- **As built, before A1** (shown beside, never judged): NBA 10 changed bets, +$0.40 (2 answers); NHL 184, +$11.86 (5 answers, 90% -$2.55 to +$27.27), which the rule would call "no worse". The same understated error that switches arms off on luck also lets them on easily, so those extra bets passed a bar set several times too low. A1 was committed before any replay ran.

## Three by hand (`hand.py`)
All three: hockey winner, T1, leaf under/agree. The file (games before 01-01) had FADE at -1.67c on 78 games, so no bet.

| Game | Nights, games seen | Plain mean | By hand: worth - 1.645 err | Code worth | Bet | Paid |
|---|---|---|---|---|---|---|
| BOS at TB, 04-04 | 60, 131 | +12.7c | +0.98c, above 0 | +5.9c | NO at 0.39 | -$0.41 |
| STL at COL, 04-05 | 61, 135 | +12.5c | +0.98c | +6.2c | NO at 0.34 | +$0.64 |
| CAR at CHI, 04-09 | 64, 139 | +12.4c | +0.91c | +6.0c | YES at 0.33 | -$0.35 |

Hand and code agree on the answer. Worths differ by up to 0.7c: the hand figure leaves out neighbour pooling and the 1c-a-week limit. Payoffs match the table to 0.01c.

**One real row, before and after:** BOS at TB on 04-04, before: no bet; after: FADE. Choices changed in the replay: 1.

## Server
- Memory, made-up ledger on a Mac: 30,272 rows peak 38.7 MB (from 15.5); 120,384 rows 44.3 MB. The real job peaked at 116.7 MB on 29,784 rows on 12-30, so about 145 MB is expected. An estimate, not a measurement; the limit is 250.
- The job now writes `line_rows_unanswered` (count by sport and reason) into `runs.jsonl`.

## Not verified
- **How many server rows can be answered.** No server ledger was read. Rows logged without `PM_ONE_MACHINE` carry no answer; football rows re-centred on the market are answerable only from a logged price. `PM_ONE_MACHINE` is not in the committed switch files; whether it is on at the server was not checked.
- Six football cells have no past rows.
- The momentum arm on a live row follows any price move; the past table needed at least the flat band. Lessons and starting worths differ there.
- Player cells still read their files' own `se` (median about 0.22 a game). Not checked against their rows; unchanged here.
- Peak memory on the server.

## Method and failure modes checked
M4, M5, M10. Look-ahead (answers as of the row; starting worths refitted before the cut); double counting (nights at or before `as_of`); rows of one game counted as games (game means); seal (spread cells excluded by name and by `is_sealed`); off is unchanged except the no-price leaf; memory.

travelled: down to every non-sealed game-line row in four sports; across by the family pooling the player cells use; back up into the same nightly file.

LIBRARY: a pooled or shrunk standard error is not a per-observation noise; check se times root n against the rows before feeding it to a sequential test.
