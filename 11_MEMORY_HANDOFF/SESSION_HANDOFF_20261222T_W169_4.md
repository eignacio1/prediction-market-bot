# W169.4 handoff: engine-vs-market gap as a tree split (DEPTH)

vision_pillar: DEPTH
gap_measure: D5(b) applied splits; D6
gap_delta: D5(b) +1 split written and logged for the engine gap (it changes 0 routes today); D6 unchanged.
surface_delta: +2 cron lines for the board-engine runner (07:05Z, 14:30Z), registered paused; nothing installed.
pattern_sweep: `situation_from_row` passed lower-case sport to an upper-case leaf map, so every board row read leaf_not_in_map. Fixed
there. Other Situation builders (`decision_trees/shadow_route.py`, `scripts/run_ride_board.py`) were read, not changed; NHL casing from
the pregame shadow runner is not confirmed.

## Built
1. Gap split: `board_draws/challenger.py` (`gap_route`), `leaf_maps/engine_gap_w169.json`. Serving path unchanged.
2. Bands for every tip: `--part-slate` on the producer, plus 07:05Z and 14:30Z runs.
3. `PM_NFL_AVAILABILITY` (default off): inactives redistribution into the NFL draws, point-in-time checked.
4. Replay and counts: `12_EXPLORATORY/engine_split/RESULT_W169_4.md`. 0 routes changed; serving and challenger net 0.

## Schedule arithmetic
- Bands: T1 [12,48) h, T2 [4,8) h, T3 [0.25,1.0) h before tip.
- 11:00Z covers tips 15-19Z (T2) and 23Z on (T1). 07:05Z covers ~11:15-15:05Z (T2) and ~19:15Z on (T1). 14:30Z covers
  ~18:50-22:30Z (T2). Tips ~22:31-22:59Z get no T2 price; they still get the 07:05Z T1 price.
- Evening gate (>= 280 MB free, 00Z-07Z): both added runs start after 07:00Z, so they add nothing inside it.
- Largest measured produce step (NHL, 11 games): 47 s, 166 MB peak. Hour 14Z minimum free over 12-04..12-21 was 338 MB
  (median 488), leaving 172 MB; against the 300 MB unit cap, 38 MB. Hour 07Z minimum 329 MB, median 453.
- The runner waits for 250 MB free (up to 600 s) before a step.

## Not verified
- NFL and NBA produce memory on the box (NHL only was measured).
- The new runs on the box; `board_engines_install` shows no box result, so the runner may not be installed yet.
- Whether the ledger settle step dedupes repeated ticker x band rows now that there are three runs a day.
- **NFL inactives timing:** vendored snapshots are mostly stamped after kickoff (2026-12-20: all 12 rows at 23:59Z, kickoffs from
  17:00Z), and no scheduled run falls after inactives post. With the switch on, scheduled runs would mostly stamp
  `not_applied:no_snapshot_before_as_of`. It needs earlier capture and a near-kickoff pass before it does anything.

## For the window
- After merge: `board_engines_install` re-run picks up three cron lines (installs need the operator's approval by name).
- `PM_NFL_AVAILABILITY` stays off.

## PARKED 2026-12-21 (operator closing the laptop)
**Built and committed locally; NOT pushed, no PR.**
- Branch `session/20261222T051205Z-w169-4-engine-splits`, with origin/main merged in.
- Tests on the merged branch: 1351 passed, 3 skipped (wave 16x, leaf map, delta, router, runtime registry, inventory, isolation).
- `scripts/prepush_check.py` was started and stopped before it reported. Its result is unknown.

To finish: `git fetch` and merge origin/main, run `prepush_check.py` until CLEAN, push once, open the PR against main.
