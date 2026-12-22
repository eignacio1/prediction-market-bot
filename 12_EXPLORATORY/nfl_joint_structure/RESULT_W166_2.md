# W166.2: NFL same-game dependence atlas and `w166_2_nfl_a` (REPORT; challenger only, default `base` unchanged, Kelly 0)

Code: `atlas.py` (item 2), `fit.py` (item 3), numbers `result_atlas_2025_26.json`, `result_fit_w166_2_nfl_a.json`. Layer change: `nfl_engine/player_layer.py` (`JOINT_V2_SPECS`, `joint_v2_mu_alpha`, `joint_v2_nodes`), tests `tests/test_w166_2_nfl_joint.py`.

## 1. Box / RFQ answers (item 1): NOT DONE, TO RUN
`scripts/run_pot_of_gold.py`, `scripts/pot_of_gold_rfq_answers_read.py` and the keys `pot_of_gold_dry` / `pot_of_gold_rfq_answers_read` are **not on main**: they are in open PRs #817 / #827. A request toml for a key that main's `box_tasks.py` does not have cannot run, and no RFQ log exists on this machine. So: the RFQ answer table (sent / answered / latency / answered price vs ours), the dry-run peak RSS and errors, and the per-combo "our joint p vs their answer" table are **empty**. Nothing in this file says how often demo answers an RFQ. Order once #827 is merged: `pot_of_gold_rfq_answers_read`, then `pot_of_gold_dry` (one per push, outside 16Z-04Z).

## 2. Atlas, 2025 + 2026 to date (REG, all games with a final score; the layer was fitted on 2019-24, so all of it is out of sample)
683 team-games (387 of 2025, 296 of 2026 through week 15), game-clustered 90% bootstrap, W161.4's statistic (normal-score correlation, PIT inside the game's own draws). Price impact = change in a typical 2-leg same-game parlay price if the draws' dependence were the realised one; "lift error" = the draws' mean 2-leg covariance minus the realised one, cents of a $1 contract (negative = the layer **under-prices** the combo).

| pair | units | realised rho [90%] | draws rho | price impact c | lift error c, base, 2026 held-out | lift error c, `w166_2_nfl_a`, 2026 held-out [90%] |
|---|---|---|---|---|---|---|
| WR1 receptions x WR1 rec yds (same player) | 683 | +0.793 [+0.765, +0.818] | +0.012 | 11.6 | -13.76 | -5.88 [-8.12, -3.85] |
| QB pass yds x WR1 rec yds | 683 | +0.361 [+0.294, +0.431] | +0.027 | 4.9 | -9.88 | -2.99 [-5.48, -0.48] |
| QB completions x WR1 receptions | 683 | +0.326 [+0.260, +0.392] | +0.027 | 4.7 | -6.50 | -4.01 [-6.33, -1.75] |
| QB attempts x WR1 receptions | 683 | +0.261 [+0.198, +0.322] | +0.020 | 3.8 | -6.54 | -3.58 [-5.66, -1.29] |
| RB1 rush yds x own margin | 683 | +0.249 [+0.192, +0.309] | +0.094 | 2.1 | -2.46 | +0.03 [-2.25, +2.11] |
| WR1 rec yds x team total | 683 | +0.207 [+0.141, +0.273] | +0.086 | 1.8 | -0.21 | **+3.21 [+0.84, +5.57] (worse)** |
| RB1 anytime TD x team total | 683 | +0.348 [+0.291, +0.401] | +0.244 | 1.5 | -0.37 | -0.28 [-2.49, +1.83] |
| QB pass yds x team total | 683 | +0.318 [+0.253, +0.384] | +0.226 | 1.4 | -3.40 | -3.19 [-5.49, -0.91] |
| WR1 anytime TD x team total | 683 | +0.286 [+0.228, +0.340] | +0.197 | 1.1 | -0.88 | -0.71 [-2.99, +1.58] |
| RB1 carries x own margin | 683 | +0.249 [+0.194, +0.307] | +0.174 | 1.1 | -2.26 | -2.24 [-4.17, -0.07] |

Rank by price impact: **(1) same-player catches x yards (11.6c), (2) QB x receiver, any stat (3.8-4.9c), (3) RB rush yds x margin (2.1c)**, then the team-total pairs (1-2c). Same ordering as W161.4 on 2022-25 (QB x receiver 4-5c), and now the same-player pair, which W161.4 did not measure.

## 3. Correction `w166_2_nfl_a`
Three mean-one log-normal factors: a team passing-volume factor (sd 0.5) on QB attempts / completions / yards and the receiver's catches / yards; a per-receiver factor (sd 1.0) shared by his receptions and yards; a game-script term tying rushing yards to the board's margin (0.2) and receiving yards / TD to the board's total (0.5 / 0.2). **Marginals are held fixed**: each stat's total factor log-variance is capped at ln(1+alpha) and its NegBin alpha reduced to match (test `test_marginal_mean_and_variance_kept`). My first fit did not do this, and its REC marginal variance came out ~2x too wide; that fit was discarded. The cap is why receptions (alpha 0.10) can carry only a little dependence.
Selection: each parameter picked on **2025 only** (grid, minimising the absolute lift error of the pair it targets), checked on **2026 weeks 1-15** (296 team-games, never used to choose). Grid audit in the json. TD g_total is flat across its grid (the cap binds), so its value is arbitrary.

What the held-out check says:
- **Better, with the 90% interval off the base error's side:** same-player (-13.8 -> -5.9), QB yds x WR yds (-9.9 -> -3.0), QB att / comp x WR receptions (-6.5 -> -3.6 / -4.0), RB rush yds x margin (-2.5 -> 0.0). Still **under-priced** by 3-6c on the QB x receiver and same-player pairs: the cap stops the correction short.
- **Worse:** WR1 rec yds x team total (-0.2 -> +3.2c). The 0.5 script loading overshoots on 2026 (draws rho 0.37 against realised 0.19-0.22). Not fixed after seeing it (selection stays on train); the loading is a candidate to drop in a v-next on fresh weeks.
- **Unchanged:** QB yds x team total, RB carries x margin, both TD pairs (inside noise).
- QB pass yds x WR rec yds draws rho (0.48) overshoots realised (0.27 train / 0.44 held-out) because the lift-error criterion, not rho, picked s_team.

## Not verified / limits
- Draws are the frozen layer on a **proxy board** (margin N(spread_line, 13.5), total N(total_line, 13.0)), not live board_v3, and with no player-level rung anchoring. The statistic reads the draws' own marginals, so levels move neither side, but the proxy's score spread sets how much dependence the game draw carries.
- Roles come from the prior game; a role player who does not play is dropped (conditions on playing). Top-1 WR/RB only. Yardage legs (PASSYDS, RECYDS, RSHYDS) are **disabled** in the frozen artifact (gate failed): QB-yards x receiver-yards combos are unpriced today, so those rows are measured for when they are enabled; the priceable ones are catches, attempts, completions, carries, TD.
- One season plus 15 weeks; 296 held-out team-games. RB TD x total and the TD rows have intervals spanning 0.
- **Not wired.** No pricer integrates over the factor nodes (team node shared by all legs, one player node per player), so no combo price changes. Default `base` is bit-identical (test).
- Items not done: RFQ table (section 1); NBA stretch (points x rebounds, points x threes under engine_rung) not started.
