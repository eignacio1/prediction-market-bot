<!-- session-meta
task_id: W159.5
tier: STANDARD
timestamp: 2026-12-16T01:20:00Z
commit: see PR
one_line_summary: W159.5: NFL in-play switch-on readiness: dry run on the 12-13 / 12-14 slates, the flip as three prepared never-applied patches, a read-only readback task; installer would have duplicated the cron line (GG-2079)
gg_touched: GG-2037 (updated, stays OPEN), GG-2079 (new, OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1H (8 T4NFL cells: 0 writing today; ARITH +4 at stage 3, T5 registered-cell pin +4 at stage 2; FLOW stays 0 of 4)
gap_delta: none today (nothing switched on, nothing run on the box); the flip is now 3 applyable patches + a named readback
pattern_sweep: defect "installer matches crontab lines whole, so an edited line is appended beside the old one": grep -l missing_lines scripts/*.py = 19 installers, none with a replace path; only nfl_inplay_install patched (the only Wave 159 flip that edits an installed cron line); the other 18 listed in GG-2079
surface_delta: 0 live components. +1 allowlisted read-only box task (nfl_inplay_rows_read, not run). +1 install-class task name (nfl_inplay_switch_install) exists ONLY inside the prepared patch, not in main.
-->

# Handoff W159.5 (2026-12-16) — NFL in-play switch-on readiness

**Pushback up front (four things the block's text got wrong or I could not do):**
1. **There is no `deploy/*.env` flip.** The in-play runner reads `PM_NFL_INPLAY_*` from the **crontab command line** (`deploy/cron.nfl_inplay` + its `RUNTIME_REGISTRY.toml` `command`); `deploy/demo_fill.env` and the other env files hold no in-play key (grepped). So the "commented lines in the deploy env file" form would not be appliable by the installer; the prepared diff is a patch chain instead.
2. **"A one-line change" is one token per stage, three stages, one per green evening**, in the window's order (T5 first, ARITH second, DECISION_LOG 12-09): SOURCE (captures only) -> TIMER (prices T5; the unit is read from captures, not guessed) -> ARITH. Rows come at stage 2 (T5) and stage 3 (ARITH), not at stage 1.
3. **The installer would have double-run the line.** `nfl_inplay_install install` appends a changed line next to the old one (whole-line match): two runners on one flock, the old ESPN-path one can win. GG-2079. Stage 1's patch makes it replace (budget gate, backup, no other line touched, idempotent), under a new task name `nfl_inplay_switch_install`. **Whether the 12-08 22:14 PT delegation covers that name or Earl's yes by name is needed is the window's call; I did not decide it.**
4. **I made no real API-Sports call.** The key is box-only and `live=all` cannot be replayed (a finished game has no live row; the free plan serves `?date=` only for the day before to the day after today). The call counts are the replay's own accounting through the real `NflBudget`. This is a deviation from "through API-Sports' free endpoints".

## What is on the PR (all new files except one box_tasks line and the shared logs)
- **Dry run** `12_EXPLORATORY/nfl_inplay_switch/DRYRUN_W159_5.md` (+ 5 `replay_*.json`): Sunday 12-13 (13 games) and Monday 12-14 (1 game), switch ON, two game-length assumptions. **Calls 116 (60 + 56) and 43; every remaining slate through 01-10 needs at most 60 per UTC day of the 80 soft stop.** ARITH rows 28,840 / 2,240, T5 6,300 / 490 (upper bounds, synthetic books), FLOW 0. **Schema:** ARITH row = T5 row (47 keys) + `experiment`, `quarter`, `q4_overlaps_t5`; both contain every key of the ESPN-era row plus `source=apisports` and the API-Sports extras. No score printed or computed.
- **Prepared diff** `.../patches/flip_1_capture.patch`, `flip_2_timer_{remaining,elapsed}.patch`, `flip_3_arith_{remaining,elapsed}.patch`, never applied. Each stage's change to the cron line is exactly one token (asserted), the registry `command` mirror stays equal (asserted; `runtime_registry.py check` passes at the end state), stage 2 also promotes the 4 T5 cells to SHADOW and moves the pin in `test_pregame_shadow_framework.py` 76 -> 80. Runbook with the calendar, the per-stage steps and rollback: `FLIP_RUNBOOK.md`.
- **Guard test** `tests/test_w159_5_flip_patches.py` (9 tests, stage-aware: applies only later stages to a copy of today's files, checks env, mirror, runner, installer on a fake crontab incl. replace / idempotent / RED budget refuses / first install unchanged; skips what has landed; fails loudly if main drifts under a patch).
- **Readback** box task `nfl_inplay_rows_read` (`scripts/nfl_inplay_rows_read.py`, 1 line in `box_tasks.py`, `tests/test_w159_5_nfl_inplay_rows_read.py`, 6 tests): read-only, streams, counts and schema only. Per game day: installed `PM_NFL_INPLAY_*` and a duplicate-line warning, rows per cell split by `source` (ESPN-era rows share the ARITH files; EXP-003 forbids pooling), ARITH by quarter, captures with the distinct raw timer values, pass recency and skips, API-Sports calls vs 80 / 90 / 100, then `ARITH n/4 · FLOW n/4 · T5 n/4`. Verified on the replay's own output directory.

## Tests run (local, python3.11)
End state (all three stages applied to a copy of this PR): registry check clean; guard set (market_type_registry, nfl_inplay_shadow, nfl_shadow_safety, pregame_shadow_framework, silent_arm_windows, w142_6, w146_3_b1_honest, w148_5, w149_4, w156_3, execution_bands, runtime_registry, w159_5 x2, box_tasks, both ledger-read guards, healthcheck, project_ops): **346 passed, 6 skipped (the skips are the flip-patch tests retiring what has landed), 0 failed.** Also green: `rolling_backlog --check`, `gg_id_uniqueness_check`, `generate_gap_arm_index --check`, `runtime_registry check`, `asset_registry check`. `hypothesis_registry_check` lists 3 UNREGISTERED PREREGs (EXP-NFLINPLAY-003, EXP-NHLINPLAY-002, EXP_MLBENGINE_SPLIT_2027): pre-existing on main, not touched (no new hypothesis here); noted for the window since -003 is the ARITH test this flip serves. `wave_preflight_check`: its 2 findings (GG-2078, e1_restated_read) are the wave's own explained ones. Stage-2 tree earlier: 287 passed + 1 failed (the SHADOW pin, which stage 2 now fixes; re-ran that file: 14 passed). Stage 1 and 3 intermediate trees ran only the flip-patch test (green at each stage).

## TO RUN (the window; none filed by me)
- `TO RUN: nfl_inplay_rows_read` — baseline now (streams the in-play ledgers, so the window runs it outside 16Z-04Z): expect 0 apisports rows; ESPN-era rows 11-26 .. 12-03 only. Then the morning after the first game of each stage.
- `TO RUN: mem_sample_read` — the green-evening check each stage needs (>= 280 MB every hour 00Z-07Z).
- Stage tasks, only after the window rules on the approval question: `nfl_inplay_switch_install` per `FLIP_RUNBOOK.md`.

## Not verified
Anything on the box. The timer unit (the replay's is circular); API-Sports' lag and live body; the box's RSS and memory in 17-21Z with ARITH polling from kickoff (Mac peak 64 MB); the key in the box `.env` and the plan's 100 / day; disk for ~54 MB per Sunday (upper bound); the schedule times (nflverse, 12-16) and that 01-10 stays 16 games at 18:00Z; the patch chain on a main that has moved since 12-16 (the test says so if it has); the `nfl_inplay_switch_install` run itself (the installer was driven only through its injected crontab functions).
**Rule 3 disclosure:** while listing the 12-13 / 12-14 schedule I printed nflverse's `result` column (final margins) for those 14 games once. Nothing was computed from it and it appears in no file; the dry run reads those games' play-by-play only to drive the synthetic scoreboard, as the block asked, and prints counts and keys only.

## Strategic Decisions This Session
| Decision | Why |
|---|---|
| Patch chain instead of commented lines in a deploy env file | the switches are on the crontab line; a comment cannot be applied by the installer, a patch can and is tested |
| Fix `nfl_inplay_install` inside the prepared patch, not in main now | main's installer is the approved task; changing its behavior before the window decides the approval question would change what an approval means |
| New task name `nfl_inplay_switch_install` (same command) | the 11-25 approval was for the ESPN line install; a different effect should be approved under a different name |
| Did not file `nfl_inplay_rows_read` myself | it streams ledgers (COMMON_RULES_W159 rule 6) |
| No real API-Sports call | key is box-only, and the endpoint cannot return finished games |

**Resume:** worktree `../PM-worktrees/20261216T005431Z-w159-5-nfl-inplay-switch`, branch `session/20261216T005431Z-w159-5-nfl-inplay-switch`.
