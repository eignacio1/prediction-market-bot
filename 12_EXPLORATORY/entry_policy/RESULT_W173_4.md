# W173.4: entry schedule for router-picked trades (EXPLORATORY)

**Last reviewed:** 2026-12-22. Price paid and price moves only; no outcome was read. Challenger only, Kelly 0, no order, no switch,
serving map unchanged. Rules: `SPEC.md` (committed before the pull). Code: `pull.py`, `intents.py`, `score.py`. Numbers: `results.json`,
`intents_scored.csv` (`python3 score.py` reproduces them).

## Answer

Posting a bid at the best price, then taking if unfilled, is cheaper than taking at 6 h. On the judge half, under the **worst** queue
bound, the saving is **+0.50¢ a contract** pooled (90% interval 0.35 to 0.64); under the best bound it is +1.56¢. Taking at 6 h costs
1.96¢ over the mid (price plus fee), so the proven part is about a quarter of the entry cost.

Five of eight sport × family cells have a policy that beats take-at-6h under the worst bound. Three do not.

Not separated: no policy takes at the fallback time without posting first, so part of this saving may be waiting, not posting.

The catch: these policies keep the side chosen at 6 h. Re-run later, the router often says something else (see "Route changes").

## Data

- 906 intents, 527 games, starts 11-06 to 12-22. Target was 1,200; the 2,400-call cap was reached first (2,400 used).
- Dropped: 455 markets where the router said no bet at 6 h, 97 with no quote at 6 h, 12 with a missing quote or truncated prints.
- Arms are not balanced: NBA 159 momentum / 118 fade / 64 ride; NFL 231 ride / 87 fade / 24 momentum; NHL 113 / 63 / 47.
- NHL team total has no router intent (`leaf_map.json` has no entry for it).
- Games split per sport at the median start (NBA 11-25, NFL 11-29, NHL 11-28). Policy chosen on the first half, judged once on the second.

## The schedule

Judge half. Cost = all-in price (price plus fee) over the 6 h mid, in cents, shown best–worst queue bound. Saving is against taking at
6 h, worst bound, 90% game-clustered.

| Sport, family | 6 h | 2 h | 30 min | 10 min | Start | Expected cost | Take at 6 h | Saving, worst [90%] | Saving, best |
|---|---|---|---|---|---|---|---|---|---|
| NBA team total | post bid | rest | take if unfilled | | | 1.14–1.54 | 2.23 | **+0.69** [0.28, 1.08] | +1.10 |
| NBA total | take if spread ≤2¢, else wait | same | same | same | take at last minute if never ≤2¢ | 1.89 | 2.27 | **+0.38** [0.20, 0.58] | +0.38 |
| NBA spread | take | | | | | 2.14 | 2.14 | no winner | |
| NFL team total | post bid | rest | take if unfilled | | | 0.20–1.32 | 1.91 | **+0.59** [0.24, 0.93] | +1.71 |
| NFL total | wait | post bid | rest | take if unfilled | | 0.09–1.35 | 1.84 | **+0.49** [0.18, 0.82] | +1.75 |
| NFL spread | take | | | | | 1.69 | 1.69 | no winner | |
| NHL puck line | post bid | rest | take if unfilled | | | 0.13–1.71 | 2.04 | **+0.33** [0.06, 0.61] | +1.91 |
| NHL total | take | | | | | 1.51 | 1.51 | no winner | |
| NHL team total | no router intent | | | | | | | | |

The three "no winner" cells each had a chosen posting policy that was positive with an interval touching zero: NBA spread +0.51
[-0.07, 1.10], NFL spread +0.19 [-0.07, 0.42], NHL total +0.20 [-0.02, 0.41]. That hypothesis is not supported on this sample; it is not
closed. All five winners also pass Benjamini-Hochberg (q = 0.10) across the eight cells.

Pooled by sport (not part of the eight-cell correction): NBA post at 2 h +0.74 [0.44, 1.04]; NFL post at 2 h +0.47 [0.28, 0.66];
NHL post at 6 h +0.26 [0.08, 0.43].

## All policies, saving against take-at-6h (judge half, cents, best / worst)

| Cell | take 2 h | take last minute | first spread ≤2¢ | post 6 h | post 2 h |
|---|---|---|---|---|---|
| NBA spread | 0.27 | -0.06 | 0.12 | 1.26 / 0.50 | 0.99 / 0.51 |
| NBA team total | 0.25 | 0.34 | 0.44 | 1.10 / 0.69 | 1.11 / 0.84 |
| NBA total | 0.60 | 0.63 | 0.38 | 1.53 / 0.77 | 1.94 / 0.83 |
| NFL spread | 0.17 | 0.12 | 0.00 | 1.83 / 0.29 | 1.77 / 0.19 |
| NFL team total | 0.33 | 0.48 | 0.14 | 1.71 / 0.59 | 1.80 / 0.65 |
| NFL total | -0.01 | -0.03 | 0.02 | 1.80 / 0.44 | 1.75 / 0.49 |
| NHL puck line | 0.04 | -0.07 | 0.00 | 1.91 / 0.33 | 2.27 / 0.11 |
| NHL total | -0.03 | 0.11 | 0.00 | 1.18 / 0.20 | 0.98 / 0.18 |

Where the judge half shows a larger number than the chosen policy (NBA total posting, for one), it was not the first-half pick and is not
claimed. The spread gate does nothing in NFL totals, NFL spreads and NHL: 87–100% of those books are already at 2¢ or less at 6 h.

## Posting: fills and what follows them

| Sport | Fill rate, best / worst (post 6 h) | 5-min markout, best / worst |
|---|---|---|
| NBA | 42% / 19% | +0.21¢ / -0.97¢ |
| NFL | 74% / 21% | +0.42¢ / -0.52¢ |
| NHL | 71% / 19% | +0.40¢ / -0.46¢ |

Post at 2 h is similar. The distance between the bounds is queue position, which this data cannot see. Under the worst bound most posts
do not fill and take later.

## What the wait costs (intents the price later agreed with)

Intents whose held-side mid at the last minute was above the 6 h mid: NBA 43% (average move +2.1¢), NFL 34% (+1.4¢), NHL 31% (+1.2¢).
On these, cents saved (negative = paid more):

| Sport | take last minute | post 6 h, worst: total = drift + spread + fee | post 6 h, best |
|---|---|---|---|
| NBA | -1.80 | -0.91 = -1.40 + 0.40 + 0.09 | +0.19 |
| NFL | -1.22 | -0.73 = -0.94 + 0.18 + 0.04 | +1.07 |
| NHL | -1.14 | -0.66 = -0.78 + 0.09 + 0.02 | +1.47 |

So yes: on the trades the price agreed with, waiting gave up the move, and posting under the worst bound gave up about half to two thirds
of what a straight wait did. The gain comes from the other trades. This split uses what happened after 6 h, so it is a description, not a
rule that could be followed.

**All intents:** drift averages near zero (-0.22 to +0.04¢). The saving of the post-then-take policies is spread (0.15–0.52¢) plus fee (about 0.2¢), under
the worst bound. This agrees with W172.4 that the clock matters through the book, not the price.

## Route changes (same market, router re-run)

| Sport | at 2 h: same / no bet / flipped | at last minute: same / no bet / flipped |
|---|---|---|
| NBA | 83 / 11 / 6% | 30 / 59 / 11% |
| NFL | 75 / 19 / 7% | 43 / 39 / 18% |
| NHL | 87 / 9 / 4% | 37 / 57 / 6% |

The last-minute run uses the near-start band's leaves, so this mixes a changed price with a different tree. An execution layer that
re-routes before taking would not hold many of these intents, and that combination was not scored.

## What the 01-05 look (H-DESK-LATE-1) will and will not add

- **Will:** a forward, frozen test of waiting to 0–2 h against the first routed decision, on NFL team total ride and NBA team total fade
  and ride.
- **Will not:** say anything on posting, queue position, NHL, spreads, game totals or the spread gate.
- On this block's pre-12-23 data (disjoint from the test, a different anchor of exactly 6 h, exploratory), take at last minute saved:
  NFL team total ride +0.25¢ [0.04, 0.47] (83 intents), NBA team total fade +0.65¢ [0.03, 1.25] (31), NBA team total ride -0.18¢
  [-0.74, 0.41] (37). These are far below the about 4¢ W172.4 measured on NBA team totals near 50¢ over more history. Why was not
  checked. The pre-registration is unchanged.

## Method and what was not verified

M3 (cost against the 6 h mid, 5-minute markouts, best and worst queue bounds), M5 (six policies paired on the same intents,
game-clustered bootstrap), M4 (choose on one half, judge once, BH across cells).

- Not execution evidence: replayed prints and candle quotes, no orders (GG-527). Candle quotes carry no size, so taker fills assume
  enough depth, and our own order's effect on the book is ignored.
- Queue position is unknown; only the two bounds are reported.
- Missing control (found in the expert review, after the judge half was read, so not added): take at start-30 min / start-10 min with no
  post. Without it the post saving cannot be split between resting and waiting. Plain waiting to 2 h or the last minute saved 0.21¢
  pooled, against about 0.5¢ for posting; that is indirect, the times differ.
- `leaf_map.json` supplies the intents, right or wrong; its fit dates may overlap these games. The engine probability was not supplied,
  so model-fade leaves became no bet.
- One season, under seven weeks, one look. No forward test of this schedule.
- Fees are the current dated table (`quant/money.py`).

Background: taker orders can pay worse prices while marketable limits fail to fill
([Oxford](https://www.maths.ox.ac.uk/node/72052)); likely fills tend to be followed by worse moves
([arXiv 2502.18625](https://arxiv.org/pdf/2502.18625v2)); adverse selection on Kalshi specifically
([Stanford, 2026](https://law.stanford.edu/2026/04/21/adverse-selection-in-prediction-markets-evidence-from-kalshi/)). A search found no
paired entry-schedule study on prediction markets.

## Next (for the window, nothing changed here)

A DRAFT pre-registration: post-then-take against take-at-6h on the five winning cells, forward, outcome-free, with real demo orders so
queue position is measured rather than bounded, the router re-run before the fallback take, and a take-at-fallback-time control arm.

## Window check at landing (SW-12, 2026-12-23)

The savings were recomputed from `intents_scored.csv` with separate code and match. The missing control (posting against waiting and taking) was
run on the same judge half, worst queue bound, 90% game-clustered (`quant/inference.py` `cluster_bootstrap`): post at 6 h saves 0.28c [0.18, 0.38]
over taking at 2 h and 0.28c [0.16, 0.41] over taking at the last minute; post at 2 h saves 0.29c over each. So resting itself is worth about
0.28c a contract; the rest is waiting. Run after the judge look, so it is a description, not a second test.
