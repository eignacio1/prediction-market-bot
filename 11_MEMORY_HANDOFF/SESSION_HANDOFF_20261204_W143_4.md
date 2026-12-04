<!-- session-meta
task_id: W143.4
tier: STANDARD
timestamp: 2026-12-04T19:50:00Z
commit: 8103e5ff (PR #708, merged)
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

## Strategic Decisions This Session
| Decision | Why |
|---|---|
| S7 input gated on `PM_PAM_SPLITS` / `PM_ARCHIVE_SPLITS` | Keeps the player-store load behind the W142.2 memory gate; window to confirm |

## What changed
- `PM_NBA_BOX_SOURCE` in `LOGGING_KEYS`; backfill loads it; shipped commented OFF. Proof: `test_switch_path_off_unchanged_on_appends`.
- S7 `rotation_out@side/@total` (EXP-NBADEPTH-003): top-5 expected rotation vs league injury report `Out`, cache-only; logged in `depth_leaves`, kept:false, cannot move an arm. PREREG, doctrine row, `D5B_TABLE.md` in `12_EXPLORATORY/nba_rotation_out/`.
- D5(b) NBA seat count unchanged (2/3/11 of 17).

## One thing pending
Window: switches on only after `mem_sample_read` GREEN; then confirm a flag-on row has a known S7 leaf and `data/raw/nba_injury` is populated. Box-source flip only on an EQUAL proof or DECISION_LOG line.

## NOT verified
Nothing ran on the box; leaf shares and name-match misses unmeasured; S7 tests patch the schedule lookup; 590 related tests, not full suite.

## Resume
`gh pr view 708`; read `12_EXPLORATORY/nba_rotation_out/D5B_TABLE.md`.
