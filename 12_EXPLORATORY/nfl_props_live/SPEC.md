# W175.1 SPEC — NFL player cells: from price to a settled, scored row

Written before any code, pull or score.

## Expert sheet
Role: player-prop trader at a sportsbook. I reject a "live" cell that has a price but no arm, no settlement and no count of the players it missed.

- A scorer price is a usage share times a team's expected touchdowns. The game spread and total fix the team number; the player share is the
  model's only real input (METHODS M2: shrunk usage shares). Standard practice starts from implied team totals and de-vigged prices
  (search 12-23: covers.com, oddsshopper.com; no source gave a tested Poisson or calibration method, so ours is measured here).
- One rung per player: tilting to that contract's own mid returns the market's price and tests nothing.
- Who pays (M7): a YES scorer buyer pays the ask on a longshot (W174.2: -1.75c at the ask). A gap against the mid can vanish at the ask, so
  every candidate arm is logged with the price it would really pay.
- A did-not-play contract settles at a fair value, not zero. Settle on the paid value.
- What would make me reject the work: silent player drops; a band that never matches NFL kickoffs; rows nobody reads (M14: the settle step
  and the pre-registered reader must accept the writer's rows).

## 1. TD price
Population: 2025 NFL rows of `12_EXPLORATORY/scorer_props/rows.csv` (used for the SHAPE of the price only, never to pick an arm).
Variants, each P(touchdowns >= 1) from the player draws:
- `raw`: engine draws with no market anchor.
- `anchored`: the board's `nfl_game_draws`, anchored on the game spread and total only.
- `mid`: the contract's (bid+ask)/2.
Point in time: roster strictly before the game's week; weather and matchup neutral; lines are nflverse closing `spread_line` / `total_line`
(taken at kickoff, up to 65 minutes after the quote: a small advantage to the engine, stated in the result).
Split: games ordered by (start, game id), alternate fit / judge. A two-number logit calibration of each engine variant is fitted on FIT games
only and judged as a fourth and fifth variant. Score: log loss on JUDGE games, paired differences, game-cluster bootstrap.
Route rule: the engine variant with the lowest judge log loss becomes the one TD row in ROUTES, status `provisional` whatever the gap to the
mid, never a tilt to the TD mid. Players the draws do not carry are counted and left out of the score.

## 2. The row
Every NFL prop row carries: yes_bid, yes_ask, mid, the shape price, band (or `band_reason`), `arm`, `arm_reason`, `candidate_arms`.
**Arm rule: `NO_BET` unless a tested rule allows a bet. No rule is tested on NFL props, so every row is `NO_BET` / `no_tested_rule`.**
Candidate arms, logged beside it, each with its side and the price it would pay:
- `ride`: the side the market favours (mid above 0.5 is YES, below is NO), at that side's ask.
- `fade`: the other side, at its ask.
- `model`: the side where the shape price is above the mid (YES) or below it (NO), at that side's ask; absent when no shape price or equal.
- `rest`: a bid resting on the `model` side at that side's current bid; a fill is not assumed.
A one-sided or missing quote leaves the candidate's price null with a reason. Every open contract is either a row or a counted reason.

## 3. Settle
Player rows settle on the market's settlement VALUE (a did-not-play contract at what it paid). The shared `classify` is not changed. The step
prints counts per stat and band only; no outcome of a game on or after 2026-11-01 is aggregated or read by this block.

## 4. Cells
The twelve (anytime TD, receiving yards, receptions, rushing yards x T1, T2, T3) are promoted by a patch file the window applies after the
first rows exist. A stat that cannot be priced is logged as no bet with the reason and its cells stay unbuilt.
