# Session Handoff - 2026-12-10

<!-- session-meta
task_id: W157.4
tier: STANDARD
timestamp: 2026-12-10T02:26:08Z
commit: see PR
one_line_summary: W157.4: memory round 4 - silent_arms 206->125 MB, demo_fill_forward_report 450->290 MB, calibration_engine 402->74 MB on box-sized synthetic fixtures (Mac), output identical; run_nhl_shadow_staked unchanged (77 MB precomputed / 194 MB fallback), GG-2078 registered
gg_touched: GG-2060, GG-2078
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (memory gate: evening hourly minimum >= 280 MB)
gap_delta: GG-2060 stays OPEN (Mac fixtures only; closes on box evidence from mem_sample_read); GG-2078 opened (NHL precompute stamp)
pattern_sweep: same defects searched in src/ scripts/ tests/: whole-column parquet reads (not fixed, listed below), whole-text cache reads (json.loads(read_text()) in 64 scripts, not touched), repeated schedule reads inside silent_arms (fixed), full-row copy in the calibration score shim (fixed; the only caller is _score_rows). Consumers of load_settled / slim_policy_event / slim_arm_event enumerated: first_look_report, mlb_season_lookback, proof_calendar still get whole rows from load_settled; the old public names are kept
surface_delta: 0 (no cron, service, install, switch or box task; 3 test harnesses and 3 fixture builders under tests/)
-->

# W157.4 handoff - memory round 4 (GG-2060)

**Built default-ON where a path was replaced (no flag), nothing switched on, no box action.** All numbers: Mac, python 3.9.6, `ru_maxrss`, SYNTHETIC fixtures sized from the box figures I could find. **Box RSS NOT verified.** The PR is open; I did not merge it and pushed nothing to main (the evening-window jobs change on the next deploy, so the merge is the window's, as with #760).

## Before / after (box-sized fixtures; output byte-identical)
| job | before | after | identical output |
|---|---|---|---|
| silent_arms (`compute`, 27 arms) | 206.3 / 201.7 MB | **121.7-124.2 MB** | result sha 9432f87f... same |
| demo_fill_forward_report (main, fake client) | 449.8 / 447.8 MB | **285.0-293.3 MB** | report.json 74bb9e72... and cache.json 400c4e15... same |
| calibration_engine (run, 20 cells) | 401.5 MB | **74.4 MB** | result sha 25432893... same |
| run_nhl_shadow_staked (W151.1 box fixture) | 77 MB precomputed / 194 MB fallback | **unchanged, no edit** | on_row sha bfe18839... and decision sha e36b452e... same on both paths |

Fixtures (generated, not committed as data): `tests/fixtures/mem_w157_4/build_{silent,report,calib}_fixture.py` (SPEC in each docstring: what is read from the box and what is an estimate). Harnesses: `tests/w157_4_{silent,report,calib}_harness.py` (sha of the output + peak RSS). Rule 3 kept: the report only ever ran on a fixture with a fake client; its summary line is swallowed.

## What changed
- **silent_arms** (`pregame_shadow/silent_arms.py`): the MLB games cache read all ~60 columns of two parquets (+107 MB over pandas); it reads the 4 it uses. NFL schedule: 2 of ~50 columns. Each schedule source (NFL, NBA event store, NHL JSON, NBA season JSONs) is read once per pass and shared by the arms that judge against it (it was 7, 10, 4 and 4 reads; a failing source still fails every arm that reads it, same note). The 12 MB `audit_mlb.jsonl` tail streams line by line instead of a string plus a list (+34 MB). Floor left: pandas + pyarrow imports (~72 MB here).
- **demo_fill_forward_report**: policy rows are slot objects (`_PolicyRow`, 340k rows: ~140 B vs a 360 B dict + response dict), repeated order / row / position ids and identical error responses share one object; skip and would-order arm rows are slots too (placed orders stay dicts: `placement.join` and `arm_orders_read` take them whole). The forward cache is read BEFORE the event log with `json.load` (no second whole-file string) and an `object_pairs_hook` that shares the short repeated strings; it is written by `JSONEncoder.iterencode` into the same tmp + fsync + replace discipline (bytes equal `json.dumps`). All public names, signatures and CLI flags kept (the W138.4 test still passes).
- **calibration_engine**: `iter_settled(cell, keys)` streams settled rows through `normalize` (the old `load_settled` held the raw list and the normalised list at once); `evaluate_cell` keeps the 14 fields the engine reads (`EVAL_ROW_KEYS`; the NHL join's ledger rows are cut the same way plus `event_ticker`). `load_settled` still returns whole rows for other callers. The score shim copies the 7 fields `scoring.score_cell` reads instead of the row.
- **run_nhl_shadow_staked**: nothing. See GG-2078.

## Guard tests (W97)
`tests/test_w157_4_memory_cuts.py` (20 tests: both goldens from the PRE-change code, tail / stream equality incl. CRLF and cut lines, schedule-read counts, column-narrowed reads vs the whole-column read, slot rows vs dict rows through `build_report` / `intended_sides` / `assignment_check` / the arm join, cache bytes, failed streamed write leaves the old file, `iter_settled` vs a verbatim copy of the old `load_settled` on all four sports incl. NHL duplicates, a **recorder** that fails if the engine reads a settled-row key not in `EVAL_ROW_KEYS`, slim vs whole rows give the identical `run()` result). Also run and green: every test that names these files (46 files, 959 tests incl. the new ones), `tests/test_no_param_ledger_reads.py` (6), `scripts/asset_registry.py check` GREEN. Local py3.9 has no `tomllib`; I ran with a shim that re-exports `tomli` (not committed); CI is 3.11.

## Window readback lines (after deploy; what mem_sample_read must show)
1. **silent_arms**: per-process minima at 00Z-07Z: `prediction_market_bot.pregame_shadow.sil` should read below its 12-09 values (130 / 136 / 141 / **160** / 142 MB). Projected from the Mac ratio (0.60): about 80-100 MB. **Projected, not measured.**
2. **demo_fill_forward_report** (11:30Z): the 12-09 reading was 349 MB; projected from the Mac ratio (0.64): about 220-230 MB. Projected.
3. **calibration_engine** (13:53Z): 12-09 reading 137 MB. No projection: the fixture's settled row counts are estimates, and the cut is proportional to settled-row bytes; read it.
4. **run_nhl_shadow_staked**: see TO RUN 1.
- **Expected evening lowest hour after deploy (projected):** the 12-09 evening low was 252 MB at 04:39Z (silent_arms 160 + run_t4_mlb_live 133). If that overlap recurs with silent_arms about 60 MB smaller, about 310 MB (above the 280 bar); if `t4_mlb_stop` has run, higher. Every other 00Z-07Z hour on 12-09 was >= 339 MB already. **Not verified; one evening is not a green evening.**

## TO RUN (window; none filed by me)
1. `activation_read` (light) - W155.5's list item: for GG-2078, the `NHL_PRECOMPUTE_FALLBACK` lines since 04:23Z on 12-09 and their reasons.
2. After deploy, `mem_sample_read` after two evening slates and one day-time pass (11:30Z, 13:53Z).
3. Avoid deploying `nhl_engine/filters.py`, `nhl_engine/factors_w112.py` or `decision_trees/filters/nhl_depth.py` after 13:29Z without re-running `run_nhl_event_store_refresh.py` (GG-2078).

## Candidates found, not fixed (outside this block's files)
`scripts/run_mlb_pregame_shadow.py:89-92` reads the whole MLB games parquets (same defect as silent_arms had; MLB is idle until 2027); `nba_engine/live.py:355`, `live_v2.py:255`, `live_v3.py:259` read whole `team_game` parquets; 64 scripts do `json.loads(path.read_text())` on state files.

## Not verified
- Anything on the box: RSS of any job, that the precomputed NHL file is accepted, the evening minima. Mac RSS includes a heavier interpreter and libraries than the box; ratios are a guide only.
- Fixture sizes: MLB / NFL schedule row counts, the arm-order log, the markout file and the calibration settled counts are estimates (the box reads I have list non-ledger files >= 3 MB and the policy log / cache sizes only).
- The cache hook and slot rows were tested for equal output on synthetic rows only; a box cache or log with a shape the fixture lacks (a non-dict row, a non-string `ticker`) is covered by the same code paths as before but was not run.
- py3.11 / box python 3.9: tests ran on 3.9 only; CI runs 3.11.

## Strategic Decisions This Session
None for Earl. Judgment calls in DECISION_LOG: NHL runner left unchanged on evidence; merge left to the window.

## One thing pending
The window: merge the PR (CI green first), deploy, then `activation_read` + `mem_sample_read`. Paper bet count vs G6: not re-checked this close-out (see live governance scan).
## Resume
`git fetch origin && git log origin/main --oneline -5`; read this file, then the newest `mem_sample_read` in `04_EXECUTION/BOX_TASKS/results/`.

**TRUNCATED AT STEP 8 (merge): PR #790 not merged, no CI checks had reported; registered T-763. generate_session_artifacts.py not run (refuses until landed): re-run it on this file after the merge.**
