# PREREG — NBA "who is actually playing tonight vs the last 10 games" as a tree split (W143.4, EXP-NBADEPTH-003, S7)

**Last reviewed:** 2026-12-04. **Frozen before any scored row.** To write this I read code, the W141.3 / W142.2 / W141.7 handoffs and the S6 PREREG. I read no price, no outcome, no net figure and no shadow row, and I did not measure leaf shares (no injury cache or box store on the machine this was written on). Changing anything below after the first scored row is a new pre-registration, not an edit.

Binds to: DOCTRINE (a factor is applied when it is a tested split in the tree, scored per leaf, net after costs, held out, per arm); ADR-0075, ADR-0077. "Does not beat the market" is a routing result, never a stop. Companion to EXP-NBADEPTH-001 (S1–S5) and EXP-NBADEPTH-002 (S6).

## 1. Why this class (D5(b) NBA, personnel / availability: aggregated → applied)
The engine already uses availability and usage as features (W93.1, W110.2) and S3 (lineup status) was logged and closed as thin (11-18). What has never been done is the question the operator's seat names: *is tonight's rotation different from the last ten games, and does that change which arm a leaf earns?* It waited on box scores (GG-2036). Both inputs now exist: the expected-rotation provider (W142.2, `nba_pam_inputs.rotation`: top 10 by mean minutes over the team's last 10 previous games, current-season store only) and the league's own injury report (cached snapshots, `nba_injury_reports`).

## 2. The split — two filters, one definition
Population: NBA game cells, series `SPREAD`, `MONEYLINE` (`rotation_out@side`), `GAME_TOTAL`, `TEAM_TOTAL` (`rotation_out@total`), bands T1–T3 (same cells as S1–S6).
A team is **top-out** when at least one of the **top 5** players of its expected rotation (highest mean minutes) is listed **`Out`** in the latest injury-report slot <= min(row `ts_utc`, tip − 4 h). Names match by `norm_name` on both sides. `Doubtful`, `Questionable`, `Probable` do NOT count; a player outside the top 5 does NOT count.
Leaves (both filters carry the same leaf; the `@side` and `@total` cells score separately): `both_top_out`, `home_top_out`, `away_top_out`, `none_top_out`.
**`unknown` (counted, never scored)** when: either team has < 3 previous games this season (no rotation); the game is not in the vendored schedule (no tip); no report slot is cached at row time; the report parsed to zero rows (a parse failure and "nobody listed" look alike, so it is not a leaf); the provider raised. A side with a known rotation and a non-empty report that lists nobody in its top 5 is `none_top_out`, because the league lists only players with a status.
Arms the split may change per leaf: RIDE / FADE / MODEL_FADE / MOMENTUM / NO_BET, chosen by the fit window, scored on the held-out window (section 4). Computed by `decision_trees/filters/nba_depth.py` (`rotation_out_leaves`), input from `nba_pam_inputs.nba_rotation_inputs`, logged in each row's `depth_leaves`. In no `nba_depth_v2.json` entry, so `DepthSplits.lookup` ignores it: **it cannot change an arm or an order** (proved by `test_s7_cannot_move_an_arm_or_a_routed_field`). Nothing here is `kept`; no `filter_splits.json` entry is written.

## 3. Point in time
Rotation: only games that started >= 4 h before the row (W142.2 rule), current-season file only. Statuses: only a slot stamped <= min(row, tip − 4 h) (`InjurySnapshots.snapshot`, which asserts it); a slot after the row raises `PITViolation` (tested). The injury cache is read **cache-only**: the routing process never calls the league's server (tested with `urlopen` patched to fail). Nothing reads a score or a box line of the game itself. The league's report is a permitted source (the same one EXP-040 uses). Confirmed lineups / starters are NOT used (not a permitted source here).

## 4. Test (frozen)
**Forward only.** Judged rows are 2026-27 rows logged with a **known** S7 leaf. **The clock starts only when `PM_PAM_SPLITS` or `PM_ARCHIVE_SPLITS` is on in the routing process** (the provider is gated on the same switches whose memory gate covers the store load; with both off every row logs `unknown` for S7). Rows logged earlier are not re-tagged and not read. **No look-back test is named; no 2025-26 retro look is run.**
Harness: the one EXP-NBADEPTH-001 / -002 use (`quant.retro_route`, 70/30 split by game, same costs, arms, `MIN_FIT_ROWS=60`, `MIN_FIT_GAMES=20`, `MIN_TEST_GAMES=10`, `DRAFT_TEST_GAMES=15`, game-clustered bootstrap CI, Benjamini–Hochberg q=0.10 across all S7 tests). Router v2 earns an arm in a leaf on its own rule (P(net>0) >= 0.90 and path e-value >= 10). `score_depth.py` is NOT edited here; the scorer extension is a later block and must filter on rows carrying a known S7 leaf.

## 5. Judged n
A leaf needs about 33 games (20 fit + 10 held out + margin) at its own games-per-week. **Leaf shares are not measured at freeze** (no store on this machine); the first measurement is the 2027-01-15 look, counts only. Until then no calendar is dated. `none_top_out` will be the largest leaf by construction; the three "out" leaves are the ones the question is about and the thinnest.

## 6. Modal outcome, recorded now
Through the 2026-27 regular season **no S7 leaf other than possibly `none_top_out` reaches the held-out bar**; every leaf routes to the v1 arm / NO BET, status COLLECTING. The 2027-01-15 look reports leaf counts only (games per leaf, share `unknown`), no net. A split with no kept leaf after 2026-27 is logged as "hypothesis closed (EXP-NBADEPTH-003-S7, parked for R&D)": that closes the test, not the cell, the market or the arm.

## 7. Known limits (stated, not hidden)
- **Expected, not confirmed.** A late scratch after the last slot is a wrong leaf (`none_top_out` when he sat), never `unknown`. Reports are at ~2-hourly slots, so rows within ~2 h of tip see an older report.
- A player listed Out who is NOT in the top 5, or a minutes shift from a Questionable player, is not seen. Usage / minutes redistribution (C1 / C2 absorption) is not in S7; this is the availability split only.
- Trades / call-ups: a new player has no minutes in the current-season store, so a team with a traded-in starter has a stale rotation.
- ESPN vs API-NBA source differences (±1 minute, W141.7) can reorder the 5th / 6th man; effect on the leaf is small and uncounted. The box source stays ESPN until the window flips `PM_NBA_BOX_SOURCE`.
- Name match is exact on `norm_name`; a spelling mismatch hides an Out player (leaf drifts to `none_top_out`). Not measured on real boards.
