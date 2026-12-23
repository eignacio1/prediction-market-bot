# W173.5 SPEC - same-night tail risk (EXPLORATORY, committed before any simulation)

## Expert sheet (added 2026-12-22, after the first simulation; no realised outcome has been read)
1. Discipline: portfolio risk for binary event contracts (M8, M6, M9). "1-in-100 loss" = 99% quantile (VaR); ES = mean loss in that worst 1%; unmodelled = treated as independent.
2. Method: latent-factor Gaussian copula per game, marginals pinned to price. Rejected: phi from settled rows (reads outcomes, thin per pair).
3. Evidence: 20,000 draws a night, a night-factor stress, known-answer tests. Reference class: same-game parlay books, which never multiply legs.
4. Likely failures here: quantile-only tails on a lumpy ladder book; a sizing cut credited for what is only betting less; props counted as independent.
5. Data: have price ladders and corr(margin, total); lack size at the touch and order logs; proxy the favourites' night correlation with NBA totals' 0.045.
6. Search (10 min cap): [ParlayMarket](https://arxiv.org/html/2603.22596) reports CVaR (= ES) for correlated binaries; [simultaneous Kelly](https://arxiv.org/pdf/2604.24723) takes independent bets. Nothing better found for dependence.
7. Review: rejected first = a tail with no ES, and a cut not compared with a pro-rata haircut. Both added (es.py); the headline definition is unchanged.

**Question.** How much does sizing each bet as independent understate a bad night, and can one game be fixed?
**Data.** `market_calibration/rows.parquet`, column `y` never loaded. NBA, NHL, NFL; `game` rows only (moneyline, spread, total, team total). No pull from anywhere. No real outcome is read.

**A night** = the game date in the ticker. **A bet** = what the serving router (leaf map v1, no filter splits, no model price) arms on a row at
T1 (24h row), T2 (6h) or T3 (30m); previous price = the next-longer horizon's row (2h for T3). One bet per (ticker, side); the same ticker and side
armed again at a later band counts as a repeat. NFL per-leaf rows are armed by the router but their demo orders are withheld today: reported both ways.
Player-prop books cannot be rebuilt from these rows (their splits need player inputs) and are not in the nights.

**Stake and price.** 1 unit per bet. Entry = mid of the side taken + half spread, Kalshi taker fee on top. True win chance in the simulation = the mid.

**Dependence (all price- or history-measured, none fitted to this season's results).**
1. Independent: every bet its own coin (what sizing assumes).
2. Same game: each game has a latent margin and a latent total (Gaussian copula, M6). Moneyline and spread rungs load on margin, totals on total,
   team totals on both, with loadings from the implied sd of margin and total read off this season's price ladders. corr(margin, total) from
   `joint_structure` / `nfl_joint_structure`. Rungs of one variable are perfectly nested.
3. Same game + night factor: one shared factor on every game's total (overs) and one on every favourite's margin, correlation 0.045 between games
   (measured for NBA totals, W161.4; for favourites it is an ASSUMPTION), and a stress at 0.15.

**Measures.** 20,000 draws. Night loss in units: 1-in-20 and 1-in-100 (mean and pooled over nights), per-unit-staked too. Season worst drawdown (nights
resampled to 180) at the 95th percentile. Effective independent bets = n x Var(independent) / Var(dependent). Headline: 1-in-100 night, same game / independent.
Phi between same-game pairs and the share at or above `MERGE_PHI` 0.90.

**Fix under test (switch default OFF).** A new bet may add no more variance of dollars lost to the night than an unrelated flat bet would:
s = f (sqrt(b^2+1) - b), b = sum_j s_j sd_j rho_j / (f sd_new) over open same-game bets, never above f. No new constant. Reported: tail before and after,
and units staked. Changes no limit; Kelly 0.

## Amendment 2026-12-22 (before any simulation ran)

The fix's `sd` is per DOLLAR staked, `sqrt((1-q)/q)` for a bet bought at price q, not the per-contract `sqrt(q(1-q))` written above: stakes are dollars
spent, so a longshot dollar swings further than a favourite dollar. Ladder sds measured (price ladders at 2h, no outcome): NBA margin 12.6, total 17.4;
NFL 11.8, 12.6; NHL total 2.35, NHL margin taken as 2.46 (two rungs a side is too few to fit; 2.35 widened by the measured home/away correlation -0.047).
corr(margin, total): NBA 0.029, NFL 0, NHL 0.
