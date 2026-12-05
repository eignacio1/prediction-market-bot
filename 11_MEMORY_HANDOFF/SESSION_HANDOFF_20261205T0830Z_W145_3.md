# Session Handoff — 2026-12-05T08:30Z

<!-- session-meta
task_id: W145.3
tier: STANDARD
timestamp: 2026-12-05T08:30:00Z
commit: see PR #718 head
one_line_summary: W145.3 NFL WR PAM records get a consumer: pre-registered split nflwr_mix_x_pd@team logged on team-total rows and on the passing-yards row behind PM_NFL_PAM_WR_SPLITS (OFF).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) NFL, D6 layer 3
gap_delta: none yet: leaves untested and flag off; D5(b) NFL seat N27 stays interpreted until judged; ASSET_REGISTRY pam_nfl_wr_mass_tier now has a consumer (layer 2, reaches_tree)
pattern_sweep: n/a (no defect fixed; FilterSupply / passyds_model consumers grepped)
surface_delta: 0 (no cron, service or workflow; the existing passyds job also rebuilds one small state file under the flag)
-->

**Trigger:** block W145.3. **Branch / PR:** `session/20261205T081055Z-w145-3-pam-wr-splits`, draft PR #718 (opened ~10 min after claim, PREREG first).

## Leaves (PREREG `12_EXPLORATORY/nfl_pam_wr_splits/PREREG.md`, HYPOTHESIS_DOCTRINE row H-DEPTH-PAM-WR-1)
One split, `nflwr_mix_x_pd@team`, 12 scored leaves `<offence>|<pass defence>` + `unknown`:
- **Offence:** depth-chart WR1-3, target-weighted archetype mix from each player's latest record effective that day (2023 season -> 2024-03-01, 2024 -> 2025-03-01, 2025 -> 2026-03-01; a 2025 game reads 2024 records). `norec` when fewer than 2 of the three have a record, else `vert_low / vert_mid / vert_high` = terciles of mix[WR-VERT] over the teams with a mix that day.
- **Opposing pass defence:** shrunk passing yards allowed per game (passyds_model constants, pinned equal in a test), terciles of 32 defences: `pd_soft / pd_mid / pd_stout`.
- Judged n: 1,073 team-games per leaf at 3c (386 at 5c); 12 leaves about 24 seasons (8.5 at 5c). Not reachable in 2026-27. Pooling path: `PM_FILTER_LEAVES` + `PM_SPLIT_POOLING` give the series `NFL|split:filter.nflwr_mix_x_pd@team`. Modal outcome: NOT YET JUDGED.

## The switch line (operator turns on, window edits the file)
`deploy/demo_fill.env`: `#PM_NFL_PAM_WR_SPLITS=on` (pre-committed by SW-10, still commented = OFF; this wave did not touch it). For the leaf to be pooled the file also needs `PM_FILTER_LEAVES=on` (and later `PM_SPLIT_POOLING=on`), as for the other candidate splits.

## What changed
- `decision_trees/nfl_pam_wr_splits.py` (pure-Python reader, no pandas), `nfl_pam_wr_build.py` (pandas / pyarrow builder, lazy imports), `filter_supply.py` (`_with_nfl_pam_wr`, `nflwr_` prefix in `candidate_leaves`), `passyds_model.py` (`pam_wr` field under the flag), `scripts/passyds_prekickoff_snapshot.py` (`load_logging_switches()` + state refresh under the flag; cron file not edited).
- ASSET_REGISTRY consumer + orphan allowlist shrunk, seat N27, RUNTIME_REGISTRY `writes`, look-back script and counts, decision log, window error W90.
- Tests: `tests/test_w145_3_nfl_pam_wr_splits.py`, 37 tests.

## Evidence
- Flag off: supply output equals `nfl_adapter`'s; the passing-yards row equals the frozen output (byte-identical fixtures). Flag on: only `nflwr_` names added; router arm / side / leaf / split path and the order the venue would get are equal on 6 fixture rows; model_p equal.
- Real data: state built from live nflverse files (48 KB JSON, 18.8 s); a real Goff / DET row shows `model_p` 0.557107 identical on and off, `pam_wr` leaf `vert_low|pd_soft`. Look-back (counts only): 2025 544 team-sides (96 unknown, 64 norec), 2026 360 (0 unknown, 61 norec); all 12 leaves populated.
- Memory: 560 real-week team-total rows through `default_supply` + `router_fields`, fresh interpreter each: peak RSS 83.1 MB off, 83.8 MB on (+0.7 MB; limit 10 MB) on the Mac.

## NOT verified
- **Nothing is deployed.** `deploy_truth_read` is a box task I cannot run from this window; run it after merge. Whether the passyds cron is installed and running on the box was not checked: if it is not, the state file is never built and every team-total leaf logs `unknown` (a counted outcome, no harm).
- The box's own memory number, and that the NFL router runners export `PM_NFL_PAM_WR_SPLITS` from the env file (they use the `export $(grep ...)` line; I did not read the box's cron).
- No outcome, price or net was joined anywhere; nothing here says whether the split earns an arm.
- Depth-chart WR1-3 is the receiver set: a late scratch or an in-season trade after the last snapshot is not seen. The `pam_wr.depth_dt` field is the first snapshot of the current lineup span, not the latest snapshot. 2025 look-back has 96 unknowns because the compact state holds only 2025-26 defence games.
- The suite: see the PR; local Python is 3.9 and `tests/test_silent_arms_coverage.py` cannot import `tomllib` here (pre-existing, CI runs 3.11).
- Process: ran `git stash` and `git checkout origin/main -- .` once in my own worktree (WINDOW_ERROR_LOG W90); nothing lost.

## ONE THING PENDING
Operator: switch `PM_NFL_PAM_WR_SPLITS` on (and `PM_FILTER_LEAVES`)? Forward rows count only after that. No real capital; Kelly 0 untouched.

## Resume
`bash .claude/hooks/session_guard.sh`, read `12_EXPLORATORY/nfl_pam_wr_splits/PREREG.md`; first look is a descriptive count per leaf once flagged rows exist.

## Post-merge update (2026-12-05)
PR #718 MERGED (`ab5f4bd`). Test Suite green on 3.11 at the merged head; Docs Guard showed failure on that head (gaps-by-arm index, not touched here) and passes on main and on the merge commit. Merged before reading that failure: a process miss, no harm found. Window error renumbered W90. Closure row on origin/main. Still pending: `deploy_truth_read` on the box; operator switch decision.
