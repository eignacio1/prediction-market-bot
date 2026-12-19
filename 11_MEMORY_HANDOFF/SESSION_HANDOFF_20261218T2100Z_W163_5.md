<!-- session-meta
task_id: W163.5
tier: STANDARD
timestamp: 2026-12-18T21:00:00Z
commit: 7bf7e8d
one_line_summary: W163.5: NHL board inputs built (frozen fit + upcoming-game row + Muse goalie PIT GSAx); local dry run 11/11 games built, 155 MB, 9 s; GG-2090 PARTIALLY RESOLVED until the box dry run.
gg_touched: GG-2090
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: DEPTH D6 / BREADTH B4
gap_measure: D6, B4
gap_delta: NHL producer: refuses every game (nhl_inputs_not_on_box) -> builds every scheduled game locally (11/11). On-box value not measured.
pattern_sweep: raw play-by-play never held whole (streamed game chunks) - applies to any producer reading events_<season>.parquet; Kalshi->store team codes (LA NJ SJ TB) swept in box_sources only
surface_delta: 0 running (no cron, no registry entry, no new box key)
-->
# W163.5 close: NHL board inputs

**Last reviewed:** 2026-12-18. Kelly 0, challenger only, nothing installed, no box contact.

## What changed
- `models/nhl_engine_board_v1.json` (+ `.sha256`, force-added: `models/` is gitignored like the others): fit once on store seasons 2021-2025 (2026-27 never in it). Test pins the sha.
- `nhl_engine/frozen.py`: fit, loader (refuses an edited file), `UpcomingRows` (placeholder row at the tip), `goalie_gsax` (named starter on the proxy's own scale).
- `NhlBoxSource` serves both + Muse goalie rows <= as_of. `nhl_inputs_not_on_box` is gone from the producer (the generic `blocked` mechanism stays in the script).
- `12_EXPLORATORY/nhl_board_inputs/`: fit script, parity, slate report, PREREG draft for the fit window (Earl's to freeze).

## Numbers (local, macOS; the box measures its own)
| | |
|---|---|
| Fit | 5,248 games 2022-25, p_home_ot 0.523, tie_odds 1.474, **k = inf (Poisson)** |
| Parity | row_for == one-shot frame, 47 finished 2026-27 games, max diff 1.3e-18 |
| History cost | two kept seasons vs full history: lam diff sd 0.066, max 0.18 per side, mean ~0 |
| Slate, 11 games, 20k draws, `board_draws_produce --dry-run` | built 11, skipped {}, 8.7-9.8 s, peak 154-156 MB, 61 KB/game |
| Memory fix | 721 MB -> 155 MB by streaming events in whole-game chunks (the box key caps 250 MB) |
| Goalie | 2026-12-15 slate: all games used the `2026-12-15T22:00:00Z` Muse snapshot; confirmed -> `snapshot_confirmed`, likely -> `snapshot_expected_unconfirmed` |

## Not done / not verified
- **GG-2090 is PARTIALLY RESOLVED, not closed.** Its close line is the on-box `board_draws_nhl_dry` (written > 0, no `nhl_inputs_not_on_box`); that needs this merged and one request outside 16Z-04Z. The box's peak RSS and seconds per slate (item 4, joins 163.4) are the box's numbers, not the macOS ones above.
- Box unknowns that could still skip games: whether the box's `games_2026.parquet` carries the FUT schedule rows (`game_not_in_schedule`), and the Muse directory path (`NHL_MUSE_DIR`, legacy-resolved). Both are counted skips with a reason, never a default.
- `k` is infinite: GG-2155 (home x away sign and shape) still applies to NHL draws; use its `joint_version` once it is wired for NHL.
- Stretch (period / team-total families through the challenger on the scratch store) not attempted.
- Full local test suite not run; ran the NHL, board-draws and new tests (all pass). `prepush_check` result: see the PR.

## Resume
After merge, at or after 04:00Z: `gh workflow run box_tasks.yml -f task=board_draws_nhl_dry`, read the result, then update GG-2090 to RESOLVED with the box line (games, skipped, seconds, peak RSS).
