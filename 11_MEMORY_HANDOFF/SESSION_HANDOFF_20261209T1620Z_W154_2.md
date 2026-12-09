<!-- session-meta
task_id: W154.2
tier: STANDARD
timestamp: 2026-12-09T16:20:00Z
commit: see PR
one_line_summary: W154.2: 15 of the 34 no-readback items get an evidence path, 19 are listed in R2 as "no evidence path" (GG-2074), 4 NFL ARITH cells named (memory), arm_orders_read box key retired (GG-2068 closed)
gg_touched: GG-2068 (RESOLVED), GG-2074 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: RUNNING (R1 / R2, B-203; measurement, not a pillar)
gap_measure: R1 / R2 no-readback items (33 -> 19 named no_path, 0 undefined); R2 rows by gate
gap_delta: GG-2068 closed (per-gap evidence in the log); GG-2074 opened (19 items, no path)
pattern_sweep: arm_orders_read swept across src/ scripts/ tests/ deploy/ .claude/ and RUNTIME_REGISTRY (key referenced only by box_tasks.py and one guard test; ten module importers untouched); duplicate dict keys checked by AST over box_tasks.py (none left); the ledger-read audit (test_w144_5) now lists running_inventory.py
surface_delta: 0 (one box-task key removed, one duplicate removed; read-only code and data; no cron, service, install, switch or new box task)
-->

# Handoff W154.2 - RUNNING R1 / R2: evidence paths, ARITH gates, one box key retired

Built OFF / read-only. Nothing turned on (rule 5). Worked in a fresh worktree off main because the shared checkout was on a W142.5 branch with another session's uncommitted files.

## What changed
- `scripts/running_inventory.py` (+ regenerated `RUNNING_INVENTORY.json`, 284 items): `EVIDENCE_PATHS` (15 items), `NO_PATH` (19 items, one reason each, gap GG-2074), `CELL_GATES` (the 4 NFL ARITH cells), new `file` evidence type (mtime of a file the item writes), `equals` match on a ledger field, gate `no_path`. R2 now lists no_path items; R1 never counts them.
- The regenerated inventory also picked up two items W153.5 added after W153.3 (`PM_MUSE_SNAPSHOT_VENDOR`, `muse_snapshots_nhl_vendored`): 282 -> 284.
- `scripts/box_tasks.py`: `arm_orders_read` key deleted, duplicate `order_attribution_read` key removed. `scripts/arm_orders_read.py` untouched (ten importers incl. frozen `look_3_cut.py`, `exec_fills_export.py`). Guard test `test_w114_2_box_reads.py` now asserts key absent, module present. GG-2068 closed with that evidence.
- Tests: 5 new in `tests/test_running_inventory.py` (a built-and-on item with neither a path nor a reason now fails CI); `test_w144_5_ledger_rotation.py` AUDITED row for the new EXP-047 reader.

## The 34 no-readback items (33 from W153.3 + 1 new)
**Got an evidence path (15)**, each read from the writer's code:
- order switches on `logs/arm_orders/orders.jsonl`: `ARM_PLACEMENT_POLICY` (field `placement`), `SHADOW_FLAT_STAKE` (`stake_usd`), `PM_EARNED_LEAF_TAKER` (`placement` == `earned_leaf_taker`); `PM_COMBO_RFQ_DEMO` -> `COMBO_RFQ_DEMO.jsonl`
- engines: `nba_engine_v3` (NBA shadow rows), `nba_engine_v4` (`NBA_ENGINE_LIVE_V4`), `nba_engine_v2` (props shadow `PREGAME_SHADOW_EXP047`), `nfl_engine`, `nhl_engine`, `mlb_engine` (idle -> out of season)
- tree tables: `leaf_map` (`router.leaf_id`), `filter_splits` (`router.filters_fired`)
- box files: `mlb_games_cache_sync.yml` (`games_current.meta.json`), `mlb_features_sync.yml` (`mlb_feature_matrix.meta.json`), `t4-mlb.service` (`logs/t4_mlb_cycle_log.jsonl`); all three follow the MLB season.

**No evidence path, in R2 as "no evidence path - cannot count as running" (GG-2074), 19:** web dashboard service, `deploy.yml` (manual fallback), `docs_guard.yml`, `tests.yml`, `nba_ir_relay.yml`; `ARM_BOOK_CAPS`, `PM_NFL_PER_LEAF_SCOPE`, `PM_POT_OF_GOLD_ARM`; assets `nba_engine_v1`, `nba_engine_filters`, `pam_nba_mass_tier`, `pam_nba_pit_archetypes`, `pam_nfl_pit_archetypes`, `pam_nfl_wr_mass_tier`, `pam_nhl_pit_archetypes`, `filter_data`, `nba_team_zone_table`, `muse_nba_defense_tracking_hustle`, `muse_snapshots_nhl_vendored`.

## B1H stale cells: the 4 T4NFL-ARITH cells (NFL_MONEYLINE, NFL_SPREAD, NFL_GAME_TOTAL, NFL_TEAM_TOTAL)
Each one's gate: **memory**. The NFL in-play cron is installed and live but BLIND (ESPN scoreboard 403s the box since 12-04 01:15Z, GG-2037); the swap to the permitted source (`PM_NFL_INPLAY_SOURCE=apisports`, W142.6) waits on a green box memory read (ACTIVE_QUEUE W154: "the NFL ARITH flips ... wait on memory"). Off by design, not silent: the 2 blocked MLB props cells (T4M-ARITH, T4M-FLOW) and the dark NBA points cell (T4). Turned nothing on.

## R1 / R2, before -> after
Before = box result `20261209T055813Z_distance_read`. After = computed from the inventory on this checkout (no ledgers: every item whose evidence is a box ledger or file reads "needs the box"; the cell-runner row comes from that same box result). **The window confirms the after on the box.**

| phase / kind | before (running / built; no readback) | after (running / built; no readback; needs box) |
|---|---|---|
| preparation engine_model | 1 / 16; 13 | n/a / 16; 7; 7 |
| preparation tree_split | (none) | 0 / 1; 0 (W153.5 item) |
| preparation box_install | 19 / 31; 7 | n/a / 31; 5; 22 |
| preparation muse_intake | 0 / 39; 1 | 0 / 39; 1 |
| incident cell_runner | 65 / 72; 0 | 65 / 72; 0 (unchanged) |
| incident engine_model | 1 / 3; 0 | n/a / 3; 0; 1 |
| incident tree_split | 0 / 13; 4 | n/a / 14; 3; 2 |
| incident order_path | 1 / 9; 7 | n/a / 9; 3; 5 |
| incident box_install | 44 / 49; 1 | n/a / 49; 0; 45 |
| logging_key / post_incident box_install | unchanged | unchanged |

"n/a" = the box must read it; a 1 / 16 before can become any number after, including lower (a path that finds no row is "not writing", which is the point). **No-readback items: 33 before -> 19 after, all 19 named with a reason.** R1 running is not claimed to move until the box run.
R2 by gate: before (box) memory 6 · approval 10 · look 4 · switch 53 · defect 7 · total 80. After (this checkout): memory 10 · approval 11 · look 4 · switch 53 · no_path 19 · defect 2 · total 99. The +4 memory / -4 defect is the ARITH cells re-gated; +1 approval is `PM_MUSE_SNAPSHOT_VENDOR`; +19 no_path. The defect rows left locally (2) exclude whatever the box reports not writing (the 12-09 box run had `vps_deploy` not writing, 58 d).

## The W153.3 decisions it asked the window to confirm: my recommendation on each (none changed)
1. **Phase for installs by registry pillar** (BREADTH/EXECUTION -> incident, DEPTH/PLUMBING -> preparation, PROOF -> post-incident). Recommend **confirm for now**; the real fix is a stated `phase` per RUNTIME_REGISTRY component so the pillar default stops standing in. Own block, not urgent.
2. **A cron whose only product is a log counts as running when the log is inside `max_age_h`.** Recommend **confirm, but keep it its own printed class** and never add it to a "rows" claim. W154.2's new `file` evidence (mtime of a file) has the same weakness and prints as "file (mtime)", not "rows". Where a cron writes a ledger, prefer a ledger path over the log.
3. **Out-of-season MLB not counted** (same as B1H). Recommend **confirm**; W154.2's three MLB-following items (two workflows, `t4-mlb.service`) use the same rule, so they report "out of season" until spring.
4. **Age: days since last row (not writing) / first commit (off).** Recommend **confirm**; cells still have no age. Better: have B1H return each stale cell's last-row time so the ARITH four get an age.

## TO RUN (window; not run by me: the box runs deployed main)
- `distance_read` after this merges and deploys, outside 16Z-04Z: fills "needs the box" for the 15 new paths and the three MLB files. Streams ledger tails only (12 files x 256 KB per path, now ~22 paths); nothing heavy. Also confirms `arm_orders_read` is gone from the allowlist on the box.

## Not verified
- Every box number after the change. The evidence paths and row fields are read from code, not from a box listing; a "not writing" result on the first box run is a map question first.
- `asset:nba_engine_v2` is read from the props-shadow ledger, and that install may still be PAUSED in RUNTIME_REGISTRY (approval gate); if so it will read "not writing" by design, not by defect.
- A row in the NBA shadow ledger proves an NBA engine ran, not which version (`nba_engine_v3` evidence).
- `PM_MUSE_SNAPSHOT_VENDOR` shows OFF here (repo mirror); the operator approved it on at ~05:35Z in the box `.env`, which this inventory does not read, so it may undercount that one.
- Tests: 613 pass locally across the touched files, the box-task guards and distance_to_optimum / taker-reader / look-3 tests; 8 fail on a local pyarrow / NumPy mismatch in unrelated tests (`test_w129_3_mlb_board`, `test_w116_3_nhl_event_store`). Python 3.11 used. CI is the check. The first run's `test_w144_5_ledger_rotation` failure was mine and is fixed.
- The claim row (SESSION_CLAIMS.md) is committed on this branch, not pushed to main: the claim script's rebase refused with unstaged changes; it lands with the PR.
