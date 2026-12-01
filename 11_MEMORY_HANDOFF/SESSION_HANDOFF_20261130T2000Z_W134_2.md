<!-- session-meta
task_id: W134.2
tier: STANDARD
timestamp: 2026-12-01T00:55:00Z
commit: 4ea924a
one_line_summary: W134.2 memory alarm, install memory gate, ledger-read CI test and ADR-0079 merged (PR #638); GG-2014 stays open.
gg_touched: GG-2014
adr_touched: ADR-0079
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: memory signals alarmed 0 -> 3; install memory gate 0 -> 1; ledger-read allowlist baseline 104 entries / 159 reads (tests/ledger_read_allowlist.txt @ 4ea924a)
pattern_sweep: AST scan of src/ and scripts/ for whole-file ledger reads -> 88 files, allowlisted; memory consumers enumerated (healthcheck.sh, runtime_registry.py, state_of_the_bot.py, install gate); merge surfaced mem_sample_install.py, marked ledger-read-ok
surface_delta: 0
-->

# Session handoff — W134.2 PLUMBING GUARDRAILS (2026-11-30)

**vision_pillar:** PLUMBING (GG-2014). **gap_measure:** memory signals alarmed 0 -> 3 (healthcheck, SURFACE BUDGET/session scan, STATE_OF_THE_BOT); new-install memory gate 0 -> 1; whole-file ledger readers 159 reads / 104 allowlist entries (may only shrink).
**surface_delta:** 0 (no cron/service added; `memory_guard` is a check inside the existing healthcheck run).
**pattern_sweep:** whole-file ledger reads swept across `src/` and `scripts/` by AST scan (88 files) -> allowlist; memory consumers enumerated: healthcheck.sh, runtime_registry.py, state_of_the_bot.py, install gate.

## Guardrails, tests, and the stems behind the threshold
| Guardrail | Where | Tests |
|---|---|---|
| Memory alarm: FAIL if MemAvailable < 250 MB or any OOM kill in 24 h; names top 3 by RSS and killed process | `src/prediction_market_bot/memory_guard.py`, `deploy/healthcheck.sh` check 15 | `tests/test_memory_guard.py` (10), `tests/test_healthcheck.py` (+5) |
| SURFACE BUDGET RED + session scan + STATE_OF_THE_BOT memory line | `scripts/runtime_registry.py`, `scripts/state_of_the_bot.py` | `tests/test_runtime_registry.py` (+3), `tests/test_w130_5_state_of_the_bot.py` (+1) |
| Install memory gate: `min_available_7d - peak_mb >= 250`; `peak_mb` + `peak_source` registry fields | `scripts/lib/install_memory_gate.py`, RUNTIME_REGISTRY.toml header | `tests/test_install_memory_gate.py` (6) |
| No new whole-file ledger reads; allowlist never grows vs origin/main | `tests/test_no_whole_file_ledger_reads.py`, `tests/ledger_read_allowlist.txt` | 5 tests |
| Ledger rotation design | `03_DECISIONS/ADR-0079_ledger-rotation-segments-and-index.md` (PROPOSED, design only) | n/a |

**250 MB derivation:** largest post-fix single-job peak 211 MB (nba_player_points T3) + ~18% margin. Cross-check stems (`04_EXECUTION/BOX_TASKS/results/`): `20261129T0217Z_box_memory_read` and `20261129T0524Z_box_memory_read` (largest pre-fix killed process 240.5 MB; healthy idle 568 MB; post-fix peaks 131.7/149.3/133.5 MB); bad reads 39-137 MB in `20261126T0452Z`, `20261129T0003Z`, `20261129T0017Z`.

Local result: 81 passed across the six test files; `runtime_registry.py check`: 117 entries, 0 unreviewed.

## NOT verified
- The 211 MB figure is ps-sampled over ssh, with no stem file of its own.
- The new healthcheck check 15 and `--json` probe have not run on the real box (journalctl access, /proc parsing there); only on fake inputs.
- Allowlist growth check needs `origin/main` to be fetchable in CI; it skips with a stated reason otherwise. The first run is baseline.
- The ledger scanner is heuristic (reads via helpers in other modules that do not name the path are missed); the allowlist is a floor, not a proof. Sizes in ADR-0079 beyond the two big ledgers are unmeasured.
- A full-suite run was not done; only the six affected test files plus the registry check.

## Follow-ups
- **W134.6:** wire `install_memory_gate` into the five already-approved installs (they use `aci.gate` in `scripts/archive_cron_install.py`, deliberately untouched here; a test pins that they do not import the gate yet).
- ADR-0079 implementation is a later wave (library, reader migration, rotation cron install needing operator approval by name).
- GG-2014 stays OPEN (W134.2 note added).
