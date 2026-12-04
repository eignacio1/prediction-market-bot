<!-- session-meta
task_id: W143.4
tier: STANDARD
timestamp: 2026-12-04T19:50:00Z
commit: see PR #708
one_line_summary: W143.4: NBA S7 rotation_out split pre-registered and logged (kept:false, orders unchanged); PM_NBA_BOX_SOURCE now reaches the box-score jobs, ships OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) NBA
gap_measure: D5(b) NBA (personnel / availability: aggregated -> applied as a logged tree split)
gap_delta: seat count unchanged (2 aggregated / 3 interpreted / 11 applied of 17, before and after); DOCTRINE-strict: S7 pre-registered, 0 scored rows
pattern_sweep: grep PM_NBA_BOX_SOURCE / source_selected / LOGGING_KEYS / load_logging_switches across src scripts tests deploy: two readers (props refresh, player backfill), both now load the loader first
surface_delta: 0 runtime components (no cron, no service)
-->
# Handoff W143.4 — S7 rotation-out split + PM_NBA_BOX_SOURCE reach

## What changed
- `PM_NBA_BOX_SOURCE` is a `LOGGING_KEYS` entry (`logging_switches.py`); `nba_player_box_backfill.py` calls `load_logging_switches()` before choosing a source; props runner comment updated; `deploy/demo_fill.env` carries `#PM_NBA_BOX_SOURCE=apisports` (OFF).
- S7 `rotation_out@side` / `@total` (EXP-NBADEPTH-003): `nba_depth.rotation_out_leaves`, input `nba_pam_inputs.nba_rotation_inputs` (top-5 expected rotation vs league injury report `Out`, cache-only), wired as `default_supply` `depth_inputs`. Leaves both/home/away/none_top_out, else `unknown`. In no `nba_depth_v2.json` entry; kept:false.
- PREREG `12_EXPLORATORY/nba_rotation_out/PREREG.md`, doctrine row H-DEPTH-NBA-S7, `D5B_TABLE.md` (before / after, not-verified).

## D5(b) NBA before / after
Seat count identical (2/3/11 of 17). Personnel row: S3 logged-only (closed thin) -> S3 + S7 pre-registered logged split, 0 scored rows.

## Switch path proof
`tests/test_w143_4_nba_rotation_out.py::test_switch_path_off_unchanged_on_appends`: real `main()` of the backfill, env file commented -> ESPN only; uncommented -> API-NBA only. Environment value wins; no `ARM_*` key enters.

## Window checklist
1. S7 is `unknown` on every row until `PM_PAM_SPLITS` / `PM_ARCHIVE_SPLITS` goes on (same memory gate as W142.2: `mem_sample_read` GREEN, lowest hour >= 280 MB). Then confirm a flag-on NBA row carries a known `rotation_out@side` and that `data/raw/nba_injury` is populated for the routing process.
2. Flip `PM_NBA_BOX_SOURCE` only with the equality proof EQUAL (or a DECISION_LOG line accepting the 4-of-1,000 off-by-one), after checking the Look 2 population.

## NOT verified
Nothing ran on the box; no live row carries a known S7 leaf; the injury-cache path is read by name only; leaf shares and the known share of real boards not measured; name-match misses not measured; S7 tests patch the schedule lookup; 590 tests passed over 49 related files (py3.9, `tomllib` file skipped), not the full suite.

Pushback: none. Surface: no live component. Dependencies: memory gate before switches; equality proof before the box-source flip.
