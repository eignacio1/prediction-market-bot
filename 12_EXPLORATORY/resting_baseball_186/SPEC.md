# W186.4: the resting arm on a season of baseball props, and on this September and October's football (S-22, S-19, S-12)

Written 2026-12-29, before any code, pull or score of this block. Changes after a look are dated amendments at the bottom.
Seen before writing: field names and date range of seven listing calls (limit 3). Two 2026-11-22 NFL rows came back with their
settlement values; that date is outside the test and nothing from it is used.

## Expert sheet

- **Discipline:** head of cross-market execution at a trading firm. Rejects: a rule tuned until baseball passes; a "confirmation" that mixes the games that suggested the idea with new ones.
- **Terms:** worth per order = result of every order sent, unfilled 0. Worst place = filled only when a print trades through our price. Short = too few games to show +2c.
- **Method:** 184.3's rule unchanged on new kinds and new games, replay over one-minute quotes and prints, game-clustered error, Holm (M3, M4, M9, M10). Rejected: refitting offer or lead per kind; a fill-probability model (no depth or queue data).
- **Evidence:** 90% lower bound above zero after Holm and both date halves above zero. **Reference class:** 184.3 (NBA unders +2.0c to +2.5c), 175.4 (scorer bids -0.5c), 185.3 (no new kind passed).
- **Likely failures here:** a bid on a man who does not play (lineup comes 2-4 h before); thin morning books leaving too few quoted games; wrong strike numbering (GG-2199) or a name matched to the wrong player.
- **Have:** public one-minute bid/ask/low/high/volume, settlements, MLB stats service, nflverse. **Lack:** depth, queue, direction. **Proxy:** a trade strictly through our price.
- **Web check (one search, summaries only read):** [Bartlett and O'Hara, adverse selection on Kalshi](https://law.stanford.edu/2026/04/21/adverse-selection-in-prediction-markets-evidence-from-kalshi/): sports sits mid-pack; makers earn despite it. No sports-prop fill study found, no rule to adopt.

## The declared test (the only one judged)

- **Rule:** 184.3 exactly. Offer = own best bid + 1c, only when the spread is 2c or more (`resting.limit_price("inside1", ...)`).
  Placed at the last quote at or before start - 240 min, left until start - 30 min. Filled = a later candle trades strictly through.
  Unfilled = 0. Fee: `fee_rate(series, price, "maker", at=game day)`. YES rests at its bid; NO rests at 1 - YES ask.
- **Baseball:** `KXMLBHIT`, `KXMLBHR`, `KXMLBTB`, `KXMLBKS`, `KXMLBHRR`, 2026 games through 2026-10-31. Both sides: **ten tests, one Holm.**
- **Football:** `KXNFLREC` **under** and `KXNFLPASSYDS` **over**, games 2026-09-01 to 2026-10-31 only: **two one-sided tests, their own Holm.**
  Their other sides are computed and written as not judged.
- **Judged once:** per order sent. Six contiguous date blocks; halves = blocks 1-3 and 4-6. Pass = one-sided 90% game-clustered lower
  bound above zero after Holm (alpha .10) and both halves above zero. Verdict: pass / fail (games enough for +2c, did not) / short.

## The sample (fixed before any price)

- Seed 20261229. A listed market is used only if its game started before 2026-11-01; later rows are dropped from the listing before it is saved.
- **Baseball games:** every listed 2026 game matched to the MLB schedule, in a seeded shuffled order; the pull walks that order and stops at the call
  budget. **Players:** per batter kind, **at most 4** (inside the block's 5) drawn by seed from those listed with 3+ earlier 2026 games with a
  plate appearance. **Strikeouts:** every listed pitcher with 3+ earlier 2026 starts, at most 2. Playing that night is **not** a condition.
- **Strike:** `floor_strike` whose strike + .5 is nearest the player's mean over earlier games only; a tie takes the lower.
- **Football:** every listed player of the game with the history. Weeks 1-3: strike from the player's 2025 games. Week 4 on: earlier 2026 games
  (3+). Weeks 1-3 and 4+ are also shown apart. Every game is used.
- **Calls:** at most 20,000 in all (listings included), 4 a second, a 429 waits and asks again. Football first, then baseball.
- **If time runs short:** `KXMLBHRR` is cut first, then `KXMLBTB`; a cut kind is named and leaves the Holm count.

## Checks before the score

1. **Settlement:** 200 drawn markets a sport: box stat > `floor_strike` against Kalshi's settlement. Differences are listed and explained before scoring.
2. **Power:** from quoted games (two-sided at 240 minutes), not listed ones, written in a dated amendment before `score.py` runs.

## Reported beside the verdict, never judged

At the ask (taker fee) at 240 minutes; both halves; before and after 2026-08-07 (baseball's fee change); price ranges; how many bets were on a
player with no plate appearance (or pitcher who did not start), how they settled and how many filled; how often YES pays against the middle
price, by kind. Pooled with 2025-26 football only after the new games are judged.

## Overlaps, named

`who_pays/pull.py` sampled `KXMLBHIT` prints from September 2026 for another question. W109.4 scored a small NFL sample at the ask.
`scorer_rest/` rested YES bids on scorers (no overlap of kind). 185.3's football used 2025-26 games only.
