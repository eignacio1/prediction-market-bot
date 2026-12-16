# Session Handoff — 2026-12-16 (W159.3)

<!-- session-meta
task_id: W159.3
tier: STANDARD
timestamp: 2026-12-16T01:15:00Z
commit: PR draft (see Resume)
one_line_summary: W159.3: NBA refs get a built-OFF point-in-time reader with a named caller; NHL refs and NFL inactives get a stop (no run-time caller can use them); per-family Muse switch.
gg_touched: GG-2070, GG-2071 (evidence appended, both STILL OPEN)
adr_touched: none
vision_pillar: DEPTH (D1 qualitative class)
gap_measure: D1 qualitative / R1 running (NBA S5 crew reaches a shadow row only after the wire + opt-in)
gap_delta: none measured on the box (nothing switched on; rule 5). Measured offline: 108 of 117 real NBA games would reach a non-unknown S5 leaf.
pattern_sweep: callers of the three families listed below (grep of src/ scripts/ for nba_depth.ref_leaf, nhl_depth.split_leaves, passyds_model.fields, vendored_dir)
surface_delta: 0 (one default-OFF key PM_MUSE_SNAPSHOT_FAMILIES, one module; no cron, no service, no box task)
-->

## Per family: caller / built / stop
| Family | Caller (file:line) | Built | Muse line for the window |
|---|---|---|---|
| **NBA refs** | `nba_depth.ref_leaf` (nba_depth.py:240) <- `depth_filters` (:387) <- `nba_depth_adapter(crew=, refs_snap_at=)` (filter_supply.py:110). `_default_depth_inputs` (filter_supply.py:623) passes only `rotation_out`, so S5 is `unknown` today. | `archive_intake/nba_refs.py` (`crew_for_row`, `depth_inputs_for_row`), OFF. | **Keep the one-week trial** (3 combined runs): a reader exists and 108 of 117 real games reach a leaf. Re-decide next Monday: if the wire is not on by then, stop. |
| **NHL refs** | Slot exists (`nhl_depth.split_leaves(crew_prior_value, ref_cuts)`, called with `None, None` in `depth_for_row`) but both values need this season's settled games, so the leaf is scored offline. | Nothing (no orphan reader). | **Stop.** The free NHL API names a finished game's crew (`gamecenter/<id>/right-rail` -> `gameInfo.referees`; one game checked). The 15 vendored files stay as the record. |
| **NFL inactives** | `passyds_model.fields` (passyds_model.py:253-258) gates on the box's own `nfl_injury_snapshot` QB status. A Muse reader could add to it. | Nothing. | **Stop**, unless Earl wants per-window Sunday runs (the 11-15 slate needed 6). At one run a day, only 6 of 27 past games (11-12..11-23) had inactives before kickoff; a 12-game Sunday gets 1. Rows are per-team and partial (11-22 file: away list null). |

NBA lineups: no source (parlae.io gone); the 12-15 draft records "RULED: retire". No reader, no change.
Muse credit: stopping NHL refs saves a run only if the combined NBA+NHL refs job is split; as written it is one run either way.

## What changed
- `snapshots.py`: `family_enabled`, `PM_MUSE_SNAPSHOT_FAMILIES` (`sport:kind`), `vendored_dir(..., kind=)`. `PM_MUSE_SNAPSHOT_VENDOR=on` still means NHL goalies + refs only, so approving NHL never turns NBA on. FAMILIES notes corrected for the three families.
- `nba_refs.py`: latest snapshot at or before the row's `ts_utc` (never later), TBA slots dropped, fewer than 2 names abstains, tampered manifest refused, 30-team name map.
- `MUSE_CONSUMERS.toml`: my three rows (nba referees, nhl officials, nfl injury timing). `running_inventory.py`: one row for the new key. GG-2070 / GG-2071: evidence lines.
- Tests: `tests/test_w159_3_muse_nba_refs.py` (10). Ran locally: that file, w153_5 snapshots, muse_consumers, nba_depth, nba_depth_wiring, running_inventory, asset_registry, runtime_registry: 101 pass.

## Memory cost
Reader alone: peak ~118 KiB on the 17 real files (cache of 4 day files). Disk: 17 real files = 68 KB (NOT vendored into the repo here). The 4.4 MiB I measured end to end is mostly `nba_depth_profiles()`, which `filter_supply` already loads. Box memory impact if switched on: negligible next to the 280 MB bar; not measured on the box.

## Not verified
- Anything on the box: nothing was switched on or run there.
- Whether the 12-15 Muse message was sent, and what jobs Muse actually enabled.
- NHL API crew coverage: one game checked. Pre-game assignment vs actual crew not compared.
- NFL timing uses Muse's past (multi-run) cadence and my one-run simulation (single run 75 min before the last kickoff); not Muse's real schedule for 12-16..12-22. NFL kickoff stamps from the file's ET text, treated as EST.
- NBA name match used the 2025 register; the 2026-27 row's profile is that same file by the prior-season rule.
- Real NBA files were fetched read-only at pin 8243720d into the scratchpad, not the repo.

## TO RUN / window actions
- Wire (window, one line, own block): `out.update(nba_refs.depth_inputs_for_row(row))` in `filter_supply._default_depth_inputs`; guard tests first (W97).
- Switch-on (Earl by name, memory green): vendor `--sport nba --kinds refs` at the pin, then `PM_MUSE_SNAPSHOT_VENDOR=on` + `PM_MUSE_SNAPSHOT_FAMILIES=nba:refs`. Nothing else turns it on.
- Send Earl the three lines in the table for the next Muse message.
