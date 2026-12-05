# H-DEPTH-NFL-COV-1 — NFL defensive coverage / pressure x offensive protection (as-of weekly capture) as candidate router splits (pre-registration)

**Last reviewed:** 2026-12-04 (W144.1). **Status:** pre-registered, committed before any row carries an `nflcov_*` leaf. Code
`decision_trees/nfl_coverage_splits.py` behind `PM_NFL_COVERAGE_SPLITS`, default OFF (pre-committed key, `deploy/demo_fill.env` line commented).
Doctrine: DOCTRINE §1 (ADR-0077). **Measure moved:** DEPTH D6 layer 3 (factor filters as splits, NFL game cells) and, when judged, D5(b) NFL seats
N20 / N21 (interpreted -> applied). **Not "applied" until judged; not a money claim; no model_p input.**

## 1. What is tested
Whether the **net return of each arm** (RIDE / FADE / MOMENTUM, net after the exact taker fee) differs by leaf, per cell family. Source: the bot's own
weekly capture of Sharp Football tables (`scripts/source_capture_nfl.py`, `exp_output/SOURCE_CAPTURE/`), season-to-date, 32 teams per card.
Known at capture time `fetched_at` (the page's own `as_of` is never used for point in time).

| Filter | Series (cells) | Leaves | Definition |
|---|---|---|---|
| `nflcov_pressure@total` | KXNFLTOTAL, KXNFLTEAMTOTAL | press_low / press_mid / press_high | mean over the two offences of (shrunk z of the opposing defence's *Pressure Rate* + shrunk z of the offence's *Pressure Rate Allowed*); terciles of that quantity over all 496 team pairs in the same snapshot |
| `nflcov_pressure@side` | KXNFLSPREAD, KXNFLGAME | home_edge / even / away_edge | home offence's expected pressure minus away offence's; edge when beyond the 2/3 quantile of the difference over all ordered pairs (symmetric; a tercile each) |
| `nflcov_man@total` | KXNFLTOTAL, KXNFLTEAMTOTAL | man_low (zone-heavy) / man_mid / man_high | mean shrunk z of the two defences' *Man Rate*; terciles over all pairs in the same snapshot |

Nine leaves, three splits. Shrinkage: z within the snapshot, times `w = g/(g+K)`; `g` = weeks since 2026-09-10 clipped to 1..18 (an estimate, byes ignored);
`K = 6(1-r)/r` from the split-half reliability at six games in `NFL_ENGINE/INDEX_ENTRY_COVERAGE_PRESSURE.md` §2: man 0.79 (K 1.59), pressure 0.31 (K 13.35).
Offence protection uses the pressure K (its own reliability is unmeasured: stated). Latest capture known at the row time and not older than 9 days, else `unknown`
(a counted outcome, never a scored leaf). A capture after the row raises `PITViolation` and the leaf is not added.

**What this does NOT test (stated gap, GAP-1).** "QB EPA response against man / zone / pressure" needs a 2026 play-level source (nflverse participation, no 2026 file).
The captures carry the defence tendency and the offence's pressure *allowed* only, so the coverage leaf is defence-only and pressure uses protection as the
offence-side response. The operator's bar ("cover 6 against 3 wide-out sets, motioned to the boundary") is **not** reached; this is the part of it the free data supports.
Man / zone x personnel is not built. A play-level cross is a new pre-registration.

## 2. Population
Rows logged on NFL game markets (`NFL_GAME_TOTAL`, `NFL_TEAM_TOTAL`, `NFL_SPREAD`, `NFL_MONEYLINE`, bands T1-T3) **with the flag on, from the commit that
carries this file forward.** Nothing before it is judged. The 2026 look-back in §7 is descriptive and is excluded from every verdict.

## 3. Arms, metric, multiplicity
RIDE = the market-favoured side, FADE = the other, MOMENTUM where the move clears the flat band (`quant.retro_route.arm_nets`). Net = payoff - ask - taker fee. Never model_p vs market.
Cluster = game. Per-leaf mean net with game-clustered bootstrap, BH q = 0.10 over leaves x arms within a cell family, one-sided (net > 0). A leaf enters
`filter_splits.json` only through the existing kept rule (not thin, arm != NO_BET, held-out games >= 10, held-out net > 0) after its judged n; until then its lookup is `untested`,
it is logged and **cannot change an arm** (registered in `nfl_coverage_splits.CELLS`, like `pam_splits.PAM_CELLS`; no scored entry exists to write).

## 4. Judged n (assumed grids, same as H-DEPTH-PAM-7 §4; re-derive at the first descriptive look from measured rows per game and ICC)
Row-net sd ceiling 0.5, alpha 0.05, power 0.80, one-sided, `quant.variance.games_needed`. Per leaf at 3c net lift: ladder families (total, team total; 4 rows/game, ICC 0.5) **1,073 games**;
side families (1 row/game) **1,717 games**. All three leaves of a split: 3,219 (totals) / 5,151 (sides) games. The league plays about 272 regular-season games a year, so **judged n is not reachable in
2026-27 for any split** and takes about 12 seasons (totals) / 19 (sides) at 3c if leaves fill evenly; at a 5c lift 386 / 618 games per leaf (about 4 / 7 seasons). Router v2 pooling (`PM_SPLIT_POOLING`) is the faster path
and carries its own power calendar. No look before n is a verdict: counts per leaf, mean net, no routing. n is not shrunk and leaves are not merged after the fact.

## 5. Verdict words
SUPPORTED (a leaf-arm clears BH q 0.10 net after costs at its judged n: that leaf gets that arm through the kept rule) / NOT SUPPORTED ("hypothesis closed (H-DEPTH-NFL-COV-1, parked for R&D)"; the leaf stays
RIDE / no bet; no cell, market or arm closes) / NOT YET JUDGED (any look below n).

## 6. Modal outcome (pre-registered)
**NOT YET JUDGED through 2026-27 on every split.** If judged later, the modal result is no leaf-arm earned: the line already holds team coverage tendencies (W94.2: tendencies do not move totals beyond the line,
dMSE -0.92 [-2.98, 1.04]; N20 residual slopes span 0). A positive result is a surprise and is read as one.

## 7. Descriptive look-back (not a verdict; `12_EXPLORATORY/nfl_coverage_splits/lookback.py`, `lookback_results.json`)
27,611 settled 2026 NFL rows (524 games) 2026-10-04..12-04; leaves recomputed as-of each row from 7 weekly captures starting 2026-10-22 (first capture; rows before it are `unknown`, 0 `unknown` after it).
54 leaf x arm cells, 25-32 games each (moneyline 16-31), **unadjusted** 95% game-clustered intervals. Four of 54 exclude zero (about 2.7 expected by chance at 5%): GAME_TOTAL man_high MOMENTUM +0.131 [+0.074, +0.190];
SPREAD even FADE -0.064 and MOMENTUM -0.106; TEAM_TOTAL press_mid RIDE -0.034. That is a hypothesis to watch in the forward population, not a finding; the leaves were defined before this table was read, and the table moves no arm.

## 8. Overlap and guardrails
Overlaps the FTN-based `pass_success_vs_blitz` / `_vs_man` / `_vs_zone` split leaves (W113.2: prior-season percentiles, 0 leaves cleared) and EXP-NFLSPLITS-001: this adds in-season, as-of captures; changes neither. No cron, order, stake or
cell; `kelly_fraction` 0. With the flag off the supply output is byte-identical (`tests/test_w144_1_nfl_coverage_splits.py`). Memory: 0.87 MB peak over 1,592 event-hours of the real 2026 slate (limit 10 MB).
