# SPEC — W173.4: the cheapest way into a bet the router already wants

**Last reviewed:** 2026-12-23. **Status:** EXPLORATORY, written before any price was pulled or scored. No outcome is read.

## Question
For a side the router picks 6 h before start, which of six entry policies pays the least, all-in?

## Intent
One routed side on one market, decided once at start-6h (band T2). Route = `decision_trees/router.route` on the serving leaf map
(v1), no engine price (`model_p` None, so MODEL_FADE leaves give no bet). `prev_mid` = the mid at start-13h (the T1 horizon), as in
the leaf map's own fit. No side at 6 h = no intent.

## Population
NBA, NHL, NFL spreads, totals, team totals (`KX<sport>SPREAD/TOTAL/TEAMTOTAL`). Tickers and start times from
`market_calibration/rows.parquet` (`y` never loaded), starts before 2026-12-23T00:00Z. Sealed spreads excluded (`seal.sealed`:
spreads and puck line from 12-14). H-DESK-LATE-1 counts decisions from 12-23, so no row here is in it.

Sampling: nine strata (sport x family), taken in turn; inside a stratum, games in turn (seed 1734), so games spread out before a
second rung of any game. Markets whose 6 h mid (2 h mid where 6 h is missing, mostly NFL) sits in a price bin where no move bin of
the leaf map gives a side are skipped before pulling. Cap 2,400 calls, 1.0 s apart, doubled for a minute after a 429. Target 1,200
intents; the cap rules. The arm is known only after the pull, so arm balance is reported, not forced.

## Policies (one contract, held side)
| id | what |
|---|---|
| take6 | take at the ask at start-6h (the baseline) |
| take2 | take at start-2h |
| last | take at start-1 min |
| tight | take at the first minute from 6 h with spread <= 2c, else at start-1 min |
| post6 | join the held side's best bid at 6 h; unfilled at start-30 min, take |
| post2 | join at 2 h; unfilled at start-10 min, take |

Cost = price + `quant/money.fee_rate` (current dated table, taker or maker, at the time of the fill). Fills from prints: BEST = first
print of an opposite-side taker at our price or better; WORST = strictly through our price. No bid to join = not filled, take at the
fallback. An intent with any missing two-sided quote (older than 1 h counts as missing) at a time a policy needs is dropped from all
six, and counted. Candles stop at start: no in-game price is pulled.

## Scoring
Saving d = cost(take6) - cost(policy), cents per contract, positive = cheaper. 90% interval from a game-clustered bootstrap.
Games are split per sport at the median start: CHOOSE (first half) picks, per sport x family, the policy with the largest worst-bound
mean d (and per sport pooled). JUDGE (second half) is looked at once. A policy wins only if its JUDGE interval under WORST is above
zero. The nine cell choices also get BH q = 0.10. All policies on JUDGE are printed for both bounds; only the chosen one counts.

## Also reported (description, no bar)
- Route change: the route re-run at start-2h (T2 leaf, mid then) and at start-1h and start-1 min (T3 leaf, prev = 6h mid): share with
  no bet, share with the other side.
- Price-right intents (held mid at start-1 min above its 6 h value): saving of each policy, split into drift (mid move), spread
  (price minus mid) and fee. This conditions on the future; it describes what waiting gives up and selects nothing.
- Fill rates and the 5-minute markout of post fills.

## Failure modes checked (M3, M4, M5)
Paired same intents; rungs of one game clustered; choice and judgement on different games; family count and BH; no fill without a
print; no quote size (one contract assumed, so this is not execution evidence, GG-527); leaf map fit dates may overlap the sample
(it supplies intents, right or wrong).
