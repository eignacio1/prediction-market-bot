# EXP-W173.2 NHL tree refit + overs test (EXPLORATORY challenger)

Committed before any outcome is joined to a price. PURPOSE: PROOF (SW-12 goal 1). No orders, Kelly 0, no serving file changes.

## Expert sheet (committed before any outcome is read)
1. Discipline: longshot / overs bias in low-scoring sports. Terms: touch = price a taker pays now; net = payoff minus price minus fee; game = cluster.
2. Method: realised net per arm at the touch, clustered by game. Rejected: calibration gap at the mid (nobody can trade it).
3. Evidence: judge-only 90% lower bound above 0, after fees. Reference class: favourite-longshot bias on Kalshi (Burgi, Deng, Whelan: cheap contracts win less than priced, takers worse) https://www.ifo.de/en/cesifo/publications/2026/working-paper/makers-and-takers-economics-kalshi-prediction-market ; NHL totals studies disagree (under bias 2010; largely efficient 2018). No better method found for this question.
4. Failure modes here: the quoted touch may not be fillable; a few games carry the result; judge (playoffs, post-break) is a different regime from fit.
5. Data: have hourly bid/ask, hour volume, results. Lack book depth. Proxy: a quote at most 1 h old with volume in that hour.
6. First thing I would reject: a touch with no proof of tradability. Fix: the OVERS test is also reported on that proxy, and without its best three games. Primary unchanged.
7. Tree: a leaf's standard error gets a floor of sqrt(mean p(1-p) / games), p = quoted mid, so an all-winners leaf cannot arm itself.

## Sample
2025-26 NHL, regular season and playoffs, `exp_output/NHL_EVENTS/` (official `start_time_utc`; a game with no start is dropped and counted).
Games drawn with seed 1732, round-robin across calendar months, so a stopped pull stays even by month. About 380 games (cap 3,600 calls).
**Fit:** games before 2026-02-01. **Judge:** 2026-02-01 to the last playoff game. One look at judge.

## Rungs (9 markets a game, chosen without looking at volume or result)
Totals at strikes 5.5, 6.5, 7.5, 8.5; both teams' "wins by over 1.5"; the home team's winner market; one "1+ goals" and one "2+ goals"
player market drawn at random (seeded) from the players listed for that game. **Departure from the block:** `volume_fp` is lifetime volume,
including in-game trading, so picking rungs by it uses what happened in the game. Fixed strikes avoid that.

## Quotes
Hourly candles. Quote at time point h in {24, 6, 2, 0} hours = last candle ending at or before start - h, no older than 6 hours.
h = 0 is the "last quote". Two-sided only: bid >= 1c, ask <= 99c, spread <= 15c. Fees: `quant/money.fee(series, price, 1, at=now)`
(taker, today's table). Result: the listing's `result` / `settlement_value_dollars` (a scratched player settles at that value).

## Test A: OVERS (run first)
Rows: market-games at h = 0. Total rungs with YES mid 2c to 25c, and goal rungs with YES mid 2c to 20c. Buy NO.
Net per contract at the touch = bid - v - fee(1 - bid); at the mid = mid - v - fee(1 - mid), where v = YES settlement value.
Primary: pooled mean on JUDGE games, game-clustered bootstrap (2,000 draws, seed 1732), 90% interval. **Bar: lower bound > 0 at the touch.**
Reported beside it, never chosen as the result: fit games, totals and goals apart, price buckets 2-5 / 5-10 / 10-15 / 15-25c,
h = 24 / 6 / 2, and the half spread plus fee (what the touch costs over the mid).

## Test B: routed tree
Unit: one game. Leaf = family (total, spread, winner, goal) x h x favoured-side price bin (50-60, 60-75, 75-85, 85-92, 92-98c)
x move of the favoured side since the previous time point (down <= -2c, flat, up >= +2c, na; h = 24 is always na).
Arms at the touch: RIDE (favoured side), FADE (other side), FOLLOW (side the price moved to), NO BET. At 85-98c RIDE is selling the longshot
and FADE is the pot of gold; they are reported under those names.
Partial pooling: parent = family x price bin, per arm. w = n/(n+50) on the leaf's games; value = w*leaf + (1-w)*parent;
sd^2 = w^2*se_leaf^2 + (1-w)^2*se_parent^2 (game-clustered). A leaf keeps the best arm only if value - 0.8416*sd > 0 and it has >= 10 fit games.
**Primary:** mean net per contract over every routed row on judge games, game-clustered 90%, one look. Bar: lower bound > 0.
Then: paired difference against the serving `leaf_map.json` on the same judge rows (market x h), with h = 24 as band T1, 6 as T2, 0 as T3,
h = 2 as no band (serving = no bet), serving bins and 0.5c flat band applied to the YES mid move. Serving MODEL_FADE leaves score no bet
(no point-in-time model probability here); goal rungs have no serving cell.
Then leaves: judge net of each routed leaf, one-sided bootstrap p, Benjamini-Hochberg q = 0.10.

## Factor flips (fit chooses, judge checks; counted as candidates, never a result by themselves)
Within each fit-routed or parent leaf, split by one factor and re-run the keep rule: back-to-back (either team played the day before);
expected-goals form (rolling 10 prior games, xG weights fit on the 2024-25 season only); backup goalie starting (a starter other than the
team's most used one so far), only at h = 2 and 0; spread (<= 3c vs wider); volume in the quote candle (above vs below the fit median).
Caveat: the starter is read from the box score, so it assumes the starter was public by then. A flip counts only if the judge net agrees in
sign with fit on >= 10 judge games, and is reported with the number of flips tried.

## Detectable effect, written before any outcome
80% power at one-sided 5% is about 2.49 x the clustered standard error.
- OVERS: from prices alone, per contract sd is about sqrt(p(1-p)) = 0.30 at the typical price (p about 0.10); with about 200 judge games and
  rungs inside one game correlated, the standard error is about 1.5 to 2c, so **about 4 to 5c**. The W172.1 gap was 2.9 to 4.2c, so this test
  is likely underpowered for an effect that size. The price-only figure is recomputed from the pulled quotes and written into the result
  before the outcomes are joined.
- TREE: depends on how many rows are routed; near-even-money sd is 0.5, so with 200 judge games and one rung each about **9c**, less with more
  rungs per game. Recomputed from the routed rows' prices (no outcomes) after the fit is frozen and before judge is scored.

## Not covered
No order book history, so size at the price is read separately from a live book snapshot. In-game prices are out of scope.

## Amendment 1 (window add-in, committed before any outcome is joined)
No judge or fit outcome had been joined to a price when this was written.
- **OVERS judge sample:** every 2025-26 game from 2026-02-01 on that has a start time (and a total market), not only the drawn ones.
  Same prices, fees, price ranges and bar. The OVERS fit sample stays the drawn games before 02-01.
- **Extra pull, after the main one:** for each judge game not drawn, totals 7.5 and 8.5 and the same seeded "1+ goals" and "2+ goals"
  markets. Cap 1,800 calls, 1 a second. Games are taken in the seeded order; if the cap stops it, the missing count is reported.
- **What differs for the extra games:** 5.5 and 6.5 totals are not pulled. They rarely price at 25c or less; how many such rows the drawn
  games have is reported beside the primary.
- **TREE:** unchanged, the originally drawn games only. No weighting by hand; clustered by game as before.
- **Detectable effect, restated:** about 520 judge games in place of about 200 scales the a priori 4-5c by sqrt(200/520), to
  **about 2.5 to 3c**. The price-only figure from the pulled quotes is computed and written into the result before outcomes are joined.
