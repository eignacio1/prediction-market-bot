# The conviction board (EL-01)

> Operator, 2026-12-23 14:27 PT: "this needs to just be a tool that we use as another measuring method for refinement. We could use it on the basis of routing -- it could be for larger tickets (obviously scored with kelly and risk etc etc once running at optimum)." 14:43 PT: "let's get this built so we have a better sense of our betting matrices."

**What it is.** A read-only measuring tool: every night it lines up our best bet from each game, ranks them by how wrong we think the price is, keeps ten, and scores the rank against what happened. It prices, routes, sizes and orders nothing.
Core `src/prediction_market_bot/research_desk/conviction.py`; run `scripts/conviction_board.py --history` or, on the box, key `conviction_board_read`. Tests `tests/test_conviction_board.py`.

**What it answers.** Do the top picks beat the lower ones · do the ten beat betting everything · how much of our gap comes true, by market · the matrix, market by price.

**Two rankings.** *Raw*: the engine's own gap. *Marked down*: the gap times the share of past gaps in that market that came true, learned from earlier nights only (half weight at 100 games). With no record, nothing is trusted.

## First read: the history in the repo (`HISTORY_2026.md`), EXPLORATORY

5,002 contracts, 1,428 games: MLB 2026 game lines 6 h out, NBA winners February to April 2026 (an older engine, W109.1). At the ask, fee paid, no fills.

1. **Our conviction carries no information yet.** The top three a night said +12.6c and made -1.3c [-4.5, +2.0]; ranks four to ten said +5.8c and made -4.9c [-7.9, -2.0]. Top three minus the rest: +3.3c with a standard error of 2.6c, not shown.
2. **Ten a night did not beat betting everything:** -3.3c [-5.5, -1.1] against -2.0c [-4.0, -0.1].
3. **No market has a track record.** The share of our gap that came true spans zero in all five. Marked down by it, the board is empty on 153 of 210 nights.
4. **The NBA engine is too timid, and that is where its "conviction" comes from.** Where the market says the home side is 12%, we said 28% and it won 5%; at 89% we said 78% and it won 90%. So the biggest gaps are nearly all underdogs: 49 bets under 10c, none won. **Checked 12-23, see below: this is a February-to-April effect, not all season.**

**So what.** The size of our gap is not conviction; it mostly measures where the engine is wrong. The board should rank on reasons that agree (who is out, role, matchup, line move) and on engines whose spread is right. 176.4 puts the first of those on the row.

**Limits.** Two sports, one decision time, one old NBA engine. Game lines, no props. Not a forward test. The MLB player-hits file was left out: its "our probability" column is the market's mid on every row.

## Second read: logged bets on the box (12-23 20:49 PT, `BOX_TASKS/results/20261224T044854Z_conviction_board_read.md`)

27,867 contracts, 547 games, 41 nights; 131,819 rows held back because a frozen test could own them. At the ask, fee paid, no fills. An earlier run the same evening (`20261224T043618Z`) is void: it had cut the game label to its month.

1. **Same answer.** Top three said +19.3c, made -3.0c [-10.1, +4.1]; ranks four to ten -2.9c [-7.8, +1.9]; the rest -1.7c [-7.3, +3.9]. Everything -4.6c [-6.8, -2.4].
2. **Bigger gap, no better:** 10c and up made -4.1c [-9.5, +1.4]; 2-5c made 0.0c [-6.8, +6.7]. Neither is distinguishable from the other.
3. **Every row here was priced by the first thin models** (`nba_pregame_v1`, `nfl_pregame_v1`, `nhl_pregame_v1`, `mlb_game_pregame_v1`): team records, no player. The deep engines write to other ledgers and are not in this table.
4. NHL's track-record share (+1.02, +0.51) is NOT evidence: at 50-75c the "market" was 59% and it happened 74%, yet buying at the ask lost. Likely wide early quotes, where the mid is not a price; not verified.

## Is today's NBA engine (v3) too timid?

`nba_engine_v3/season_check/timid.py`: saved v3 winner prices, 2,271 games over two seasons. Slope 1 = right, above 1 = too timid, below 1 = too bold (one standard error).

| Games of the season | 2024-25 | 2025-26 |
|---|---|---|
| first 400 | 0.80 ± 0.13 | 1.10 ± 0.16 |
| 400 to 800 | 1.01 ± 0.15 | 0.80 ± 0.14 |
| after 800 (about mid-February) | 1.31 ± 0.16 | 1.56 ± 0.17 |

Not timid now; timid from about mid-February, both years. The market was timid late in 2025-26 too (1.36 ± 0.14 on 397 games). Why is not established; late-season resting and tanking is a guess.

**Found on the way (GG-2172):** the live v3 engine's rotations are each team's last ten games of 2025-26.
