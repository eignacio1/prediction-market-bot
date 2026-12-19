<!-- session-meta
task_id: W166.5
tier: STANDARD
timestamp: 2026-12-19T09:30:00Z
commit: b29b79f
one_line_summary: W166.5: NHL producer measured on the box (9/9 built, 167.6 MB, 25.7 s); NHL scratch / challenger / acceptance keys built and exercised locally; board-mode horizon defect fixed; box steps 2-3 TO RUN after merge.
gg_touched: GG-2090
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: DEPTH D6 / BREADTH B1
gap_measure: D6, B1
gap_delta: NHL engine on the box: built nothing measured -> 9 of 9 games built (producer dry run). Priced-by-family and engine-vs-mid not yet measured on the box.
pattern_sweep: board-mode rows had no horizon for any sport (NBA / NFL producers do not stamp tip_utc yet); acceptance per-game checkpoint pattern is generic (opt-in --rows-cache)
surface_delta: 0 running; 4 new allowlisted read-only box keys (board_draws_nhl_scratch_run / _challenger / _read, board_anchor_accept_nhl)
-->
# W166.5 close: NHL engine on the box

**Last reviewed:** 2026-12-19. Kelly 0, challenger only, nothing installed. Numbers and the TO RUN list: `12_EXPLORATORY/board_anchor/RESULT_W166_5.md`.

## Done
- **Box, step 1 (ran):** `board_draws_nhl_dry` 06:42Z: 9 built, 0 skipped, 25.7 s, 167.6 MB, 61 KB/game. GG-2090's close line is met for the build: set it RESOLVED with that result file.
- **Fixed:** board-mode challenger rows had no horizon (all routed NO_BET `started_or_unparseable`, every sport). `produce_nhl` stamps `tip_utc`; `run_board_challenger.py --board` derives the horizon from it.
- **Built:** `coverage.py --sport nhl` (tips from the event-store schedule, cap 2026-12-14T00:00Z = H-POOLED-1's start), NHL stand-in constants, `--alt standin` (engine vs stand-in column), resumable acceptance (`--rows-cache`, `--deadline-s`, code-tagged checkpoint, admission before any settlement read), `scripts/board_challenger_family_read.py`. Keys: `board_draws_nhl_scratch_run`, `_scratch_challenger`, `_scratch_read`, `board_anchor_accept_nhl`.
- Tests: `tests/test_w166_5_nhl_board.py` (10); isolation + W165.3 suites pass.

## Not done
- Steps 2 and 3 on the box: the keys exist only once this is on main. No NHL engine-vs-mid number exists yet; none is claimed. Stretch (periods): priced locally from the period split (320/328 rows priced on a fixture), unscored (no archived period quotes).
- NBA / NFL producers still stamp no tip (their board rows are horizon-less).
- Local `prepush_check` ran once before the isolation fix (1 failure, now fixed); the final run is the PR's.

## Install line for the window
None: nothing runs unattended. Window requests after merge, outside 16Z-04Z: `board_draws_nhl_scratch_run`, `board_draws_nhl_scratch_challenger`, `board_draws_nhl_scratch_read`, then `board_anchor_accept_nhl` repeated until `STATUS: COMPLETE`.

## Memory numbers for the gate
Producer: 167.6 MB peak / 25.7 s for 9 games (cap 250 MB). Acceptance key scope 400 MB, self-limit 340 MB (first box run will measure; the store load is ~155 MB peak, then ~one archive day ≈ 100 MB).

## Strategic Decisions This Session
| Decision | Where |
|---|---|
| NHL acceptance capped before 2026-12-14T00:00Z (H-POOLED-1 window unread); admission before settlement; resumable run | DECISION_LOG 2026-12-19 W166.5 |

## One thing pending
Merge PR #828 (CI `test` was re-running after a fixture fix; not merged by this session), then the four box requests above. Paper bet count / G6: not re-checked this close-out.

## Resume
`gh pr view 828`, then `gh workflow run box_tasks.yml -f task=board_draws_nhl_scratch_run` (outside 16Z-04Z).
