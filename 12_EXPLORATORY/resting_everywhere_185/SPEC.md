# W185.3: does waiting pay in football props, hockey props, and NBA totals and team totals (S-22, S-19)

Written 2026-12-28, before any code, pull or score of this block. Changes after a look are dated amendments at the bottom.

## Expert sheet

- **Discipline:** head of cross-market execution at a trading firm. Rejects: a rule re-tuned per sport until one passes; a sport called dead
  on a sample that could not have shown it alive; a fill counted on a touch.
- **Method:** 184.3's rule carried unchanged to new kinds (an out-of-sample transfer test: nothing is chosen on the data judged), replay
  over one-minute quotes and prints, game-clustered error, Holm over every kind and side of all sports together (M3, M4, M10).
  Rejected: refitting offer or lead per sport; a fill-probability model (no depth or queue data).
- **Evidence:** 90% lower bound of worth per order at worst place above zero after Holm, and both date halves positive.
  **Reference class:** 184.3 (NBA props unders +2.0c to +2.5c), 175.4 and 176.5 (scorer YES bids, about -0.5c a fill).
- **Likely failures here:** wrong strike or settlement numbering (GG-2199; hockey unread); too few football games; a series dropped on a
  429 (GG-2208); a maker fee missed on KXNFLANYTD and KXNBATOTAL.
- **Have:** public one-minute bid/ask/low/high/volume, settlements, box scores. **Lack:** depth, queue, direction. **Proxy:** a trade
  strictly through our price.
- **Web check (one search):** [Bürgi, Deng, Whelan, Makers and Takers (Kalshi)](https://www.ucd.ie/economics/t4media/WP2025_19.pdf):
  takers lose more than makers, most on longshots. Supports resting; gives no sports split and no rule to adopt.

## The declared test (the only one judged)

- **Rule:** 184.3 exactly. Offer = own best bid + 1c, only when the spread is 2c or more (`resting.limit_price("inside1", ...)`).
  Placed at the last quote at or before start - 240 min, left until start - 30 min. Filled = a later candle trades strictly through
  (`resting.first_fill`, worst place). An unfilled order is 0. Fee: `fee_rate(series, price, "maker", at=game day)`.
- **Sides:** YES rests at its bid; NO rests at 1 - YES ask. One row a kind and side.
- **Kinds (10):** NFL receiving, rushing, passing yards, receptions, anytime touchdown; NHL points, goals, assists; NBA game total,
  team total. A series that does not exist or has no quotes is named and dropped before scoring.
- **Judged once:** per order sent. Six contiguous date blocks; halves = blocks 1-3 and 4-6. Pass = one-sided 90% game-clustered lower
  bound above zero, Holm over every kind x side scored (up to 20), and both halves above zero.
- **Verdict words:** `pass`; `fail` (did not pass, and the sample had 80% power for +2c at its own clustered error); `short` (did not
  pass and could not have shown +2c: the games needed are printed). NBA team totals and totals are separate kinds.
- **Beside, never judged:** the same side at the ask at the same minute (taker fee); touch fills; 100-contract variant; price ranges.
- Any other setting run is listed in the result and is not judged.

## Which strike (earlier games only, as `nba_props_tree_182/pull.py`)

- **Player:** strike nearest the player's mean of that stat over earlier games this season, 3 games or more (ties: the lower strike).
  Anytime touchdown: the 1+ market.
- **NBA team total:** strike nearest the team's mean points in its earlier games, 3 or more. **Game total:** strike nearest the average of
  the two teams' mean game totals in their earlier games. One market per team, one per game.

## Sample, fixed before any score

- Season 2025-26 only. Nothing from 2026-11-01 on. Call budget about 25,000 at 4 a second (at most), 429 = wait and ask again.
- NBA totals and NFL: every game the series lists.
- NHL is far over the budget at every player: a random sample of regular-season and playoff games (`random.Random(20261228)` over the
  sorted game ids), and in each game 6 eligible players per series drawn with the same generator. This takes more games with fewer
  contracts (M4, W133), which the block's "sample of games" allows for and which gives the smaller error. Games = what the remaining
  budget allows, taken in the shuffled order, so stopping early is still a random sample.
- Raw saved per game, so a stopped pull resumes. Raw lives in the main checkout's `exp_output/RESTING_EVERYWHERE_185/raw` (not in git).

## Settlement check, before scoring

200 markets a sport drawn with the same seed: box score stat against strike, compared with Kalshi's settlement. Any mismatch is explained
before anything is scored.

## Amendment 2026-12-28, before any score

- Player-name aliases are listed in `pull.py` (NAMES). Markets with no strike (anytime goal and touchdown) are read as over 0.5.
  Defense and "no touchdown" markets have no player and are left out.

## State at stop (2026-12-28, usage limit)

- Pull running; resume with: `python -u pull.py --raw <main>/exp_output/RESTING_EVERYWHERE_185/raw --stores <main>/exp_output
  --nba <w167-4 worktree>/exp_output/NBA_EVENTS/raw` (skips games already saved).
- Then: `check.py` (not yet run), then `score.py <raw>` once (not yet run). Then lesson rows in `lessons/resting_other.jsonl`,
  `RESULT_W185_3.md`, power by kind stated before scoring, prepush, one push, PR, handoff.
- No score, settlement check or candle has been looked at.

## Power by kind, stated before any score (2026-12-29)

Pull done: 24,992 markets. Expected error scaled from 184.3's points (0.68c on 977 games) by games; effect seen at 80% power, one-sided 10%,
before Holm (so optimistic):

| Kind | Games | Markets | Expected error | Effect it can show |
|---|---|---|---|---|
| NBA team total / game total | 529 / 1,272 | 1,054 / 1,272 | 0.9c / 0.6c | 2.0c / 1.3c |
| NFL anytime TD | 236 | 3,597 | 1.4c | 2.9c |
| NFL pass / receptions / rec yds / rush yds | 202 / 161 / 204 / 199 | 375 / 1,575 / 2,002 / 883 | 1.5-1.7c | 3.2-3.6c |
| NHL assists / goals / points | 792 / 807 / 788 | 4,707 / 4,841 / 4,686 | 0.75c | 1.6c |

So football can only show a large effect; a football kind that does not pass is expected to read `short`.
