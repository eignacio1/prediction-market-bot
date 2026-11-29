# PREREG — NBA engine v4: the matchup factor class inside the game means (W132.4, EXP-NBAMATCHUP-001)

**Last reviewed:** 2026-11-28. **Frozen before any 2026-27 v4 row exists** (the flag ships OFF; no forward row has been written, no
outcome or net figure read). Changing anything below after the first v4 row is a new pre-registration, not an edit.
Binds to: DOCTRINE (a factor is applied when it is a tested split / input scored per leaf per arm, net after costs, held out), ADR-0077.
Calibration is reported last and is never the verdict. "Does not beat v3" is a routing result, never a stop.

## 1. The challenger
**v4 = v3 + the matchup class.** v3 (frozen, `v3_frozen_2027.json`) is unchanged. v4 reuses `engine_v3.game_means` with seven more factors
that move the simulated margin and total; hca, tbias, SDs and Platt stay v3's. Code: `nba_engine/engine_v4.py`; artifact:
`frozen/v4_matchup_frozen_2027.json` (sha256 `7e82f8c395364d7ded9bd3f3c3f116bd1a91f3366f378c57e406eb490978aaad`, verified on load, bound to the v3 sha).

| Factor | Shifts | Meaning |
|---|---|---|
| d_mix / s_mix | margin / total | (offence 3PA share - lg) x (opponent's allowed 3PA share - lg), home - away / home + away |
| d_perim / s_perim | margin / total | matchup 3PA volume x 3 x (offence 3P% + opponent's allowed 3P% - 2 lg) |
| d_int / s_int | margin / total | matchup 2PA volume x 2 x (offence 2P% + opponent's allowed 2P% - 2 lg) |
| s_pace | total | (home pace - lg) x (away pace - lg) |

**As-of rule.** A team profile counts a game only when `tip_latest + COMPLETION_BUFFER <= tip_earliest` of the game priced
(`ratings.add_ratings` predicate; tested equal to the live `profile_asof`). K = 10 shrinkage to the previous season's team mean (else league
mean); league reference = previous season's league mean. Free data only (ESPN / nba_stats box scores already in the store).

## 2. Training fence
Fit uses store seasons <= 2026 (2025-26) and tips <= 2026-06-30, regular season only. `engine_v4.assert_training_frame` raises on any row
beyond either bound; `tests/test_nba_engine_v4.py` fails on a post-2026-06-30 row and on a season-2027 row (tz-aware too). Fit: n = 11,979
games, seasons 2017-2026, last tip 2026-04-13. 2026-27 rows are forward-only.

## 3. Registered gaps and assumptions (stated, not hidden)
- **No true shot-zone data point-in-time.** The only zone table is one 2025-26 snapshot (not as-of for any training season). Zones are
  proxied by 3PA share and 3P% / 2P% allowed. Registered as a gap (GG in GOVERNANCE_GAP_LOG); not a purchase.
- **Orthogonality assumed, unverified.** The v3 factor training parquet is not rebuildable, so matchup shifts are fit on v2-core residuals
  and added to v3 means. If matchup correlates with the v3 availability factors, v4 double counts. A joint refit is NOT done.
- The 2020 COVID season is in training; not tested for sensitivity.

## 4. Comparison (frozen)
Unit: per cell x band x leaf, v4 as an INPUT to the router tree. Question: **does v4 change which arm a leaf gets, and is the changed leaf's
held-out net after costs higher?** Harness: `quant.retro_route` as `score_leaves.py` (70/30 split by game, same costs and arms, `MIN_FIT_ROWS=60`,
`MIN_FIT_GAMES=20`, `MIN_TEST_GAMES=10`). Leaves are those of the frozen v1 map; v3 and v4 each supply the model probability to the MODEL_FADE
arm, everything else identical, both from the same games. Report per leaf **gross, cost and net side by side** with game-clustered 90% CI
(`quant.variance.clustered_mean`); BH q = 0.10 across all leaf tests. **Kept** = arm differs from v3's, held-out games >= `MIN_TEST_GAMES`,
held-out net > 0. Calibration (Brier / log loss v4 vs v3 vs market) is reported last. A calibration gain is not money.
Hypothesis wording if a leaf set does not change arms: "hypothesis closed (EXP-NBAMATCHUP-001, parked for R&D)".

## 5. Judged n and first look
Derived from variance (`quant/variance.py`), not chosen: `games_needed(sd=0.1301, rows_per_game=1, icc=0, effect=0.021, alpha=0.05, power=0.80)`
= **238 games per leaf** (sd and one-round cost 0.021 are the power-ledger NBA depth proxies, 2026-11-23; not re-measured for v4). Forward
2026-27 rows only, counted by game. No score is read below 238 games in the leaf; below it the look is descriptive.
Yield proxy 8.62 games / leaf / week (power ledger): 238 games is ~27.6 weeks after the flag goes on, i.e. NOT reachable before the
2026-27 regular season ends if the flag goes on in December. **First look:** descriptive only, 2027-03-01 (flag-on date permitting);
**judged look:** the first Sunday on which a leaf holds 238 forward games, else carried into 2027-28. The window dates it when the flag turns on.
The paired design (v4 vs v3 on the same game) should have a smaller sd than 0.1301; that is a hope, not a number, and is not used here.

## 6. Guards
Flag `PM_NBA_V4` default OFF; v4 logs to `exp_output/NBA_ENGINE_LIVE_V4/` beside v3, never to v3's ledger. No edit to SEATS/nba.toml, the frozen v1
leaf map, any frozen PREREG or model hash. Kelly stays 0; no real capital.
