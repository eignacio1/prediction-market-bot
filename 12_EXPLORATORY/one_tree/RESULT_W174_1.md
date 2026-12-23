# W174.1: is any game-line price wrong in a way that repeats?

**Last reviewed:** 2026-12-23. EXPLORATORY look-back on rows Wave 173 already scored. Challenger only. Nothing changed on the
box, in the serving map or in any order. SPEC (with the expert sheet) was committed before any code.

## One page

**No leaf passes, at the touch, at a resting price, or at the mid.** The hypothesis "a state-only rule on game lines pays a
taker" is **closed and parked for R&D** (DESK-POOLED-STATE).

**For the operator:** on price and time alone, game lines are not worth more effort at the asking price: on the big price
bands the market's mid is off by under 1c and taking costs about 2.5c, so further game-line work needs information the price
does not hold, or a much cheaper way in.

| One arm on every row (net per contract, 2725 games) | touch | resting | mid |
|---|---|---|---|
| ride the favourite | -3.11c | -2.61c | -0.57c |
| fade it | -2.03c | -1.53c | +0.57c |
| follow the move | -1.43c | -0.93c | +1.01c |

- **Games:** NBA 1,305, MLB 1,032, NFL 388 (2,725; 36,765 contract-time rows). NHL is not in: its raw files were in a worktree
  that has been removed.
- **Sports:** no leaf-arm shows the three disagreeing at 10% (with or without the standard-error floor), so pooling stands.
- **Resting** adds 0.50c and changes no verdict.
- **Smallest effect this could have missed** (80% power, first false-discovery step, fit half): about **4.5c** on the largest
  leaves with the floor, **2.2c** without it (median over leaf-arms 5.1c / 3.8c). The block expected 1.5c. This test does not
  rule out a 2c effect.

## By leaf (all games; cents per contract)

"Mid" is the bias before any cost: what the favoured side paid less what it was priced. Range = 90%, game-clustered, no floor.

| Leaf (favoured price, time) | games | ride at mid [90%] | ride at touch | fade at touch | follow at mid |
|---|---|---|---|---|---|
| 50-65c, 24 h | 1601 | -0.5 [-1.5, +0.4] | -3.1 | -2.1 | - |
| 65-80c, 24 h | 466 | -3.4 [-6.5, -0.2] | -6.1 | +0.5 | - |
| 80-92c, 24 h | 447 | +0.4 [-1.8, +2.6] | -2.0 | -2.9 | - |
| 92-98c, 24 h | 10 | +6.5 [+5.9, +7.2] | +5.6 | -7.6 | - |
| 50-65c, 6 h | 2554 | -0.8 [-1.5, +0.0] | -3.3 | -1.7 | +1.0 |
| 65-80c, 6 h | 1687 | -0.6 [-1.9, +0.6] | -3.5 | -2.3 | +0.4 |
| 80-92c, 6 h | 1169 | -0.4 [-1.9, +1.1] | -2.8 | -2.1 | +0.6 |
| 92-98c, 6 h | 51 | +6.5 [+6.3, +6.8] | +5.3 | -7.9 | +5.0 |
| 50-65c, last hour | 2565 | -0.5 [-1.3, +0.3] | -3.0 | -1.9 | +1.1 |
| 65-80c, last hour | 1741 | -0.8 [-1.9, +0.4] | -3.5 | -2.1 | +0.9 |
| 80-92c, last hour | 1214 | +0.6 [-0.8, +2.0] | -1.6 | -3.0 | +1.1 |
| 92-98c, last hour | 53 | +4.3 [+1.4, +7.1] | +3.2 | -5.4 | +4.3 |

## What survives cost

Nothing. Read descriptively (not a pre-stated test): at 50-80c, 6 h and last hour, riding and fading both lose at the touch
even at the top of the floored 90% range. At the resting price riding still does; fading's floored range reaches about zero.

Two numbers that look like something and did not pass:

- **65-80c at 24 h:** favourites paid 3.4c less than priced [-6.5, -0.2]; fading at the touch nets +0.5c. 466 games, and it
  comes mostly from NBA (NBA -5.9c, MLB -1.1c at the mid on the fit half).
- **92-98c at 6 h:** the favoured side won 55 of 55 at an average 93.5c. NBA only, 51 games, under the 60-row minimum on each half. A
  leaf where everything won has almost no sample spread, which is what the floor is for.

## The gate

`src/prediction_market_bot/decision_trees/evidence_gate.py`: a pure function, wired to nothing. It allows a bet only when the
leaf has 20 games, a mean above zero, passes Benjamini-Hochberg at 10% across its family (p times the arms tried), and the game
has no open bet. Bad input answers no bet. Tests: `tests/test_evidence_gate_w174.py` (8, hand-built, including a fair market
of 176 leaves over 200 maps); five deliberate breaks each turned a test red.

**On the serving map** (stored fit figures; the file keeps no spread, so it was tried at 0.5, 0.3 and 0.2): 113 of 365 leaves
are armed, 176 carry figures, and **none passes**. Same answer as W173.7.

## Caveats

- The SPEC's standard-error floor, sqrt(q(1-q)/games), **binds on every leaf**, at up to about twice the clustered error:
  strikes and market families inside one game offset each other. Both versions are reported and both pass nothing.
- Times are not identical across sports (NFL "6 h" is 7.75 h). NBA 24 h is thin (708 rows). Follow has no 24 h bets.
- The resting price is W173.4's average saving, not a fill model. Fees are today's table applied to past quotes.
- Ten rows a sport match their source file (`check_rows.py`, 30 of 30). The source files were not re-checked against Kalshi.
- Not covered: NHL, props, parlays, in-play, anything conditioned on more than price, time and the last move.

## Reproduce

`python3.11 12_EXPLORATORY/one_tree/run.py` (seed 1741; inputs sha256/16: NBA 9ea06a2f513f80ff, MLB d5caf97d50b822ec, NFL 4ae4f32afd5f0a4e), then
`check_rows.py`. Every figure above is in `results.json`; rows in `pooled.csv.gz`.
