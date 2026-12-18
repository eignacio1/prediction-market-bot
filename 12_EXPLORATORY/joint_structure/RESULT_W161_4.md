# W161.4: joint structure atlas and versioned corrections (NBA, NHL, NFL), realised vs the draws. REPORT; no verdict on money.

**Last reviewed:** 2026-12-17. Challenger only: serving prices, routing, orders and sizing unchanged; nothing installed or switched on. Scripts in this folder, numbers in `result_*.json`.

## Method (what is compared, and why this metric)
- **Statistic:** the Gaussian-copula (normal-score) correlation. Realised: z = Phi^-1(randomised PIT of the realised value inside THE GAME'S OWN draws), correlated across units. Draws: the draws' own normal scores inside the game, averaged over the same units.
  Both sides read the draws' marginals, so a level error moves neither. **Both sides use the same randomised PIT.** A first pass compared a randomised realised PIT with mid-rank draw scores; on 0/1/2-count stats that
  alone moved the NHL skater gap from +0.03 to +0.10 and a toy Poisson pair from 0.59 to 0.78. Every number below is jittered on both sides; the mid-rank run is discarded.
- **Price impact (c):** change in a typical 2-leg same-game parlay price (legs "stat >= rounded mean") if the draws' dependence were the realised one: (rho_real - rho_draws) x phi(z1) phi(z2), the Gaussian-copula derivative at the legs' own marginals, first order. Ranked by this, not by correlation size.
- **Parlay-lift error (c):** mean over units of (draws' 2-leg covariance) - (realised covariance), the realised one being (1[A]-p1)(1[B]-p2) so a marginal miss cancels. Game-clustered 90% intervals (1,000 resamples).
- **Data:** NBA 2025-26 regular season 2025-11-01 .. 2026-04-12, 1,155 games (train < 2026-02-11 ET: 727; held out: 428), means model and PAM ridge fitted before 2026-02-11 as in W160.2-A, top 5 players by expected minutes per team, DNP legs dropped. NHL 2025-26 regular season, 1,309 games (3 skipped, lineup < 12 skaters), engine fitted on 2022-24, skater lineup = last-10 box lines (expected, not tonight's), top 8 by ice time. NFL REG 2022-25 (1,195 team-games; held out 2024-25: 601). Every game tipped before 2026-11-06T01:03Z; no frozen test, ledger or forward row read.

## 1. The atlas, ranked by price impact (base layers, all admissible games)
| Sport | Pair | Units | rho realised [90%] | rho draws | gap (draws - real) [90%] | Price impact c | Parlay-lift err c |
|---|---|---|---|---|---|---|---|
| NFL | QB pass yds x WR1 rec yds (**layer-disabled stat**) | 1,195 | +0.381 [+0.337, +0.423] | +0.028 | -0.353 [-0.394, -0.309] | 5.21 | -8.01 |
| NFL | QB completions x WR1 receptions | 1,195 | +0.348 [+0.305, +0.394] | +0.031 | -0.317 [-0.363, -0.274] | 5.01 | -6.11 |
| NFL | QB attempts x WR1 receptions | 1,195 | +0.292 [+0.244, +0.337] | +0.021 | -0.271 [-0.315, -0.224] | 4.27 | -5.07 |
| NBA | rebounds x assists, same player | 9,647 | +0.192 [+0.176, +0.208] | +0.047 | -0.145 [-0.161, -0.129] | 2.22 | -2.62 |
| NBA | points x rebounds, same player | 9,647 | +0.231 [+0.214, +0.247] | +0.118 | -0.113 [-0.129, -0.096] | 1.77 | -2.41 |
| NFL | RB1 carries x own margin | 1,195 | +0.290 [+0.247, +0.333] | +0.183 | -0.107 [-0.150, -0.064] | 1.62 | -1.01 |
| NBA | teammates' points, top 2 | 2,279 | +0.001 [-0.032, +0.036] | -0.100 | -0.101 [-0.136, -0.068] | 1.61 | -3.96 |
| NHL | home x away regulation goals | 1,309 | -0.047 [-0.090, -0.005] | +0.033 | +0.079 [+0.038, +0.123] | 1.20 | n/a |
| NFL | RB1 carries x own points | 1,195 | +0.210 [+0.167, +0.255] | +0.136 | -0.074 [-0.120, -0.030] | 1.16 | -0.19 |
| NBA | points x assists, same player | 9,647 | +0.139 [+0.122, +0.156] | +0.071 | -0.068 [-0.085, -0.052] | 1.06 | -1.93 |
| NBA | player points x own team points | 9,647 | +0.188 [+0.172, +0.203] | +0.253 | +0.065 [+0.050, +0.081] | 1.03 | +1.31 |
| NFL | QB attempts x RB1 carries | 1,195 | -0.088 [-0.136, -0.038] | -0.027 | +0.062 [+0.012, +0.110] | 0.97 | +0.82 |
| NFL | WR1 receptions x own points | 1,195 | +0.140 [+0.098, +0.186] | +0.082 | -0.058 [-0.103, -0.016] | 0.92 | -0.33 |
| NBA | teammates' points, all pairs | 16,265 | -0.020 [-0.032, -0.007] | -0.071 | -0.051 [-0.064, -0.039] | 0.81 | -1.79 |
| NHL | team goals, P2 x P3 | 2,618 | +0.042 [+0.009, +0.072] | -0.008 | -0.050 [-0.080, -0.017] | 0.68 | n/a |
| NHL | team goals, P1 x P2 | 2,618 | -0.046 [-0.079, -0.012] | -0.007 | +0.039 [+0.005, +0.072] | 0.57 | n/a |
| NBA | margin x total | 1,155 | +0.029 [-0.016, +0.076] | -0.000 | -0.029 [-0.076, +0.016] | 0.42 | -0.76 |
| NBA | points x threes, same player | 9,647 | +0.578 [+0.566, +0.591] | +0.548 | -0.030 [-0.042, -0.018] | 0.42 | -0.88 |
| NHL | skater points x own team goals | 20,944 | +0.337 [+0.326, +0.347] | +0.364 | +0.027 [+0.017, +0.037] | 0.39 | n/a |
| NHL | skater goals x own team goals | 20,944 | +0.164 [+0.154, +0.174] | +0.177 | +0.014 [+0.004, +0.024] | 0.13 | n/a |
| NHL | teammates' points | 73,304 | +0.097 [+0.089, +0.105] | +0.105 | +0.009 [+0.001, +0.017] | 0.13 | n/a |
Remaining NFL rows (QB attempts x own points, WR1 receptions x own points: within noise) in `result_atlas_nfl_2022_25_base.json`. NHL has no parlay-lift column: its units carry no realised legs (not built).

**Reading.** (1) W160.2-A's "draws overshoot points x threes by 0.088" is a Pearson number on the top 3 players; in the copula metric on the top 5 the draws sit **below** realised (0.548 vs 0.578, 0.4c). It is not the pair that matters.
(2) The pairs that move parlay prices are the ones the layers do not link at all: **NFL QB x receiver (4-5c), NBA rebounds x assists and points x rebounds (2c)**. (3) The NHL skater layer is already within 0.03 of realised; the NHL gaps that matter
(home x away goals sign wrong, period 2 x 3 and 1 x 2) sit in `board_draws_v1` / `goals.py`, not in the player layer, so they are filed, not fixed (not my files).
(4) NFL yardage legs are DISABLED in the frozen artifact (gate failed), so QB x receiver yardage parlays are unpriced today; the dependence is measured anyway for when they are enabled.

## 2. The corrections (selectable by id; default unchanged)
| Id | Where | What | Status |
|---|---|---|---|
| `w161_4_nba_a` | `nba_engine/joint.py` `VERSIONS`; `board_draws_nba.build_game_draws(..., joint_version=)`, `BoardDrawsCache(model, joint_version)` | Gaussian copula on each player's (points, rebounds, assists), targets (0.273, 0.165, 0.207) calibrated on 130 train games; each player's rebound / assist draws are **permuted**, points / threes / team scores untouched | **Published, held out, marginals identical by construction** |
| `w161_4_nfl_a` | `nfl_engine/player_layer.py` `PASS_FACTOR_VERSIONS`, `factor_nodes`, `player_leg_prob(..., z=)` | one mean-one log-normal passing-volume factor per team-game (sd 0.30) shared by QB attempts / completions / yards and the receiver's catches / yards; 9-node Gauss-Hermite | **Published but NOT wired**: the combo pricer must sum over the nodes (not my file); see "not verified" |
| (none) | `nhl_engine/player_layer_v1.py` `s_share` | per-draw, per-skater log-normal on scoring weights (0.8) | **No id: hypothesis closed (H-W161.4-NHL-SHARE, parked for R&D).** Closed the skater gaps but worsened skater-leg Brier +0.0010 [+0.0006, +0.0014] |
Also closed (hypothesis closed: H-W161.4-NBA-LATENT, parked for R&D): **latent-scale refit of the NBA layer** (s_min, s_use, s_reb, ... fitted on the atlas gaps, loss 0.228 -> 0.033): it closed the same gaps but worsened every stat's marginal Brier on the 428 held-out games (corrected minus base: points +0.0050 [+0.0041, +0.0060], rebounds +0.0063 [+0.0051, +0.0073], assists +0.0038 [+0.0030, +0.0046], threes +0.0018 [+0.0014, +0.0022]; params in `result_fit_nba_latent_scales_CLOSED_marginals_worse.json`; that run's report file was overwritten by the next, the figures are from its console output). Caveat: that fit used mid-rank draw scores, so its targets were biased; the closure rests on the marginal result, which does not depend on the targets, and a later re-fit under the jittered metric with a Brier hinge still settled at +0.002. A weighted guard on the PIT spread did not prevent it; a Brier hinge in the objective still settled at +0.002. Reordering draws (copula) is the tool that cannot move a marginal.

## 3. Held-out reports
**NBA `w161_4_nba_a`**, 428 games tipping 2026-02-11 .. 2026-04-12 ET (fitted before), 41,928 player legs (points +-4, rest +-1 around the rounded mean):
| Pair | rho realised | draws base | draws new | Parlay-lift err c base [90%] | new [90%] |
|---|---|---|---|---|---|
| rebounds x assists | +0.197 | +0.046 | +0.193 | -2.16 [-2.85, -1.49] | **+0.30 [-0.39, +0.97]** (spans 0) |
| points x assists | +0.151 | +0.070 | +0.157 | -1.49 [-2.16, -0.85] | **-0.03 [-0.70, +0.61]** (spans 0) |
| points x rebounds | +0.218 | +0.116 | +0.266 | -1.36 [-2.09, -0.70] | +1.10 [+0.38, +1.77] (overshoots; the train window read 0.26) |
| points x threes, player x team, teammates, margin x total | | unchanged | unchanged | not touched | not touched |
- **Marginal Brier, corrected minus base: 0.0000 on points, rebounds, assists, threes and all (n = 41,928 legs, 428 games); interval [0, 0].** The two arrays are the same multiset per player (tested), so every threshold price is identical.
- **Team scores byte-identical**, so moneyline / spread / total / team total cannot move (checked on all 428 games and tested).
- Not fixed in this version: player points x team points (draws +0.251 vs +0.150: +1.88c [+1.09, +2.64]), teammates' points (draws -0.068 vs -0.023: -1.48c [-2.09, -0.90]; top 2: -3.28c [-4.76, -1.87]): the copula leaves points alone to keep the team's points split; a points-layer fix needs a latent change that failed the marginal bar above. Open.
**NFL `w161_4_nfl_a`**, s = 0.30 chosen on 2022-23 (QB att x WR1 rec draws 0.325 at 0.35, 0.263 at 0.25 against realised 0.32 on that window), held out 2024-25 (601 team-games, proxy board):
QB attempts x WR1 receptions lift error **-4.90 [-6.53, -3.31] -> +0.26 [-1.24, +1.86]c**; completions x WR1 receptions -6.39 [-7.88, -4.78] -> -0.35 [-1.78, +1.28]; QB attempts x RB1 carries +1.23 -> +2.01c (unfixed, not modelled).
Marginal Brier base -> 0.30 (means, **no interval computed**): QB attempts 0.2427 -> 0.2446 (+0.0019), completions 0.2377 -> 0.2397, WR1 receptions 0.2076 -> 0.2003 (-0.0073), receiver yards 0.2072 -> 0.2058. Mixed: receivers' marginals improve (the base layer's reception law is too narrow), the QB's get slightly worse. Milder s (0.20 / 0.25) give the same QB cost (+0.0012 / +0.0011) with a smaller lift fix, so the QB cost is not the factor's size alone. Treat as a candidate, not as proven marginal-safe.
**Proxy and gaps:** board = N(spread_line, 13.5) x N(total_line, 13.0) points (the real `board_v2` was not run: no quote history locally), rate = trailing 8-game mean (not the layer's shrunk recency rate). They set levels, not the question (is there a teammate dependence the game draw cannot carry), but a re-run on the real board is TO RUN.

## 4. Anchored draws: NOT run
161.2 (`board_draws/anchor.py`, `quotes.py`) had not pushed when this block ran (origin/main e4a45a5, 2026-12-17). `atlas_nba.py` / `report_nba.py` carry the hook (`--anchor` calls `anchor()` and passes the weights through the weighted PIT / weighted correlation; with no 161.2 module it falls back to uniform weights and says `anchor_unavailable_stub_uniform` in the row). The repeat is TO RUN once 161.2 lands; the `quotes_at([], ...)` ticker list in `anchor_weights` must be wired to the game's tickers then.

## 5. Stretch: same-night cross-game dependence (expected ~0) -> `result_stretch_crossgame.json`
| | pairs of games on one ET date | margin x margin [90%] | total x total [90%] | margin x total (cross) |
|---|---|---|---|---|
| NBA | 4,319 pairs, 154 dates | -0.012 [-0.039, +0.018] | **+0.045 [+0.015, +0.077]** | -0.008 [-0.033, +0.015] |
| NHL | 5,792 pairs, 167 dates | -0.000 [-0.026, +0.030] | +0.002 [-0.017, +0.021] | -0.002 [-0.019, +0.017] |
Multigame pricing as a product of per-game joints is supported for margins and for NHL. NBA totals correlate +0.045 across games on one night (the draws' means carry no night-level scoring shift): about 0.7c on a two-game totals parlay (0.045 x 0.159). Small; filed (GG).

## 6. Which parlay families are priced from corrected structure now
**None in service.** `w161_4_nba_a` is selectable in the board builders (`joint_version=`), so an NBA same-game parlay with two stats of one player (rebounds x assists, points x rebounds, points x assists) priced from a board built with that id is priced from corrected structure; no producer (161.3) passes the id yet and the default stays `base`. NFL: no parlay is priced from corrected structure until the combo pricer integrates over `factor_nodes`.
