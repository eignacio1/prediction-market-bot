# W173.7: how many of the map's armed leaves would luck have given us?

**Last reviewed:** 2026-12-23. EXPLORATORY. Every outcome is simulated from market prices; no real result was read and no
judge sample was spent. Nothing changed on the box, in the serving map, or in any order. Spec (committed first): `SPEC.md`.

## One page

**All of them.** In a market that is exactly right, today's map-building rule arms **123.5 leaves on average (90% of runs:
111 to 136)**. The real map arms **113**. The luck maps claim +3.3c a bet on their armed leaves (row-weighted +2.3c); the
real map claims +2.5c (row-weighted +1.7c). The real map cannot be told apart from luck on its fit numbers. That does not
prove every one of its leaves is empty. It means the map is no evidence that any of them is real.

| | Today's rule | Single-leaf 90% bound (runner-up) | **False-discovery control at 10% (recommended)** |
|---|---|---|---|
| Leaves armed in a fair market (all false) | 123.5 | 21.8 | **0.33** (24% of maps arm at least one) |
| True +2c leaves found, of 18 planted | 11.2 | 4.7 | **0.21** |
| False leaves armed beside them | 115.4 | 20.5 | **0.32** |
| True +4c leaves found, of 18 | 13.9 | 8.5 | **1.06** |
| True net per bet, +2c world | -1.6c | -0.9c | **+0.4c** |
| Score: dollars a night at $1 a bet, average of the +2c and +4c worlds | -6.73 | -0.16 | **+0.14** |
| Of the real 113, leaves that pass on their stored fit numbers | 113 | 7 | **0** |
| Bets a night left | 462 | 24 | **0** |

Figures are from the 20 slates the rule was not chosen on (the fair-world rows too). The same rule ranks first at half and
at double the same-game correlation.

**The recommended rule is, in practice, "arm nothing on this much data."** It wins because every other rule loses more on
its false leaves (fee plus half the spread, about 2c a bet) than it earns on the true ones. It finds almost nothing either:
1% of true 2c leaves.

**Games a leaf needs before a true 2c can be told from luck (80% of the time):** median leaf today has **58 games**.

| Sport | Leaf tested alone (90% one-sided) | Leaf searched for inside a 176-leaf tree (the recommended rule) |
|---|---|---|
| MLB | 710 | 3,040 |
| NFL | 980 | 4,210 |
| NBA | 1,190 | 5,090 |
| NHL | 1,530 | 6,550 |
| **All** | **1,100** | **4,730** |

No leaf of the 113 has enough, under either column. **For every future tree:** fewer, wider leaves, or a prior from
history that carries the weight. Splitting 535 games into 365 leaves cannot find 2c.

**Bets per game: one.** A limit does not improve a bet (net per bet is the same); it shrinks the bad night.

| Night of 16 games, $1 a bet, +2c world, runner-up rule | Bets | Mean net | 1-in-100 night |
|---|---|---|---|
| All bets | 82 | -$0.63 | -$10.28 |
| **At most one per game** | 15 | -$0.12 | -$4.11 |
| One per market family per game | 33 | -$0.28 | -$6.17 |
| Two per game | 30 | -$0.20 | -$6.35 |

Under the recommended rule the limit hardly binds (2.4 bets a night, mean +$0.02, 1-in-100 night -$1.54; with one per game
1.3 bets, +$0.01, -$1.50).

## Every rule, main run (all 40 slates, 2,000 maps a world)

| Rule | Fair: armed [5th, 95th] | +2c: true found / false | +4c: true found / false | $/night fair | $/night +2c | $/night +4c |
|---|---|---|---|---|---|---|
| TODAY (mean > 0, 60 rows, 20 games) | 123.5 [111, 136] | 11.2 / 115.5 | 14.0 / 114.0 | -9.20 | -7.53 | -5.81 |
| G50 | 76.0 [65, 87] | 8.0 / 70.9 | 10.0 / 69.8 | -7.38 | -5.93 | -4.43 |
| G100 | 18.9 [12, 26] | 2.5 / 17.5 | 3.0 / 17.2 | -2.15 | -1.61 | -1.07 |
| P80 (the header's pooled 80% bound) | 34.6 [4, 71] | 2.6 / 32.9 | 5.2 / 31.7 | -2.39 | -2.04 | -1.03 |
| P90 | 23.5 [1, 58] | 1.7 / 21.9 | 3.8 / 20.6 | -1.60 | -1.33 | -0.52 |
| P95 | 17.0 [0, 45] | 1.2 / 15.5 | 2.8 / 14.1 | -1.15 | -0.93 | -0.27 |
| P80G50 | 18.6 [1, 44] | 1.9 / 17.8 | 4.2 / 17.3 | -1.77 | -1.47 | -0.54 |
| C90 (unpooled 90%) | 21.6 [13, 32] | 4.8 / 20.4 | 8.7 / 20.2 | -1.38 | -0.79 | +0.57 |
| **BH10** | 0.3 [0, 2] | 0.22 / 0.3 | 1.14 / 0.4 | -0.01 | +0.01 | +0.28 |

Dollars are at $1 a bet, scaled so the serving map's 113 leaves bet 462 a night (W173.5's count); the simulator counts
repeat quotes of one strike and would say about twice that.

**The header's tree rule (pooled 80% bound) is not enough on its own:** it arms 35 false leaves in a fair market, anywhere
from 4 to 71, and passes 2 of the real 113 (7 bets a night).

## Same-game dependence

| Run | Mean latent correlation, two contracts of one game | TODAY fair: armed | Best rule | BH10 score ($/night) |
|---|---|---|---|---|
| Half | 0.30 | 118 | BH10 | +0.20 |
| Measured (main) | 0.60 | 123.5 | BH10 | +0.14 |
| Double (capped) | 1.00 | 127 | BH10 | +0.12 |

Doubling 0.60 is not possible, so "double" is the worst case: every contract of a game settles on one number.

## Method, why, and what was checked

- M4 (false discovery) and M10 (backtest overfitting): the real `route` procedure is re-run on fair markets, so the search
  itself is inside the false-alarm count. The rule is chosen on 20 slates and reported on the other 20.
- M6: rows of a game share a margin factor and a total factor; standard errors cluster by game.
- M1: the pooled bounds use `variance.partial_pool`. Fees: `money.fee` at today's schedule.
- `check_route.py`: on 5 simulated datasets the simulator's vectorised arming matches `retro_route.route` on every leaf.
- `bet_rules.py`: the rules, the games-needed formula and the per-game limit, with 7 hand-built tests.

## Not verified

- The real 113 are judged on stored fit means charged the old fee (2026-11). Re-pricing was not done.
- Games per arm are not stored; the leaf's games stand in. Each real leaf's standard error comes from the simulation.
- The 30% held-out half of the map was not simulated.
- MODEL_FADE is an uninformative coin here. A model with real information behaves differently.
- A planted advantage is a whole leaf +2c or +4c. A smaller pocket inside a leaf would be harder to find.
- BH10's 10% is nominal. With about 58 games a leaf it armed something in 24% of fair maps.
- The bets-per-game table assumes 16 games a night (NBA, NFL, NHL, 11-06 to 12-22) drawn at random.
- Price ladders are this season's rows; NFL's 6h ladders are thin (about 9 games) and fall back to a pool.

## Run

```
PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/check_route.py 5
PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/run.py base    # then: half, double
PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/apply.py
PYTHONPATH=src python3 -m pytest 12_EXPLORATORY/bet_selectivity -q
```
