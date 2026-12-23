# W172.4 — evidence budget and late entry on history (2026-12-22)

**EXPLORATORY look-back. Kelly 0, no order, no install, no switch. No frozen test changed, no sealed outcome read.**
Rule and measure: `SPEC.md` (committed before the numbers; two dated notes, both before the scored run). Rows: `BUDGET.md`.

## 1. The 64 live tests

| Call | Tests | Meaning |
|---|---|---|
| REACHES | 28 | This season or MLB 2027 supplies the games. |
| HISTORY | 1 | EXP-043 (strike-ladder fit): past prices and results answer it. |
| NEEDS OUR ROWS | 27 | It scores our own forecast, routing or orders. Often a switch is off. |
| PARK | 8 | Neither route gets there. |

A date on REACHES is when the look happens, not a promise it finds anything. Game counts are ceilings.

**Recommended to park** (that test only; no market or arm closes):
H-INPLAY-NFL-1, EXP-NFLD1-001, EXP-041, H-DEPTH-NFL-COV-1, H-DEPTH-PAM-8, H-DEPTH-PAM-WR-1, H-DEPTH-NBA-S6, H-DEPTH-PAM-6.
E12 (NHL game total and moneyline, about April 2028 or never) is marginal and a candidate.

## 2. Late entry on history

Team totals, NBA (Feb 2026 to 12-22; the history starts there) and MLB 2026. 500 games a sport were drawn (seed 1724);
the 2,000-call cap stopped the pull at **465 NBA and 470 MLB games**, two strikes each. Cents a contract saved by waiting
(price plus fee, same side; positive = waiting is cheaper), 90% interval clustered by game.

| Wait from → to (hours to start) | Sport | Favoured side (RIDE proxy) | Other side (FADE proxy) | Games |
|---|---|---|---|---|
| 24 → 6 | NBA | 8.68 [7.15, 10.20] | 7.60 [6.17, 9.02] | 139 |
| 6 → 2 | NBA | 2.36 [1.69, 3.03] | 1.71 [1.05, 2.38] | 444 |
| 2 → last | NBA | 1.70 [1.19, 2.21] | 1.72 [1.17, 2.27] | 452 |
| 24 → last | NBA | 10.46 [8.82, 12.10] | 9.25 [7.67, 10.84] | 141 |
| 6 → last | NBA | 4.02 [3.30, 4.74] | 3.52 [2.76, 4.28] | 454 |
| 24 → 6 | MLB | 14.90 [13.17, 16.63] | 13.69 [12.15, 15.24] | 235 |
| 6 → 2 | MLB | 0.33 [0.17, 0.48] | 0.20 [0.05, 0.35] | 441 |
| 2 → last | MLB | 0.12 [−0.01, 0.25] | 0.18 [0.10, 0.25] | 461 |
| 24 → last | MLB | 15.34 [13.60, 17.08] | 13.86 [12.33, 15.40] | 242 |
| 6 → last | MLB | 0.31 [0.14, 0.48] | 0.35 [0.20, 0.51] | 447 |

**Spread or drift?** Almost all of it is the spread narrowing. NBA favoured side, 24 → 6: spread 8.31c, price drift 0.60c,
fee −0.23c. 6 → last: spread 3.86c, drift 0.27c. MLB 24 → 6: spread 14.61c of 14.90c. The median NBA spread is 11c at
24 h, 4c at 6 h, 3c at 2 h; MLB 9c, 2c, 1c.

**Plain reading.** Waiting saves money because the book tightens, not because the price moves our way. In MLB there is
nothing material left to save after 6 h (about 0.3c). In NBA there is still about 2c from 6 → 2 h and 1.7c from 2 h to start.

**What this does not say.**
- It is a proxy. It does **not** replace the H-DESK-LATE-1, LATE-MLB-1 or MID-1 looks, which pair our first routed decision
  with a later logged quote. These numbers are not comparable with the frozen design effect (+0.28c).
- Outcomes were never read, so this is cost only, not net.
- It assumes a taker fill at the ask. No resting fill, no depth.
- 20 intervals, no family correction: descriptive.
- Only 268 of 930 NBA rungs had a two-sided quote at 24 h, so the 24 h rows are the minority that was quoted early.
- The NBA sample includes preseason games from October.

**How it was run.** Fees: taker 0.07 × p × (1−p) a contract on both series (the 12-23 addendum), not `money.fee()`; MLB at
full fee. No maker fee is used. Two strikes: the adjacent pair nearest 50c, found by one probe, a stand-in for "the two
nearest". Start times: Kalshi `/milestones`; the rule was used on 2 MLB rungs where there was none.

## 3. A start-time rule that is wrong

"NBA start = expected expiration minus 3 hours" was **an hour or more off on 99 of the 465 NBA games** sampled
(October 26 of 37, November 69 of 105, December 3 of 61, May 1 of 19). Where it is late, the "last quote before start" is an
in-game price; the first smoke run showed already-decided prices. `market_calibration/rows.parquet` is **not** affected: all
310,809 of its NBA rows that could be matched agree with the milestone start. Anyone using the header rule on raw history
before December should use milestones.

## 4. What to spend this season on (DRAFT; the window freezes or drops)

Both are pooled, forward, and sized at one-sided 5%, 80% power. Dates are my estimates.

**Q-A. Does waiting for a tight book beat a fixed entry time?** Enter at the first quote inside 6 h with spread 2c or less,
else the last quote, against taking at 6 h. NBA, NHL and NFL game families pooled, games from 01-05. About 400 games,
detects about 1.1c (per-game spread of about 9c, from NBA team totals), around end of February. History picks the gate now;
forward games only confirm. **Router change:** the entry-time layer becomes a split on spread, not on the clock.

**Q-B. Does the market move toward our engine's number before the game?** Rows where the engine and the 6 h mid differ by at
least fee plus spread, signed mid move to the last quote; NBA, NFL and NHL totals and team totals. About 400 games, detects
about 0.63c (per-game spread 5.1c), around end of February **if the rows are being written** (not checked).
**Router change:** whether the engine's number earns a place in the model arms. It must leave out the frozen populations
(H-POOLED-1's spreads and puck line; the window should check overlap with router-v2 / LEAF-MAP-FWD).

**MLB 2027** (2,430 games):
1. **Does an MLB entry need to wait at all** (6 h against last) on moneyline, run line and game total? Detects about 0.11c.
   2026 history can pre-test now. Router: enter any time inside 6 h.
2. **One pooled forward test of the 2026-found ride and longshot cells** (L01, L02, R03, R04) in place of about 19 separate
   ones. With about one position a game (spread about 45c) it detects about 2.3c; fewer positions, a larger floor. 2026
   cannot pre-test it, because the cells were found there.
3. **Strike-ladder mispricing** (EXP-043): 2026 history pre-tests now. Its own file needs 1,884 games for the full effect.

## 5. Not verified

- Box rows: none counted. "Recorder is writing" rests on the repo, not a readback.
- Ledger projections are ceilings.
- EXP-045: the ledger counts it against NBA games and its file says NFL. Possible ledger defect, not fixed here.
- NHL and NFL late entry: not measured. The NBA number should not be carried to them.
- The spread sizing for Q-A uses NBA team totals for all three sports.

## 6. Method

M4 (power and sequential looks) and M5 (two policies scored on the same rows), game-clustered; M3 for the spread by hours to
start. Failure modes checked: two strikes of a game counted once (M4); no fill assumed from a resting price, no paper row
read as execution evidence (M3); frozen rows and outcomes left unread (M5). Not handled: the games quoted at 24 h are
selected (M5 support), and no family correction. A ten-minute search found no single accepted rule for budgeting many small
tests: [Bayesian A/B testing with many tests](https://arxiv.org/html/2312.10814v3),
[Test & Roll](https://arxiv.org/pdf/1811.00457), [post-selection e-value intervals](https://arxiv.org/pdf/2203.12572).
