<!-- session-meta
task_id: W169.3
tier: STANDARD
timestamp: 2026-12-22T05:56:00Z
commit: 5669c5b
one_line_summary: W169.3: GG-2166 resolved (NBA 3/3), props level correction and availability switch, both off; PR #850 open
gg_touched: GG-2166
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, BREADTH
gap_measure: NBA games with draws on the box; NBA prop log loss on later dates
gap_delta: 0/3 -> 3/3 (box 20261222T051905Z_board_draws_scratch_run); log loss .5002 -> .4857, mid .4699, not live
pattern_sweep: producer defaults pointing at data/raw/nba parquet: none left (GG-2163 covered it)
surface_delta: 0 (one box key and one switch, off; no cron or service)
-->

# W169.3 — NBA producer: GG-2166, level correction, availability (DEPTH)

**vision_pillar:** DEPTH (BREADTH for GG-2166). **gap_measure:** NBA games with draws on the box; NBA prop log loss on later dates.
**gap_delta:** 0/3 → 3/3 (box `20261222T051905Z_board_draws_scratch_run`); prop log loss .5002 → .4857 with the correction (mid .4699; not live).
**surface_delta:** one box key, one switch (off), no cron or service. **pattern_sweep:** no other producer default points at `data/raw/nba` parquet (GG-2163 covered it).
Built on PR #847 (W168), merged to main 2026-12-22T05:20Z.

## GG-2166 — resolved
Raw files: `nba_engine.live.load_history` reads schedule / team_box parquet under `exp_output/NBA_EVENTS/raw`; `NbaBoxSource` adds
`exp_output/NBA_EVENTS/current/team_game_2027.parquet` (sportsdataverse releases) and `data/raw/nba_props/{box,tips}.json`. Cause: see the gap entry
(inferred from timing). `board_draws_nba_dry` and the scratch run both built 3/3 (slate 26DEC22).

## Level
`12_EXPLORATORY/nba_level/RESULT_W169_3.md`. Adopted into `nba_engine/level_correction.py` for the four prop stats; game families not. Default "none";
the producer does not apply it, and it corrects marginals only, not same-game joints. Game routes unchanged (re-score written beside the frozen rows).

## Availability
`PM_NBA_AVAILABILITY` (default off) in `NbaBoxSource`: last starters-format snapshot strictly before `as_of`, W168.4 constants, stamped
`availability` with the snapshot time or why nothing was applied. It reads through the vendored reader, so it also needs
`PM_MUSE_SNAPSHOT_VENDOR` and `PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups`. Officially-Out players get no minutes and vacate nothing twice.
**It has nothing current to read:** Muse's lineup source is gone (GG-2070); vendored game rows end 11-24. The status format announced from 12-23
(W167.3) has no specified player fields, so it is not read.

## Keys TO RUN (after merge)
- `nba_current_season_refresh`

## Not verified
- The availability path on the box or against a real current snapshot (tests use built rows).
- The new box key on the box.
- The GG-2166 cause (timing inference).
- The correction on any price after 12-20, or against fills.

## Strategic decisions this session
| Decision | Why |
|---|---|
| Level offsets recorded for the four prop stats only; game families not adopted; default "none" | families did not improve on later dates |

**Bet count:** not re-checked. **One thing pending:** the window merges PR #850, then runs `nba_current_season_refresh`.
**Resume:** `/session-start`, then read this file.
