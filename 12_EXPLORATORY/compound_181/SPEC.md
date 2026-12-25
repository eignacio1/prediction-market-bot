# W181.4 SPEC: do matchup facts say more in combination than one at a time? (DRAFT pre-registration)

## Expert sheet
- Discipline: interaction effects. "Combination" = the part of a tree's fit that no sum of one-fact effects gives; "miss" z = (actual - price mean) / price sd.
- Method: additive ridge on binned facts, then strongly shrunk boosted trees (depth 2-4) on what is left (GA2M / EBM staging; arXiv 2207.06950, KDD13 GA2M). Settings picked on a choose season, one version judged.
- Rejected: hand-cut leaves with a test per leaf (small samples, no neighbour sharing); one deep forest against nothing (cannot separate singles from combinations).
- Evidence: slope of (z - singles) on the combination correction, 95% by game, Holm over two sports; shuffled facts must find nothing. Reference class: 177.6 and 179.2, where single matchup facts earned little or nothing. Expected answer: small or nothing.
- Failures likely here: (1) a combination that is really a single fact cut finer; (2) a fact that knows the result (actual minutes, targets, rows chosen by playing); (3) power too low to see a learned pattern.
- Data: have 54,949 NBA and 24,882 NFL player games. Lack point-in-time NFL types before 2026 (proxy: the player's earlier games). NBA "who is out" is the injury/roster file the 180 build used.
- Web search 2026-12-25: nothing better for this question than staged additive-then-trees with held-out judging (https://arxiv.org/pdf/2207.06950, https://microsoft.com/en-us/research/wp-content/uploads/2017/06/kdd13.pdf, https://arxiv.org/pdf/2302.04081).

## Question
Does the third model (combinations) beat the second (single facts) on the held-out season? Nothing else is judged.

## Rows, price, seasons
| Sport | Rows | Price mean | Price sd | Fit | Choose | Judge (once) |
|---|---|---|---|---|---|---|
| NBA | rows180.pkl (w180-1 cache, read only) | v2_{points, rebounds, assists, threes} | negative binomial with `size(r, sd_min, min_if)` | 2023-24 | 2024-25 | 2025-26 |
| NFL | nfl_player_179/yardstick_rows.csv.gz | new_{rec, recyd, rushyd, passyd}, in-scope positions only | sd^2 = c + a*mu + b*mu^2 per stat (all >= 0), fit on fit seasons | 2022-23 | 2024 | 2025 and 2026 before 2026-11-01 |

The price was fit on NBA 2023-25 and NFL 2021-24, so fit and choose rows are in-sample for the price and judge rows are not. Judge seasons were read by earlier waves: held out of this fit, not unseen. No game on or after 2026-11-01. NHL and MLB are left out: no saved player rows on this Mac.

## Facts (all known before the start; 12 a sport)
NBA: role (G/F/C); shot-diet type; minutes a game so far; last-5 minus season minutes; teammate minutes out; same-role minutes out; number of stars out; opponent profile for that stat; home; own rest days; opponent rest days; games played this season.

NFL: position; depth rank by earlier usage; depth of target (earlier games); share of own work that is rushing (earlier games); teammate out; opponent allowed for that stat (earlier games, shrunk to league); game spread from the team's side; game total; home; rest days; roofed stadium; not the team's usual quarterback.

Spread and total are the game's closing line from nflverse, public before kickoff. No Kalshi price is an input. No opponent defensive-anchor type is used and H-DEPTH-PAM-5's table is not read.

## Models (per sport; every model is fit per stat, with the same 12 facts)
- M0: a level shift per stat (in every model).
- M1, single facts: ridge on each fact's bins (up to 5), penalty from {10, 30, 100, 300, 1000}; then boosted one-split trees on what is left (learning rate 0.05, minimum leaf {200, 500}, rounds {0..250 by 25}).
- M2: M1 + boosted trees of depth {2,3,4} on M1's residual (learning rate 0.05, minimum leaf {200, 500}, rounds {25..250 by 25}). At least 25 rounds, so the judge always has a correction to read.
- Settings are picked on the choose season, one set per sport over its stats; then M1 and M2 are refit on fit + choose.
- Correction d = M2 - M1.

## Judge
beta in z - M1 = a_stat + beta*d, on the judge rows, 95% interval clustered by game, Holm over the two sports. Pass for a sport: beta's corrected interval above zero AND the shuffle check finds nothing. Reported beside it, never the judge: per-stat beta, squared-error gain, log loss at real line heights (price, price+M1, price+M2).

## Size worth having, and what can be seen
Worth having: 1c on the quotes it touches (0.025 sd at a line near the mean). Before the judge outcomes are read, `power.py` prints for each sport's own rows the chance of finding a planted three-fact pattern, learned by the whole pipeline, at 0.5c, 1c, 2c and 3c. A "no" closes only effects at or above the size found 80% of the time.

## Shuffle check
Changes made before any model was fit (same day): per-stat fitting and the one-split step in M1, so a single fact cut finer or differing by stat is not counted as a combination; a constant in the NFL sd. The planted pattern is on fact-shuffled rows (game clustering kept), rms size over all rows as in `power_compound.py`, 10 runs a size.

Speed change, also before any judge run: one timing run per sport on fact-shuffled, planted rows took 5 minutes together, so learning rate went from 0.02 to 0.05, rounds to at most 250, and power runs from 20 to 10 a size.

20 runs: fact vectors permuted among players of the same date and stat in all seasons, whole pipeline refit, judged the same way. Expect about 1 in 40 above zero.

## Naming and wiring
Only for a sport that passes: the tree leaves as sentences, size in cents, share of quotes touched, sign in each earlier season, Kalshi's last pre-game price beside it, and `decision_trees/compound.py` (OFF). If nothing passes: no module; the result carries a doctrine-draft paragraph for Earl to rule on. Versions tried are listed in the result with their number.

## Power, read before judging (POWER.json, 10 runs a size)
| Planted size | 0.5c | 1c | 2c | 3c |
|---|---|---|---|---|
| NBA found | 0.6 | 0.6 | 0.9 | 1.0 |
| NFL found | 0.0 | 0.0 | 0.1 | 0.5 |

A "no" on NBA closes only three-fact patterns of 2c or more. A "no" on NFL closes nothing up to 3c. Ten runs a size is coarse.
