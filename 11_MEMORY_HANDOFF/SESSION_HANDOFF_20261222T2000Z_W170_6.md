# Session Handoff — 2026-12-22T20:00Z

<!-- session-meta
task_id: W170.6
tier: MICRO
timestamp: 2026-12-22T20:00:00Z
commit: ee3144f
one_line_summary: W170.6: land_wave.py builds a wave's integration PR; Wave 169 replay matches #855 (87 open, same keys)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: none
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
`scripts/land_wave.py <pr> ...` merges a wave's PRs into `w<wave>-land-all`, does the safe merges, stops (exit 2) on the rest, runs prepush and opens one PR (draft if not CLEAN). It never merges to main.

Replay of #848-#854 on ef58bea, never pushed: prepush CLEAN; OPEN 87; box_tasks (242), registry (129) and gap ids (699) equal #855; nav and log files identical. Differences: entry order; two blank lines; GG-2166 archived by the retire step (#855 left it live); two hand edits of the window (`EVIDENCE_PACK_SW11.md`, `test_w165_5`).

Tests (`tests/test_land_wave.py`, 10): log union; edited log row stops; gap merge with both sides retiring; gap entry edited both ways stops; keyed union; box key clash stops; env key clash stops; duplicate GG id renumbered; non-append conflict stops; push path opens a draft PR listing every FAIL.

## METHODS
M9: scripted, refuses rather than guesses, never reuses a branch. Failure modes checked: M9's box-memory, price-archive and money-cap modes do not apply (Mac-side, no price data, no caps). Merge-queue search: union drivers are not reliably honoured by GitHub, so files are three-way merged by entry or key.

## TO RUN
Next land-all, from a fresh checkout of main: `python3 scripts/land_wave.py <pr> <pr> ...`

## OPEN FOR THE WINDOW
On a STOP, resolve by hand or fix the PR, remove the worktree and branch, rerun.

## NOT VERIFIED
- A real push and `gh pr create` (stubbed only).
- Renumbering on real PRs (Wave 169 had no collision).
- That CLEAN means green CI: #855 needed a test fix the replay's prepush did not flag.
- Commit messages and file names are not renumbered (names are reported).
