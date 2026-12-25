# W178.1: a team rating that moves with the season

**Status: challenger, ships OFF, Kelly 0.** Backward and exploratory: seasons 2022-23 to 2025-26, no 2026-27 score used to fit, choose or judge.
Method and the one declared version: `SPEC.md` (committed before any code).

## Pass-rule line

**PASS. F-all changes margin squared error by -2.11 [-3.65, -0.64] on 3,642 games (2022-23 to 2024-25), below zero in 3 of 3 seasons
(-1.70 / -2.43 / -2.21). The pilot's `l25` is -1.37. F-all ships.**

- It is **not** shown to be better than `l25`: paired, F-all minus `l25` is -0.75 [-2.00, +0.51], and 2024-25 is a tie (+0.02).
  F-all ships because the SPEC said a pass with a larger drop than `l25` ships, not because the gap is established.
- In points this is small: about 0.07 points of root-mean-square error on a miss of about 14.5.
- The repo's `quant/inference.py cluster_bootstrap` on the written `shift.csv.gz` gives -2.11 [-3.64, -0.55]: same verdict.
- The pilot had already compared about eight versions on these seasons. The ideas here were chosen after seeing that.

## Reproduction of the pilot

`l25` on late games: -1.86 [-3.81, +0.05]. On all games, weights from the other seasons: -1.37 [-2.47, -0.33]. Both came back.

## Every version tried

Change in margin squared error against no shift (negative is better). Settings and coefficients always from other seasons.

| Version | 2023-2025 (n 3,642) | By season | Late games (n 1,380) | 2025-26, seen before (n 1,213) |
|---|---|---|---|---|
| `l25` (pilot) | -1.37 [-2.47, -0.33] | -0.62 / -1.26 / -2.23 | -1.97 | -3.85 |
| exponential weighting (`asof_ew`) | -0.63 [-1.46, +0.17] | +0.10 / -0.58 / -1.39 | -1.02 | -3.00 |
| filter, no extras | -1.18 [-2.22, -0.17] | -0.51 / -1.44 / -1.58 | -1.88 | -5.22 |
| + (a) faster drift after the deadline | -1.25 [-2.32, -0.23] | -0.75 / -1.43 / -1.58 | -2.01 | -5.40 |
| + (b) three-point luck | -2.46 [-3.83, -1.09] | -1.70 / -2.14 / -3.53 | -2.57 | -5.04 |
| + (c) jump on a trade | -1.56 [-2.67, -0.51] | -1.37 / -1.14 / -2.16 | -2.55 | -5.50 |
| **F-all (judged)** | **-2.11 [-3.65, -0.64]** | -1.70 / -2.43 / -2.21 | -2.07 [-4.98, +0.79] | -4.52 [-7.12, -1.80] |

**What the ideas were worth, over the plain filter:** deadline drift about 0.1, trade jump about 0.4, shooting luck about 1.3.
Luck alone scored better on margin than all three together. It was not the declared version, so it does not ship. A forward test of
luck-only against F-all would be a new pre-registration.

The plain filter is no better than `l25`: the moving-rating machinery alone adds nothing over three lines. Luck is what it adds.

## Totals (reported, not required)

F-all: -16.46 [-21.28, -11.64] (-11.45 / -24.93 / -12.98); 2025-26 -12.32 [-21.44, -2.95]. Luck alone: -18.51. A league-wide level
correction alone is worth only -1.73, so most of the total gain is team-specific.

## 2025-26 beside Kalshi (seen before)

Root-mean-square error on the 896 games with a Kalshi price: Kalshi 14.224, F-all 14.686, `l25` 14.694, engine alone 14.86.
The shift closes about a quarter of the engine's gap to Kalshi; `l25` closes the same.

## The seven teams

Points against an average team, **as a move against the engine**, not a full rating. "Ours" is the shift's team part. "Kalshi" is a
least-squares team view of (Kalshi margin minus engine margin) over the previous 30 days.

| Team | 1 Feb ours / Kalshi | 1 Mar ours / Kalshi | 1 Apr ours / Kalshi |
|---|---|---|---|
| MIL | -2.7 / -3.0 | -2.0 / -6.1 | -2.7 / -3.8 |
| MEM | -0.5 / -2.3 | -0.9 / -4.3 | -1.6 / -4.5 |
| WAS | -0.6 / -3.9 | -2.0 / -5.1 | -2.5 / -6.3 |
| SAC | -0.6 / -1.4 | +1.8 / -3.2 | +0.2 / -6.0 |
| DAL | -0.3 / -1.2 | -1.7 / -2.0 | -2.7 / -4.8 |
| BKN | +0.9 / -1.1 | -0.9 / -1.5 | +0.7 / -4.2 |
| UTA | +0.6 / +1.5 | +1.6 / +1.7 | -1.6 / -4.8 |

The market moved much further than we did on these teams, mostly from 1 March. SAC is the clearest miss: we marked them up, Kalshi down.

## How long it takes to believe a 5-point change

Simulated with no noise at the fitted settings (a true step of 5 points, half on offence and half on defence).

| | Games to half (unscaled rating) | Days | Applied shift after 1 / 3 / 5 / 10 / 20 games |
|---|---|---|---|
| No trade | 14 | 26.5 | 0.11 / 0.31 / 0.50 / 0.88 / 1.56 |
| With a trade jump | 7 | 12 | 0.19 / 0.68 / 0.98 / 1.42 / 1.87 |

**By the SPEC's own definition (applied shift reaches 2.5) the answer is never.** The applied shift is 0.445 times the rating, so it tops
out near 2.2. The declared definition assumed a coefficient near 1. The table gives the rating's own speed beside what is applied.
The rating notices a trade in under two weeks; what reaches the line stays well under half the true change.

## Live function

`nba_engine/team_form.shift(home, away, game_date, as_of, inputs)`. Pure Python, no pandas or numpy.

- Equals the offline path on 50 random 2025-26 games: largest gap 0.0003 points (bar 0.05).
- Full-season call 0.16 s; peak 6.8 MB inside the call (bars: 5 s, 60 MB).
- On 88 games of 2026-27 before 11-01, the live ESPN parsers' player rows join: 1,983 of 1,983 with minutes and three-point attempts.
  No score was used.
- Live settings are fitted on 2022-23 to 2024-25 only.

**Contract for 178.4:** residual rows carry the **US** game date (the join to player rows is exact team and date). No player rows: the shift
still comes back, without luck or trade jumps, and `why` says so.

## Not verified

- The equality check builds `inputs` from the event store in the live parser's shape, not from a 2025-26 ESPN payload.
- Trade jumps are inferred from who appears for whom (waivers and buyouts count too). Not checked against a transaction list.
- **Settings are unstable across folds.** Three folds pick start spread 4, drift 0.6, deadline x4, jump 4; the fold scoring 2024-25 picks
  1, 0, x1, 2 with a margin coefficient of 1.24 against about 0.45-0.51. Several chosen values sit at a grid edge. The grid was not widened.
- Luck weight 0 (luck fully discounted) was chosen in every fold; no free throws, the box has no attempts.
- No forward evidence. Nothing is installed or switched on.

## Method, sources, failure modes

A scalar Kalman filter per team offence and defence on the engine's residual, every date predicted before it is updated (M2: out of sample,
point-in-time). Checked for: look-ahead (shooter and league rates use earlier dates only; a trade is known from the next date), double
counting of opponent strength (the input is the residual), seasons grading their own weights (leave-one-season-out).

Background: [dynamic state-space NBA team strength](https://static.uni-graz.at/fileadmin/_Persoenliche_Webseite/manner_hans/Publikationen/NBA_revision2.pdf),
[AR(1) Kalman team strength](https://openjournals.maastrichtuniversity.nl/Marble/article/view/613/428),
[time-varying strength, state-space](https://arxiv.org/pdf/1701.05976),
[noise in three-point shooting](https://thepowerrank.com/2020/07/28/predictability-vs-skill-in-sports-analytics-3-point-shooting/).
One search found no 2025 out-of-sample test of regressing shooting luck in a team rating.

## Run it

`python3 12_EXPLORATORY/nba_team_form/run.py <NBA event store raw dir>` (about 3 minutes), then `checks.py <raw> [box.json]`.
