# W177.3 SPEC: does any exit rule cut the worst nights more cheaply than betting less? (EXPLORATORY draft, 2026-12-24)

First look at DESK-EXIT. Challenger only: Kelly 0, no order, no switch. Written before any candle was scored.

## Expert sheet
1. Discipline: exit and position risk on binary event contracts. Terms: hittable bid, k (hold-but-bet-less stake), D, worst 1-in-100 night.
2. Chosen: paired replay of fixed rules on one minute path (M5), judged against betting less. Rejected: a fitted optimal-stopping boundary (arxiv.org/pdf/1411.5062): assumes a smooth mean-reverting price; here it jumps and ends at 0 or 1.
3. Evidence: chosen on the first half of games by date, judged on the second, 90% game-clustered intervals.
4. Reference class: W172.3 (in-game price is calibrated after jumps; closing early pays spread and fee twice). Expect D at or below zero.
5. Likely failures: an exit priced at a quote nobody could hit; a rule that wins only on a lucky half; a worst night that improves only because less money stayed in.
6. Have: 1-minute touch and clock, T-1h quotes. Lack: depth at the touch, our own fills, a reason on the row. Proxy: next-minute bid, $1 stake.
7. Current practice: searched 12-24; no published test of exit against hold with spread and fee on binaries was found (arxiv.org/html/2605.10400 covers bounded-price leverage only).

## Population and split
2025-26 NBA winner markets with a T3 (1 h before start) row in `tree_refit_nba/rows_w173_1.csv.gz` and a usable clock. 550 games: the
350 cached by 176.3 plus 200 drawn with seed 1773 from the rest. Sorted by date; first half = fit, second half = judge.
Both sides of every game: the favoured side at `ask`, the other at `1 - bid`. $1 per bet, so contracts = 1 / entry price.
Kinds by entry price: favourite >= 0.50; underdog 0.20 to 0.49; longshot < 0.20.

## Exit price and fee
A rule looks at the last bid of minute m and is filled at the last bid of minute m+1 (other side: 1 - yes ask). An empty bid means no
fill; the rule tries again next minute. A position never exited settles at 0 or 1. Fee on entry and on exit: the higher of the dated table
and `fee_k007`. Path: from the first play to the last.

## Rules (all that will be run)
- hold.
- stop X: out when bid <= entry - X, X in {0.10, 0.19, 0.30}. stop half: out when bid <= entry / 2.
- take Y: sell 3/4 when bid >= Y, once, Y in {0.70, 0.85, 0.95}; applies only if Y >= entry + 0.05.
- half time: once, at the end of period 2: out if bid < entry (h0), or bid < entry - 0.15 (h15).
- reason dead: not replayable (no reason on these rows). Function and tests only.

## Night, benchmark, primary
A night: 15 games drawn without replacement, one side of each at random (seed 1773, 40,000 nights). Report mean per $1, the 1st
percentile night (worst 1-in-100), the mean of the worst 1% (M8), share of bets left early.
Betting less: k = worst_night(rule) / worst_night(hold), capped at 1; it costs nothing in spread. **D = mean(rule) - k * mean(hold)** per
$1 bet. Also printed: worst-night cents removed per cent of average given up, and the fair-market line (share exited x mean of half
spread + exit fee).
Per kind, the rule with the highest D on fit is chosen (hold if none is above 0). **Primary:** D on judge for that rule map, all kinds
pooled, 90% game bootstrap. A kind's rule ships as its default only if the primary's lower bound is above 0 AND the kind's own lower
bound is above 0 AND its worst night is better than hold's on judge. Otherwise HOLD is that kind's recorded exit, with the cost of leaving.

## Reason is dead (resting orders only, ships whatever the replay says)
Pull when: a player our side relies on is listed out in `who_out` with a report newer than the order; or a player whose absence our reason
rested on (a `reasons` entry that names them as out) is no longer in `who_out` in a newer report; or the mid has crossed the number we
rested against. Missing field: unknown, hold. A filled position is never exited by this (H-EDGE-3).

## Not judged here
NBA props (books 10c to 31c wide) and the NFL leaf that orders today default to HOLD. LEAF-MAP-FWD and H-EXEC-4 arm orders are never touched.
