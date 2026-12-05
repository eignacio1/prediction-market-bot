<!-- session-meta
task_id: W146.4
tier: MICRO
timestamp: 2026-12-05T17:20:00Z
commit: 7cc5030
one_line_summary: W146.4: demo_fill_markout_retire task built (cron line only, refuses before 12-08 10:00Z, not run); session guard refuses a stale base at session start; the handoff is gated on the session's commits being on origin/main (squash-aware). PRs #724, #728 merged.
gg_touched: GG-2054
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (box memory headroom; lost blocks)
gap_delta: memory not measured (nothing installed or run); lost-block path closed at session start (guard) and at close (landed gate), tested on fixture repos
pattern_sweep: swept .claude/ scripts/ CLAUDE.md for session_guard.sh callers (session-start.md, new_session_worktree.sh, CLAUDE.md Step 0 now say --session-start) and for generate_session_artifacts.py callers (session-end.md Step 6-gen text updated)
surface_delta: none (no cron/service added or retired; the retire task is allowlisted and not run)
-->
# W146.4 handoff - markout collector retire task + lost-block guards (PLUMBING, GG-2054)

## For Earl: the approval line
> **`demo_fill_markout_retire`** — approve by name, not before **12-08 10:00Z**. It removes only the idle collector's cron line (it has written 0 rows since 11-19 and reads ~116 MB of log every 10 min). The script, its 33,535 old rows and the registry entry stay. It reads the crontab back to prove the line is gone; the registry flips to retired in a separate change after that. Read-only check first: `demo_fill_markout_retire_readback`.

## What changed (all merged; PRs #724, #728)
- **Retire task** `scripts/demo_fill_markout_retire.py` + box_tasks `demo_fill_markout_retire` / `_readback`. Refuses before 2026-12-08T10:00Z in code. Backup-or-abort; only the collector line (and its comment block if empty) goes; readback re-reads the crontab and errors if the line remains or any other line moved. Registry entry untouched on purpose (alarm keeps watching until the line is proven gone).
- **Precondition checked:** arm-order markouts and E3 do not need the collector. `arm_orders_read.py` gets markouts from `placement/join.py` (own fills pull + candles) and imports only `paginate_fills`; E3 uses no markouts. `demo_fill_forward_report.py` still reads the kept `markouts.jsonl`, and its own docstring says the collector never read arm orders. Criterion (c) on shadow orders stays NOT_EVALUABLE beyond the 33,535 rows, as it already is.
- **Guard** `session_guard.sh --session-start` (session-start.md, new_session_worktree.sh hint and CLAUDE.md Step 0 call it): behind = merge-base..origin/main; exit 1 when > `PM_GUARD_MAX_BEHIND` (default 200) and the fetch succeeded; fetch failure prints FETCH FAILED and exits 0. Default mode reports the same numbers and never refuses. Not run before each commit.
- **Landed gate** `scripts/session_landed_check.sh`: `git branch -r --contains HEAD` has origin/main, else every commit has a patch-equivalent on main (`git cherry`), else a merged PR whose head is exactly HEAD. `generate_session_artifacts.py` calls it and refuses to write; session-end.md Step 6 says land first, then handoff. Override `PM_SESSION_END_ALLOW_UNLANDED=1` is loud and must be named on the handoff's first line.
- Tests: `tests/test_w146_4_plumbing.py` (31) on throwaway repos with a real bare origin, `gh` stubbed. Neighbouring suites (box_tasks, guard staleness, session_meta, collector, registry, ledger-read lints) pass; CI green on both PRs.

## Found while doing it
My first gate refused every squash-merged branch (this repo's PR flow never leaves HEAD an ancestor). Caught on #724's own branch, fixed in #728 before anything depended on it.

## What I did NOT verify
- **Nothing ran on the box.** The retire task, its readback and the crontab behavior are tested against an in-memory crontab only; the real `crontab` binary path (`aci._crontab_read/_write/_backup`) is the shared one the other installers use, but not exercised here. Memory headroom is therefore unmeasured: no claim that the switches now fit.
- That the live crontab line sits inside the W81.1-B comment block (the script handles both; unconfirmed).
- The `--session-start` threshold of 200 is a judgment (about two days of main), not derived. A real block that starts a long time after its worktree was made could trip it; the remedy is a fresh worktree.
- The Mac root checkout is still on `w120-2-candidate-arms`, 1,161 behind (GG-2054's operator part stays OPEN). I did not touch it, its 23 uncommitted files, or the rescue branch. I worked in a fresh worktree.
- The SESSION_CLAIMS closure row uses a plain ancestor test, so it still reads "MERGED: NO" for squash-merged branches (pre-existing, not changed here; `close_session_claim.sh` was not read).

## Strategic Decisions This Session
None — implementation only. Retirement is queued as Earl's approval line above.

**One thing pending:** Earl's approval of `demo_fill_markout_retire` on/after 12-08 10:00Z, then readback, then the registry-flip change.
**Resume:** `bash .claude/hooks/session_guard.sh --session-start`; read this file; PRs #724, #728.
