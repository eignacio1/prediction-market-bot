# W183.6 SPEC: what a bet costs and whether it fills (EXPLORATORY)

**Last reviewed:** 2026-12-26. Committed before any code or score. Demo/shadow only, Kelly 0, no order, no switch.

## Expert sheet

- Discipline: market microstructure (M3); partial pooling for thin cells (M4); replay of choices not made (M5).
- Terms: take cost = half spread + taker fee at the ask (over mid). rest cost = maker fee - 5-min mid move after fill (over the mid at post). rest fill = P(bid filled before cancel).
- Method: game-clustered means, empirical-Bayes pooling to the parent group. Rejected: a fill hazard model (queue position is unobserved; it would dress the bounds as a fit).
- Evidence standard: a cost with a game-clustered error on real-market quotes and trade prints; demo reported apart; worst queue bound judged, best listed.
- Reference class: posting beats taking by ~2c but last in line is picked off (W172.2); taking at 6 h costs ~1.96c (W173.4).
- Failure modes here: (1) a wide or one-sided book's mid read as value; (2) demo fill rates read as real; (3) thin kinds carrying their own noise.
- Have: two-sided quotes NBA, NFL, NBA props 2025-26; prints this season (6,938 posts). Lack: NHL last season, NFL moneyline / team total quotes, queue position.
- Search (08:25Z): Bartlett & O'Hara 2026, Kalshi informed price impact is larger in single-name markets (law.stanford.edu/publications/adverse-selection-in-prediction-markets-evidence-from-kalshi/); arXiv 2502.18625, fill probability trades off against post-fill return. Nothing better than M3.

## Declared version (judged; anything else is listed only)

- **take_cost** per market row: half spread + `money.fee_rate(series, ask, taker)`, mean of the YES and NO side. Two-sided books with spread <= 20c; the share outside is reported, not costed.
- **Groups:** sport, market_type, price range (folded mid min(p,1-p): 00-15, 15-35, 35-50), band. Band carries hours to start: T1 = 24 h, T2 = 6 h (4 h for props), T3 = 2 h or less. Roll-ups carry `*`.
- **Pooling:** each cell is shrunk toward its parent (`variance.partial_pool`), parents: (sport, market, price) <- (sport, market) <- (sport). A kind with no quotes takes its parent and is marked `borrowed`. A cell with fewer than 20 games never stands alone.
- **rest_fill / rest_cost:** `posted_price/posts.parquet`, policy `join` (rests 30 min), **worst** bound. `net` and `take_net` are never loaded (sealed). rest_cost = maker fee - move5 after fill. Same pooling.
- **Choice:** mid_net = net + take_cost. Rest per opportunity = rest_fill x (mid_net - rest_cost). Unfilled = no bet (post-then-take is not scored here). Take = net. An arm's value is the larger; pick = largest positive value, else NO_BET.
- **Demo** (box `fill_cause_read`) is written under the name `demo_rest_fill`; the choice function never reads it.

## Not judged

Nothing here says any arm wins. The old map's nets are the fit-window nets; counting changed picks measures how much cost and fill matter, not profit.
