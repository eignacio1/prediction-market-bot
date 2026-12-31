# W188.1: the old price against the new one, both with late news, one score each morning

**Last reviewed:** 2026-12-30. Shadow only. No order, no server, no install, Kelly 0, $0.
**Verdict: the race is built and replays two saved nights the same way twice. Nothing has raced on the server.** The second price is still off, so
no sport has a result and no decision the server takes has changed. Under COMMON_RULES 6 the block is **not finished** until the second price is on.

## What was built
- `scripts/price_race.py`: one line a game a night (old, new, Kalshi), one line a sport running, and a page (`exp_output/PRICE_RACE/latest.md`).
  Called by the morning results job (`scripts/results_back.py`). A night with no second price says so.
- Run and lead are two switches. `PM_BOARD_SECOND_PRICE` runs the second price and changes no choice. `PM_BOARD_SECOND_LEADS` (new, default OFF) names the sports whose cells read it. Tested.
- Late news moves both: the NBA and hockey late passes redo the second price after the first, from the same news, in their own capped step (`run_board_engines.late_second`).

## The promotion rule (`SPEC.md`)
Two looks only, 95% whole-game bootstrap. **Closer** (leads): the chance miss interval wholly below zero and the game-number miss not wholly above. **Further** (old stays): either wholly above zero.

| sport | looks at | first night it can speak |
|---|---|---|
| NBA | 75 and 150 games | about the 10th game night after the second price is on |
| NHL | 75 and 150 games | about the 10th game night after the second price is on |
| NFL | 48 and 96 games | 2027, about week 4 |

## Replay (saved nights, this Mac)
Both runs of the whole chain gave identical files (`REPLAY.json`). Miss = squared error in chance x100, lower is closer.

| sport, night | games | paired markets | unpaired | old | new | on Kalshi-priced markets: old / new / Kalshi | game number old / new |
|---|---|---|---|---|---|---|---|
| NBA 12-28 | 4 | 1,215 | 209 (no first price) | 17.75 | 17.56 | 308: 17.42 / 18.02 / 17.83 | 24.95 / 25.64 |
| NHL 12-19 and 12-28 | 16 | 336 | 1,472 (no first price) | 14.93 | 14.84 | 336: 14.93 / 14.84 / 14.79 | 3.49 / 3.47 |
| NFL | 0 | 0 | 0 | no second price | | | |

- **Both sports read "too early"** (4 of 75, 16 of 75). Nothing below is a verdict.
- On the NBA's Kalshi-priced markets (game lines) the new price was further on this night. The overall gain is in markets Kalshi did not price here (player props, whose quotes are not read).
- "No first price" is mostly NHL goals, assists and points and NBA blocks and steals: the second price has them and the first does not. They are counted, not scored.
- Left out, sealed: 160 spread and puck-line contracts. Combos: 0. Games priced on one side only: none.

**Size.** Per-game spread of the difference: NBA 0.774 (4 games), so a look at 75 games finds 0.25 (x100 units) 4 times in 5, 0.18 at 150. NHL 0.242 (16 games): 0.078 and 0.055.
These rest on very few games. Game number: NBA 0.83 and 0.59 points, NHL 0.015 and 0.011 goals.

**20 rows by hand** (random, seed 1881): all 20 match. Each price against its own ledger row, the result against the box score or final score (and Kalshi's settlement where one exists), Kalshi's number against the quote.

## Late news moved both prices
- **Hockey, Edmonton at Washington, 12-28**, goalie named, 15:00Z to 18:21Z. Washington to win: old .567 to .599, new .567 to .601. Over 6.5: old .469 to .482, new .476 to .491.
- That game: old price moved on 25 of 25 markets it prices (mean 1.5c, max 3.25c), new on 122 of 122 (mean 0.8c, max 3.95c). Arm unchanged (no bet). The model arm's side differs on 30 markets (old rows) and 25 (new rows) of 123 between the two times; 69 quotes also moved, so this is not the goalie alone.
- **Basketball:** the replayed night had no injury report offline, so its late pass priced nothing (`cannot_price`, both prices). Both moving on one report is proven by test only (`test_basketball_one_report_moves_both_prices`).

## Peak memory, this Mac (not the server)
| step | old | new |
|---|---|---|
| NHL late price / late rows | 86 / 138 MB | 173 / 152 MB |
| NHL morning draws / rows | 122 / 138 MB | 176 / 150 MB |
| NBA morning draws / rows | 173 / 141 MB | 209 / 141 MB |

The race itself: 51 MB. **The NBA late second re-price was not measured** (no report, nothing priced). The late second step uses the morning step's memory floor and cap, so the first price is written before it starts.

## Choices if a sport's new price led (same rows, same quote minute)
NBA 1,347 markets: price differs on 1,341, arm on 0, model side on 98. NHL 400: price on 400, arm on 0, model side on 126. **As shipped: 0.**

## TO RUN
`price_race_dryrun_read`, then `price_race_read`. Both need the second price on and one night scored. The race runs by itself after merge and deploy (the results job is already installed).

## Method, failure modes, other versions
M9/M10 (paired proper score, whole games). Checked: one side with later news (both late passes; `second_stale` 0), football racing the market against itself (nothing from the second ledger to race; the reader prefers `BOARD_OWN_CENTRE`), a winner on ten games (two fixed looks, averaged by game), a sealed result read by the scorer (excluded and counted).
Other versions tried: the first page printed Kalshi over a different market set from old and new. It now compares all three on the Kalshi-priced markets. Display only: the judged measure did not change.

## Found outside this block (not fixed)
- The morning settle reads NBA player props from 2026-11-01 from Kalshi (`board_ledger_settle`), against the seal.
- A board draws build fails outright if an injury report fetch succeeds where `pypdf` is missing (the Mac venv).
- Fails on main already: `test_turned_on_the_chain_has_one_runner_and_two_revivals`; two switches without an evidence path (`PM_NHL_LATE_REPRICE`, `PM_RESTING_ARM`).

## Not verified
- Nothing on the server. No night scored there. Football: no paired game, and which file holds its new margin is read from the code, not from a row.
- Replay was offline: no injury report in the NBA night, team-game files stale through 12-20, settlement calls capped and looped.
- A look already taken is kept; if more markets settle later the stored game line is not replaced.
