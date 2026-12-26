# W183.2: the choices of every game-line cell. SPEC, fixed before any table or score

## Expert sheet
1. Discipline: hierarchical (multilevel) modelling of many thin markets, choosing an action per cell from logged prices (M4, M5).
2. Terms: *excess* = side x (result - mid) for the side an arm takes (0 if the price is right); *net* = excess - half spread - fee; *B* = share a child keeps of its own mean.
3. Method: nested empirical-Bayes partial pooling of excess, game-clustered errors. Rejected: one tree for all cells (one rule dressed as sharing); Stan (no gain worth the dependency).
4. Evidence: held-out whole games, miss of the estimates against alone and against zero excess, by sport. Returns of chosen arms reported, not the verdict.
5. Reference class: `connection_182/pilot_share.py` (3.24c vs 4.28 alone, 3.96 zero); W174.1 (price and time alone pay nothing at the ask).
6. Likely failures: rungs and bands of one game counted as independent (shared errors shrink too little); our price leaking the game; past and live price built differently.
7. Have: 2025-26 rows NBA, NFL; our walk-forward prices. Lack: NFL moneyline / team-total rows (borrowed), NHL prices (re-pull), live "why".

## Population and seals
Last season only (2025-26); nothing dated 2026-11-01 or later is read or fits anything. All arms, the spread cells' fade arm included, use last
season's rows only (H-POOLED-1). One row per game x market x line x time. Times: 24h = T1, 6h = T2, 1h (NHL: at start) = T3.

## Our price (never saw its game)
- NBA: `nba_joined_run/season_table.csv.gz` `eng_margin`, `eng_total` for 2025-26 (coefficients fitted on 2022-23..2024-25). Normal margin / total /
  team score, spreads of error from the three earlier seasons.
- NFL: `nfl_rating_180/judge_games.csv` (walk-forward). Normal, spread of error from 2024.
- NHL: `yardstick.csv.gz` rates (leave one season out) plus `joined_shift.npz` shifts, priced by the engine's own score grid.
- `gap` = our p - mid. `gap_se` = 0.15 x normal density at probit(our p): a declared width (0.15 sd of the game's mean), not a measured one. No cut uses it.

## Questions (`one_machine.QUESTIONS`)
price, spread, move, hours, gap, gap_se, ladder_gap (this mid minus the line a probit fit of the OTHER lines of the same market and game implies;
the moneyline uses the spread ladder at 0), why (`personnel` / `none` where the row has it, else unanswered). No past `book_gap`.

## Leaves: one family, few and wide, declared
gap {below -0.03, within, above +0.03} x other lines {agree |ladder_gap| < 0.02, disagree} = 6, then `lines unknown` per gap (3), then
`gap unknown` (1). `why` is reported as a side test (held-out miss with and without a personnel cut) and is not a leaf.

## Sharing
Per arm, on excess: all sports x leaf -> sport x leaf -> sport and market x leaf -> cell (band) x leaf. Each child = parent + B x (own - parent),
B = tau2 / (tau2 + se2); tau2 by method of moments per level and arm; se clustered by game. Above the top level the prior is zero excess.
How far a cell may move: B, and not at all under 20 games in the leaf. A market with no rows gets its sport's estimate, marked `borrowed`.

## Pick
net = shrunk excess - mean cost in the leaf (for a borrowed or empty cell, the parent's cost). Pick the arm with the highest net only if net > its
posterior se; else NO_BET. All five arms are listed in every leaf; an arm with no rows at that price is null.

## Judge, once
40 random halves of whole games: fit on one, miss on the other (rms over cell x leaf x arm, weighted by held-out rows, cells with 8+ games).
Alone = the cell's own mean (0 if none); sharing; zero. A sport is kept only if sharing is below both; a sport not kept gets NO_BET in every leaf
and the file says so. Also reported: held-out net of the chosen arm (new, old map, no bet) by arm.
"Choices that answer to our price": leaves whose `when` reads gap, and the count of 200 real rows whose pick changes when our price moves 3 points.
