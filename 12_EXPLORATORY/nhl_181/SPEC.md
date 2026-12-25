# W181.3 SPEC: NHL players and the shape of the game (challenger, everything OFF)

Written 2026-12-25, before any code, pull or score of this block. BET TEST: none.

## Expert sheet

1. Discipline: hockey player-count projection (hierarchical shrinkage, ageing, draft priors) and joint score modelling.
2. Terms: proven sample, partial pooling, ageing curve, draft capital, score effects, marginal-preserving tilt (iterative proportional fitting).
3. Chosen: season-weighted shrinkage plus a concentration exponent, fit on 2022-23..2024-25; joint shape by re-weighting the joint table with margins held. Rejected: a new bivariate count law, which moves every single price.
4. Evidence: log loss against the 180.5 version on 2025-26 + October 2026, 90% by game, four results corrected together; Kalshi price beside, never an input or the verdict.
5. Reference class: Schuckers et al. on ageing (arxiv.org/pdf/2110.14017), Berry, Reese, Larkey 1999 player curves; no published NHL draft-prior or home-away dependence method found (one search each, 2026-12-25).
6. Failure modes: (a) the star shortfall is minutes or allocation, not shrinkage; (b) a veteran missing from the store read as a rookie; (c) a link matched by moving single prices.
7. Data: have event store 2021-2026 (box, shifts, events) to 11-01; lack tonight's lines (use last games' shifts) and age / draft (public NHL API, 0.5 s apart).

## Baseline
`role_alone`: the player layer as shipped by 180.5 under `PM_NHL_PLAYER_USAGE` (position prior, role from shifts, measured unassisted share, shooting size x0.5).

## Step 1: reproduce
Star tiers by each side's even-strength minutes rank among forwards / defence, on role_alone, 2025-26 + October 2026: expected and realised points per game;
top 30 / middle / bottom by prior-season points per game; points lean against Kalshi's quotes. If the shortfall does not reproduce, the result says so first.

## Players: arms (fit 2022-23..2024-25 by summed goal + assist + point log loss)
- A stars: season weight on past counts w in {1, .7, .5, .3}; prior size multiplier in {.5, 1, 2}; concentration exponent on the rate multiplier in {1, 1.15, 1.3}; age adjustment on/off.
- B new players (under 40 games in the store and age 25 or under): position prior replaced by a prior by draft band (top 10, rest of round 1, rounds 2-3, later / undrafted) x forwards / defence, learned from fit-season first-40 games. Quotes touched are counted.
- C role speed (cut if short of time): power-play half-life in {.5, 1, 2, 4} games, apart from even strength.
- Comparator: one flat multiplier on role_alone's probabilities (a plain level shift).
One version is declared from the fit seasons (arm kept only if it lowers fit loss) and judged once. Every other variant tried is listed with its number.
2025-26 and October 2026 have been read twice before (180.5 and earlier): this is a third read, stated in the result.

## Shape (GG-2155)
Measured on the judge season (atlas style, normal-score correlation, 90% by game). Targets taken from 2022-23..2024-25 only.
- Home x away regulation goals: re-weight the engine's joint (home, away) table, both margins and the tie share held, until the correlation equals the fit-season value.
- Periods: inside each regulation goal count, re-weight the (P1, P2, P3) split with each period's margin held, to the fit-season P1xP2, P1xP3, P2xP3 values.
- "Every single price unchanged" means: each team's goals, each team's period goals and each player stat keep the same distribution. Game total, margin and winner depend on the link and will move; report by how much.
- Teammate and skater x team links: measured, not forced. If outside their range and only a change of single prices would fix them, say so.
Pass: home x away and the three period pairs inside the realised 90% range on the judge season. `refused_together` lifts only for pair kinds whose link is inside its range, and only on draws carrying the new shape's model id; goalie saves stay refused.

## Pass rule
Players: points and 2+ points clearly better (90% upper bound below zero after correction), goals not worse. Shape: the bar above. Reported separately.

## Switches
Players stay behind `PM_NHL_PLAYER_USAGE` (off everywhere today); shape behind new `PM_NHL_SHAPE_V2`, default OFF, byte-identical when off. New model id each. Memory of a full slate under 200 MB for the facts step, 300 MB total.
