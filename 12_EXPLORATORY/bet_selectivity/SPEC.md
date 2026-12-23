# W173.7 SPEC - how many armed leaves luck would hand us, and the bar every refit tree must pass (EXPLORATORY, committed before any code or simulation)

## Expert sheet
1. Discipline: selective inference and false discovery (M4), backtest overfitting (M10), joint outcomes in one game (M6), shrinkage (M1).
2. Terms: "armed" = a rule gives a leaf an arm on fit rows. "false" = that (leaf, arm) has true expected net <= 0. "hit" = a planted leaf armed on its true side. "bet" = one (contract, side).
3. Method: parametric simulation of an exactly fair market run through the real map-building rule, then planted edges. Rejected: PBO/CSCV or re-splitting the real rows (reads outcomes, spends judge samples).
4. Evidence: rule chosen on one set of random seeds, its rates reported on a fresh set; dependence at half, measured and double; MC error stated. Reference class: large trading-rule searches (most winners vanish).
5. Likely failures here: rows of one game or one contract counted as independent; the score tuned to flatter a rule; a simulated slate that is easier than the real one (too few repeats, too many distinct contracts).
6. Data: have real price ladders and each leaf's rows, games, mean and n; lack the logged rows, per-leaf SD and the model's probabilities (all three proxied, below).
7. Search (10 min cap): [FDR on trading rules](https://arxiv.org/pdf/1811.06766) and [Bajgrowicz-Scaillet](https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2008-Athens/papers/Bajgrowicz.pdf) (BH/FDR, no out-of-sample persistence); [selective risk control](https://arxiv.org/html/2401.16651v1). Nothing better for same-game dependence.

## Question and the one number
How many armed leaves does today's rule produce in a market that is exactly fair? **Headline: mean leaves armed by luck (and its 5th-95th percentile), beside the real 113**, with the net they
claim on fit beside the 113's claimed net.

## Simulator
- **Skeleton = the serving map's own counts** (`retro_route/results.json`): all 365 leaves (sport, market type, band, price bin, move bin) with their fit rows and fit games. 375 fit games split by sport in
  proportion to each sport's largest leaf. A leaf's games are drawn from its sport's games; its rows are spread evenly over them.
- **Contracts and prices** come from real books in `market_calibration/rows.parquet` (`y` never loaded). Each simulated game copies one real game: T1 = 24h prices, T2 = 6h, T3 = 30m. A leaf-game takes
  that book's rungs inside the leaf's price bin (else draws from the same sport, family, band and bin) and cycles through them until its rows are filled: repeated rows are the same contract, as in
  the logged data. Player props are not in the map.
- **Fair market:** P(YES) = mid. Each game has a latent margin and total (Gaussian, corr 0.029 NBA, 0 NFL and NHL; MLB 0, a proxy). A contract wins when its latent variable clears the price
  threshold: moneyline and spread = +/- margin, game total = total, team total = (total +/- margin). Rungs of one variable are nested.
- **Dependence, half and double:** half = each contract keeps half its latent correlation with the game (contract's own noise takes the rest); double = a shared game factor raises the mean absolute
  latent correlation between same-game contracts to twice the base (capped at 1). The achieved values are reported.
- **Arms** exactly as `retro_route.arm_nets`: RIDE, FADE, MOMENTUM (side fixed by the move bin), MODEL_FADE. The model is a coin with no information: one side per (game, variable), on the share of the
  leaf's rows its stored MODEL_FADE n implies. **Price paid** = mid of the side + half spread + `money.fee` today (never the W92 table).
- **Today's rule** = `retro_route.route` on fit rows: >= 60 rows and >= 20 games; best mean among arms with n >= 60; armed if that mean > 0. The held-out 30% never changes which arm is armed, so it is not simulated.
  The simulator's arming code is checked against `route` itself on the same simulated rows.
- 2,000 maps = 40 slates x 50 outcome draws.

## Planted edges
18 leaves (5% of 365), drawn only among leaves with enough rows and games to be armed, get a true net of +2c (then +4c) after costs on RIDE or FADE (coin). Every other contract stays fair.

## Rules compared (9; all keep >= 60 rows)
| Rule | Arms a leaf's best arm when |
|---|---|
| TODAY | mean > 0, >= 20 games (this is also the "20 games" minimum) |
| G50, G100 | mean > 0, >= 50 / 100 games |
| P80, P90, P95 | lower one-sided 80 / 90 / 95% bound > 0 after partial pooling (`variance.partial_pool`) over leaves of the same sport, market type and arm; game-clustered SEs; >= 20 games |
| P80G50 | P80 with >= 50 games |
| C90 | unpooled game-clustered lower 90% bound > 0 (shows what pooling adds) |
| BH10 | one-sided game-clustered p per arm, x4 for the arm choice, then Benjamini-Hochberg q 0.10 across leaves (`inference.benjamini_hochberg`) |

## Score (fixed now)
**S = true expected dollars per night from everything the rule arms, at $1 per distinct (contract, side), losses of false arms included; averaged over the +2c and +4c worlds.** Arming nothing scores 0.
The highest S wins; rules within one MC standard error are ranked by lower false-arm rate. S is picked on slates 1-20 and every rate for the chosen rules is reported from slates 21-40.
Also reported per rule: true leaves found (of 18), false leaves armed, false share of armed, true net per bet, leaves armed in the fair world. A rule with S < 0 is not recommended over arming nothing.

## Bets per game (best two rules)
All bets; at most one per game; one per market family per game; two per game. When capped, keep the leaf with the largest fit lower bound (known before the game). Report mean net a night and the
1-in-100 night at $1 a bet, in the +2c world and the fair world.

## Applying it to the real 113 (stored statistics only)
Stored mean and n per arm; the missing SE is the spread of that leaf-arm's mean across the fair-market maps (price-based, no outcome read). Stored means carry the fee of 2026-11 and are not re-priced.
Games a leaf needs for a true 2c = games x (SE x (z_alpha + z_80) / 0.02)^2, z_alpha from the recommended rule.

## Limits
Every outcome is simulated from prices. No real result is read, no judge sample spent, no pull. Challenger only, Kelly 0, serving map untouched.
