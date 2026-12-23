# W173.6: the serving map's NFL leaves on the 2025 season, then a refit (SPEC, fixed before any code, pull or outcome)

EXPLORATORY look-back. Challenger only, Kelly 0, no order; the serving `leaf_map.json` is not edited. Only games before 2026-11-01.

## Expert sheet
- Discipline: NFL side and total market modelling; evaluation of a frozen policy on seasons it was not fit on.
- Terms: rung = one strike; leaf = family|band|price bin|move; claimed = the map's fit net; realised = net on new games, per contract.
- Method: held-out replay (M10), one look, game-clustered. Rejected: re-scoring on the map's own window, which is what set the +1.9 to +2.8c claim.
- Evidence: 90% game-clustered interval on the pooled net; a refit leaf needs 20 games and a pooled lower 80% bound above 0; BH q 0.10 across leaves.
- Reference class: Kalshi takers lose on average, longshots most (Burgi, Deng, Whelan); NFL totals and spreads are close to efficient; wind is the usual totals candidate.
- Failure modes here: (1) strikes picked with information from after the bet time; (2) ladder strikes and three times counted as separate results; (3) unquoted games dropping out unseen.
- Have: 2025 spread one-minute quotes, nflverse schedule. Lack: 2025 totals (pulled here), pre-game wind forecast. Proxy: nflverse game wind and listed starter.

Web search (under 10 min): [Makers and Takers](https://www.karlwhelan.com/Papers/Kalshi.pdf) (favourite-longshot bias on Kalshi, takers worse),
[Prices, Probabilities, and Parlays](https://arxiv.org/abs/2607.14430) (calibration depends on time to expiry). Nothing found that measures Kalshi NFL spread or
total calibration, and nothing better than the Toolbox for this test.

## Rows
- Games: NFL 2025 regular season and playoffs (at most 285), and 2026 games kicking off 2026-09-01..2026-10-31. Start: the saved Kalshi milestone for
  2025; nflverse kickoff for 2026. A game with no start is dropped and counted.
- Times: T1 = start-24 h, T2 = start-465 min, T3 = start-55 min. Quote = close bid/ask of the last one-minute candle at or before the time (window from
  start-36 h). Two-sided, uncrossed, or no row.
- Rungs, chosen on T1 mids only and then held for T2 and T3, per game and family: the three strikes with mid nearest 0.50; plus one deep rung with the
  favoured side at 0.80 or more, the one nearest 0.80. Which end of the ladder the deep rung comes from is fixed by the parity of crc32(game): totals,
  even = low strike (over favoured), odd = high strike (under favoured); spreads, even = a strike on the team favoured at T1, odd = a strike on the other
  team, both with the NO side favoured. No rung at 0.80+ on that end: no deep rung, counted.
- A game with no two-sided T1 quote on three strikes of a family is left out of that family and counted. Lifetime volume is never read.
- Totals candles are pulled only as far as the rung rule needs: start at the strike nearest the nflverse total line, step by T1 mid until the three
  strikes nearest 0.50 are bracketed, then step to the deep rung. The starting guess only saves calls; the chosen rungs depend on T1 mids.
- One row = one contract on one rung at one time. Fee: `money.fee(series, price, 1)` at today's table. Held to settlement, taker at the touch.
- Team totals are left out: they started in December 2025 and were barely quoted.

## Part 1: the serving map on 2025 (one look)
- `retro_route.leaf_key` on each row (`move` = mid minus the same rung's mid at the previous time; T1 and a missing previous time = `na`). Bet the
  leaf's arm: RIDE, FADE, MOMENTUM (no bet when flat or `na`). MODEL_FADE has no engine probability here: no bet, counted. Unarmed or absent leaf: no bet.
- **Primary:** mean net per contract over every bet, spreads and totals pooled, 90% game-clustered (`retro_route.boot_ci`).
- Then by family, by arm, by leaf: claimed (`fit[arm]` mean, averaged over the bets made) against realised. Reference: RIDE on every row.
- Smallest effect seen: about 2.9c (W153.4 spread rows, 285 games) against an expected 2.3c if the claim is true. Under-powered on purpose.
- A leaf "would still be bet" if, under its serving arm, the 2025 pooled lower 80% bound (same pooling as Part 2) is above 0 with 20 or more games.

## Part 2: refit on 2025, judge once on 2026 September-October
- Leaves: the serving key (same bins, so the files compare). Arms RIDE, FADE, MOMENTUM, NO BET. The header's 85-92c and 92-98c bins would change the key
  and are nearly empty under the rung rule: their row counts are reported, not split.
- Fit: per leaf and arm, the game-clustered mean and standard error (SE floored at sqrt(q(1-q)/games), q = mean entry price), shrunk toward the pool of
  the same family and arm (empirical Bayes, `variance.partial_pool`). A leaf takes the arm with the best pooled mean among those with 20+ games and a
  pooled lower 80% bound above 0; otherwise no bet.
- An arm whose 2025 serving-map bets in a family have a 90% upper bound below 0 is barred from that family.
- Five candidate splits, at most one per leaf, both sides needing 20 games: (1) totals only: outdoor or open roof with wind 10 mph or more; (2) either
  team's starting quarterback differs from its previous game; (3) rest days differ by 3 or more; (4) division game; (5) the rung's bid-ask at that time is
  over 2c. A split is kept only if, fit on four fifths of the weeks and scored on the fifth (five folds by week), the split leaf beats the unsplit leaf
  in total net and both its folded total and its chosen arms' pooled lower 80% bounds are above 0.
- Freeze the challenger JSON and commit it before any 2026 outcome is scored.
- **Judge (one look):** challenger net per contract, 90% game-clustered. Then its difference from the serving map on the same rows (no bet = 0), per row,
  90% game-clustered. September alone is reported beside it: the serving map was fit partly on October 2026 games (its NFL rows start 2026-10-04), so
  October tilts the difference toward the serving map. The smallest detectable effect is computed from 2025 game spread and written into the frozen file
  before the 2026 rows are scored; expected 5c or more, so this reads direction.
- Secondary: leaves with BH q 0.10 on the judge games.

## Budget
3,000 calls at most, one a second, 429: wait 5 s and double the gap for a minute. 2025 totals first, then 2026 totals and spreads with games in crc32
order, so a stop at the cap leaves a random subset. Raw pulls stay out of git.
