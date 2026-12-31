# W188.2: waiting for our price on unders. Two questions, judged once, on games this rule has never been scored on (S-22, S-12, S-19)

Written 2026-12-30, before any code, listing, quote or settlement of this block. Changes after this are dated amendments at the bottom.
Seen before writing: the results of 185.3 and 186.4 (below); one metadata call to Kalshi's `historical/cutoff`, which gave
`market_settled_ts` 2026-11-25. No market of this test was read.

Ideas came from: baseball total bases unders +3.69c and home runs +2.71c (186.4); football receptions unders +2.08c, yards +1.1c to
+1.4c (185.3, 2025-26). Bet test, without our price: does a resting NO on the under earn money per order sent?

## Expert sheet

- **Discipline:** head of cross-market execution at a trading firm. Rejects: a "confirmation" that mixes in the games that gave the idea; a third question added after the first two are read; a rule changed per kind.
- **Terms:** worth per order = result of every order sent, unfilled 0. Worst place = filled only when a print trades through our price. One number a game = the average of a game's orders. Short = too few games to show +2c.
- **Method:** M3 (judge: one sealed look), M4 (cost: fee and fill; legs of one game are dependent), M9 (calibration of the fill: worst place), M10 (diagnose: halves, kinds, price ranges, beside only). 184.3's rule unchanged, replay over one-minute quotes and prints, game-clustered error, Holm over two. Rejected: refitting offer or lead; a fill-probability model (no depth or queue data); judging each kind (that was 186.4's ten).
- **Evidence:** 90% one-sided lower bound above zero after Holm, and both date halves above zero. **Reference class:** 184.3 (NBA unders +2.0c to +2.5c), 186.4 (ten baseball tests, none passed), 185.3 (no new kind passed).
- **Likely failures here:** 186.4's gains were the best two of ten and will shrink; a bid on a man who does not play; thin morning books leaving few games with an order; wrong strike numbering (GG-2199) or a name matched to the wrong player; a 404 read as "no trades".
- **Have:** public one-minute bid/ask/low/high/volume, settlements, MLB stats service, nflverse. **Lack:** depth, queue, direction of prints. **Proxy:** a trade strictly through our price.
- **Web check (one search, summaries only):** [Bartlett and O'Hara](https://law.stanford.edu/2026/04/21/adverse-selection-in-prediction-markets-evidence-from-kalshi/): makers earn where takers overbet YES. [Bürgi, Deng and Whelan](https://www2.gwu.edu/~forcpgm/2026-001.pdf): makers earn more than takers, with a longshot bias in both. Neither studies sports props; no rule to adopt.

## Seals: frozen tests that touch these series

| test | what it owns | what leaves this sample |
|---|---|---|
| H-DEPTH-PAM-6 and THIN-MARKET (frozen) | `KXNFLPASSYDS` | the series: not pulled |
| H-PROPS-SHAPE-1 (frozen) | demo fills of receptions and yards rungs | nothing: it has no fill, and no fill of ours is read |
| H-REST-MLB-1, H-REST-NFL-1 (186.4, judged) | the games they scored | baseball's first 1,043 games of the seeded order; football receptions 09-01 to 10-31 |
| 185.1 (NBA forward) | NBA prop paths from 2026-11-01 | nothing NBA is read at all |
| EXP-NFLCOMBO-002 (frozen) | same-game combo markets | nothing: single markets only |

Drafts, not frozen, named: H-PROPS-NFL-ARM-1, H-NFL-PROPS-FAST-1, EXP-MLBCH27's forward draft. W171.4 scored some of these football
games at the ask with another rule; they stay in.

## The two judged questions

- **Rule:** 184.3 exactly. Offer = own best bid + 1c, only when the spread is 2c or more (`resting.limit_price("inside1", ...)`).
  NO rests at 1 - YES ask + 1c. Placed at the last quote at or before start - 240 min, left until start - 30 min. Filled = a later candle
  trades strictly through. Unfilled = 0. Fee: `fee_rate(series, price, "maker", at=game day)`.
- **Q1, baseball:** unders of `KXMLBTB` and `KXMLBHR`.
- **Q2, football:** unders of `KXNFLREC` (games 2026-11-01 to 12-28), `KXNFLRECYDS` and `KXNFLRSHYDS` (games 2026-09-01 to 12-28).
- **One average a game:** a game's number is the mean net over all its under orders in the question's kinds. The question's worth is the mean
  of those over games with an order, one weight a game. Error clustered by game.
- **Judged once:** Holm over the two one-sided p-values (alpha .10). Pass = Holm rejects, the 90% one-sided game-bootstrap lower bound is
  above zero, and both date halves are above zero. Halves are cut **inside each kind** (its games by date into six contiguous blocks,
  1-3 and 4-6), then averaged one number a game within each half. Verdict: pass / fail (games enough to show +2c, did not) / short.
- Nothing is pooled with any older game. No third question.

## The sample (fixed before any price)

- **Baseball:** 186.4's own draw, rebuilt: seed 20261229, same listing of all five batter and pitcher series, same order, same player draw.
  **Gate:** the rebuild must match 2,447 games and give 1,027 total-bases and 1,026 home-run sample rows on the first 1,043 games. If not,
  baseball stops and Q1 is reported as not run. The games after the first 1,043 are used, in that order, at most 4 players a kind.
  Their list is committed before any quote of them is pulled.
- **Football:** every listed player of the game with 3+ earlier games (weeks 1-3: 2025 games; week 4 on: earlier 2026 games, same team).
  Strike: `floor_strike` whose strike + .5 is nearest the earlier mean; a tie takes the lower. Playing that night is not a condition.
- **Routes:** a market settled before 2026-11-25 is read from `historical/`, after it from the live route. A 404 is a counted miss, never "no trades".
- **Calls:** at most 20,000 in all, listings included, 4 a second, a 429 waits. Football first, then baseball in seeded order.
- **If time or calls run short:** home runs' share of baseball is cut last game first, and the cut is stated.

## Checks before the score

1. 200 drawn markets a sport: box stat > `floor_strike` against Kalshi's settlement. Differences explained before scoring.
2. Names and strikes: unmatched names counted; strikes from `floor_strike` only.
3. **Power**, restated from games with an order in a dated amendment before the score. The auditor's figures to check against: the test can
   show about +2.1c to +3.3c (baseball) and +1.7c to +3.7c (football).

## Beside the verdict, never judged

Each kind alone; the overs; at the ask (taker fee) at 240 minutes; players who did not play; price ranges.

## Decisions counted

One past slate a sport, fixed now: the sample date with the most games (tie: the latest). The wait arm's choice on its under rows, before
and after. On a pass: a choices file for those rows, OFF, and declaration text for a forward record like 185.1's. No install, no order.

## Amendment 1 (2026-12-31 01:15Z, before any score): football only; baseball not run, data terms

No settlement, fill or worth of this test had been read or computed.

- **Operator, 2026-12-30, verbatim:** "W188.2: football only. Do not call statsapi.mlb.com again: MLB's terms bar scripted collection. Report
  baseball (Q1) as \"not run, data terms\". Add a dated SPEC amendment before scoring, and keep Holm over two."
- **Q1 (baseball): not run, data terms.** No baseball market is listed, quoted, checked or scored. Nothing about MLB players' results is used.
- **Holm stays over two.** Q1 enters as p = 1, so it can never be rejected and Q2 must clear alpha .05 (p_adj = min(1, 2p)).
- **Already collected before the instruction** (stopped on receiving it): one schedule file and 245 box-score files in `_raw/`, plus a few
  connection probes. None was read by any score or gate. They stay on this Mac, unused, unless the operator has them deleted.
- Football is unchanged: sample, rule, halves, pass conditions. Settlement check: 200 drawn football markets.
- "One past slate a sport" becomes one football slate.

## Amendment 2 (2026-12-31 01:16Z, before the score): checks and power from games with an order

Read so far: markets, quotes at 240 minutes (`EXISTS.json`) and the settlement check (`CHECK.json`). No fill or worth.

- **Sample:** 240 games, 5,894 markets, no 404. 641 markets have no one-minute row and get no order.
- **Settlement:** 200 drawn, 191 compared with nflverse, 0 differ. The 9 without a box row did not play; 6 of them were settled part paid.
  90 of 5,894 markets are part paid; each order is scored at what Kalshi paid.
- **Power.** 224 games have an under order (receptions 113 from 11-01, receiving yards 214, rushing yards 149). Q1 enters Holm as p = 1,
  so Q2 faces one-sided alpha .05. Expected error: 0.82c from the block's reference (1.25c on 97 games), 1.48c from 186.4's observed
  receptions error (2.30c on 93 games). At 80% power the test can show about **+2.0c to +3.7c** per order. The auditor's range was +1.7c to +3.7c.
- **"Short" is judged at the same .05:** games needed for +2c = ((1.645 + 0.842) x error x sqrt(games) / 2c)^2.
  `resting.games_needed` uses .10 and is not used here.
- A fail therefore does not rule out a gain of one or two cents.
