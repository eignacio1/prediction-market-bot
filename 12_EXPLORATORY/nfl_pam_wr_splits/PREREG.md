# H-DEPTH-PAM-WR-1 — NFL team WR archetype mix x opposing pass defence as a candidate router split (pre-registration)

**Last reviewed:** 2026-12-05 (W145.3). **Status:** pre-registered, committed before any row carries an `nflwr_*` leaf or a `pam_wr` field.
Code `decision_trees/nfl_pam_wr_splits.py` behind `PM_NFL_PAM_WR_SPLITS`, default OFF (pre-committed key, `deploy/demo_fill.env` line commented).
Doctrine: DOCTRINE §1 (ADR-0077). **Measure moved:** DEPTH D5(b) NFL (PAM consumer, layer 2) and D6 layer 3 (factor filters as splits). **Not "applied"
until judged; not a money claim; no model_p input; cannot change an arm.**

## 1. What is tested
Whether the **net return of each arm** (RIDE / FADE / MOMENTUM, net after the exact taker fee) differs by leaf. The input is the PAM NFL WR mass-tier
records (W75.1, `qualitative_data/pam/nfl/records.jsonl`, taxonomy `nfl_wr_mass_v1`: archetype weights over WR-VOL / WR-MID / WR-VERT / WR-YAC per player,
seasons 2023-2025), which had no consumer.

**Split `nflwr_mix_x_pd@team`** (one split, one name, 12 scored leaves + `unknown`). A leaf is `<offence leaf>|<pass-defence leaf>` for the team whose
offence the market prices (the team of a team-total market; the QB's team on a passing-yards strike):

| Component | Definition (fixed now) |
|---|---|
| Receivers | The team's depth-chart WR1-WR3 (`pos_abb` WR, `pos_rank` <= 3, lowest rank when a player appears twice) from the latest nflverse depth-chart snapshot whose own `dt` is <= the row time and <= 10 days old. `dt` is when the snapshot was taken, so it is the point-in-time stamp. |
| Record | A player's record is the latest with `effective_from` <= the row date (2023 season -> 2024-03-01, 2024 -> 2025-03-01, 2025 -> 2026-03-01). A 2025-season look-back therefore uses the 2024-season records. Weights come from that record's own prior-season basis and nothing later. |
| Mix | Target-share-weighted archetype mix: `mix[a] = sum_i targets_i * w_i[a] / sum_i targets_i` over the recorded WRs among WR1-3 (`targets_i` = the record's prior-season targets; `w_i` its archetype weights). |
| Offence leaf | `norec` when fewer than 2 of WR1-3 have a record (a receiver with no record is its own leaf, never forced into an archetype). Otherwise by `V = mix[WR-VERT]`, terciles over the teams that have a mix in the same snapshot date: `vert_low` (V <= 1/3 quantile), `vert_high` (V >= 2/3 quantile), else `vert_mid`. |
| Pass-defence leaf | The opposing defence's shrunk passing yards allowed per game, deviation from the league mean over the same games: games strictly before the row date in the current and previous season, exponential weights (half-life 6 games) shrunk with k = 4 pseudo-games (the `passyds_model` constants), terciles over the 32 defences at the same date: `pd_soft` (allows most), `pd_mid`, `pd_stout`. Fewer than 3 prior games for the defence -> `unknown`. |
| `unknown` | Missing depth snapshot (none in 10 days), unknown team, no defence games, or a PIT breach. A counted outcome, never a scored leaf; a composite with an unknown component pools at the parent (`weekly.split_leaves_of`). |

Terciles are computed from the league distribution at the row's own date, so no cut point is fitted to any outcome. Whether the 2026 records cover enough teams
is an input fact, stated here: on the 2026-12-05 depth snapshot 18 of 32 teams have a mix (2 or more of WR1-3 recorded) and 14 are `norec`.

**What this does NOT test.** It is a team-level mass-tier archetype mix, not the operator's bar ("what teams run the most cover 6 against 3 wide-out sets
that's motioned to the boundary"): no route-tree, formation or coverage cross at play level exists for 2026 (GAP-1). The WR mix is built from the
depth chart's WR1-3, so injuries after the snapshot and snap shares are not seen. The pass-defence leaf is passing yards allowed, which carries game script.

## 2. Population
Rows on `KXNFLTEAMTOTAL` team-total cells (both teams; each team-side reads its own leaf) through `FilterSupply`, and `KXNFLPASSYDS` rows in the pre-kickoff
snapshot (`pam_wr` field, T1 slot `pre24h` plus `pre30` / `pre2h`), **with the flag on, from the commit that carries this file forward.** Nothing before it
is judged. The look-back in section 6 is descriptive and excluded from every verdict.

## 3. Arms, metric, multiplicity
RIDE = the market-favoured side, FADE = the other, MOMENTUM where the move clears the flat band (`quant.retro_route.arm_nets`). Net = payoff - ask - taker fee.
Never model_p vs market. Cluster = game. Per-leaf mean net with game-clustered bootstrap, BH q = 0.10 over leaves x arms within a cell family, one-sided
(net > 0). A leaf enters `filter_splits.json` only through the existing kept rule (not thin, arm != NO_BET, held-out games >= 10, held-out net > 0) after its
judged n; until then its lookup is `untested`: logged, never split on, cannot change an arm (registered by the `nflwr_` prefix in `candidate_leaves`).

## 4. Judged n and the pooling path (assumed grids, same as H-DEPTH-NFL-COV-1 section 4; re-derive at the first descriptive look from measured rows and ICC)
Row-net sd ceiling 0.5, alpha 0.05, power 0.80, one-sided, `quant.variance.games_needed`. Team-total leaf (4 rungs per team-side, ICC 0.5): **1,073 team-games per
leaf at a 3c net lift, 386 at 5c.** Twelve leaves: 12,876 team-games at 3c (6,438 games, about 24 seasons of 272 games) and 4,632 at 5c (2,316 games, about
8.5 seasons). Passing-yards leaf: 219 QB-games per leaf at 3c (H-DEPTH-PAM-6 grid), 2,626 over 12 leaves, about 190 QB-games a season. **Judged n is not
reachable per leaf in 2026-27.** The path that lets this split ever be judged is router v2 pooling: with `PM_FILTER_LEAVES` on, the leaf is written to
`router.filter_leaves`, and with `PM_SPLIT_POOLING` on `evidence/weekly.series_of` adds the series `NFL|split:filter.nflwr_mix_x_pd@team`, which partially
pools the twelve leaves and is read by the sequential test with its own power calendar. Pooling is the only verdict route before per-leaf n. No look before
n is a verdict: counts per leaf, mean net, no routing. n is not shrunk and leaves are not merged after the fact.

## 5. Verdict words and modal outcome
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n, or the pooled series earns a split under router v2) / NOT SUPPORTED ("hypothesis
closed (H-DEPTH-PAM-WR-1, parked for R&D)"; leaves stay RIDE / no bet; no cell, market or arm closes) / NOT YET JUDGED (any look below n).
**Modal outcome (pre-registered): NOT YET JUDGED through 2026-27.** If judged later, no leaf-arm earned: the line already prices receiver talent and the
opposing defence (W94.2, W110.1: factor leaves on the NFL board earned no arm).

## 6. Descriptive look-back (not a verdict; `12_EXPLORATORY/nfl_pam_wr_splits/lookback.py`, `lookback_results.json`; added 2026-12-05 after the code landed, no outcome joined)
Counts of team-sides per leaf at game day 12:00Z minus 24 h, from the depth snapshots and records that existed then (a 2025 game reads the 2024-season
records). **2025 regular season: 544 team-sides, 96 unknown** (early weeks: the state holds the 2025 and 2026 defence games only, so a 2025 defence has fewer than
3 prior games until its third game; the 2024 defence games are not in the compact state), 64 `norec`, the other 384 spread over the nine mix x defence leaves at
30-54 each. **2026 so far: 360 team-sides, 0 unknown, 61 `norec`**, nine mix leaves at 26-40 each, `norec` 20-21 per defence tercile. Every one of the 12 leaves is
populated in both seasons; with 272 games a season the per-leaf counts stay far below the judged n of section 4. No net, price or arm is read here.

## 7. Guardrails
No cron, order, stake, cell or model change; `kelly_fraction` 0. With the flag off the supply output and the passing-yards row are byte-identical
(`tests/test_w145_3_nfl_pam_wr_splits.py`). The passing-yards model_p, the frozen model and its sha256 are untouched. Memory on a real slate is measured and
measured 2026-12-05 on a real week (14 games, 560 team-total rows through `default_supply` + `router_fields`, fresh interpreter per variant, local Mac): peak RSS 83.1 MB flag off, 83.8 MB flag on, +0.7 MB (limit 10 MB; the box's own number is not measured).
