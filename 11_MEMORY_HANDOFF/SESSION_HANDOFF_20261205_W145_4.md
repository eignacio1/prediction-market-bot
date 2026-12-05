# Session handoff — W145.4 (LEAF-MAP-FWD forward scorer + first look) — 2026-12-05

**Status: PARTLY DONE.** Scorer built, merged (#716, box deployed, deploy_truth OK at ab5f4bd). First look run on the box. 83 of 112 first looks are recorded; 29 are not, because the box task's 60 KB output bound cut the run mid-table. Fix + record is PR #721 (open, not merged: CI red only on a time-of-day skip, see below).

## What I did
- `src/prediction_market_bot/quant/leaf_map_forward.py` + `scripts/leaf_map_forward_read.py` (read-only, streaming, no writes) + box task `leaf_map_forward_read`. Map sha verified against the PREREG (a mismatch raises and stops). Rule = the PREREG: forward = start_time_utc >= 2026-11-12T00:25Z, `retro_route.dedupe` / `add_moves` / `arm_nets`, 2000 resamples, **seed 111** (retro_route's default 110 is the W110.5 fit seed), 90% game-clustered interval, BH q 0.10 over leaf + family tests that reach n; pooled reported separately, outside the BH family.
- Tests: `tests/test_w145_4_leaf_map_forward.py` (10). Two CI guards (whole-file ledger reads) needed `# ledger-read-ok` on the two bounded JSON reads; fixed in #716.
- First look 2026-12-05 08:50Z, box, 66,857 forward rows after dedupe.

## Tests reached (counts, from the run)
Leaves 107 of 113; family leads 3 of 3 (NFL ML 44 games, NHL ML 169, NHL puck line 169); pooled 2 of 4 (which two, and their results, were in the cut part: NOT read). **The PREREG expected a minority of leaves to reach 15 games. That was wrong**: 107 of 113 did; every NBA leaf I saw has 46 to 144 forward games.

## Verdicts so far (83 recorded, values as printed to 4 dp)
- 33 NBA leaves, 44 NFL leaves, 3 NHL leaves, 3 family leads. 33 of 83 have a positive mean; 12 have an interval wholly below 0.
- **1 BH-rejected**: NFL spread, T3, favourite 65-80c, move down, RIDE: +0.0750 per contract, 90% [+0.0448, +0.1041], 39 games, p 0.0005. Per the PREREG it keeps its arm and is a candidate for a stake proposal (own pre-registration; ADR-0076 gates; none here).
- 3 more with interval above 0, not BH-rejected: NFL spread T3 fav 50-65 down RIDE (+0.092), NFL team total T3 fav 50-65 up MODEL_FADE (+0.144), NFL team total T3 fav 65-80 down RIDE (+0.031, lower bound +0.0004).
- Family leads all span 0: NFL moneyline RIDE -0.027 [-0.131, +0.078]; NHL moneyline MOMENTUM +0.003 [-0.043, +0.053]; NHL puck line MODEL_FADE -0.035 [-0.078, +0.006]. Hypotheses closed (LEAF-MAP-FWD, parked for R&D); these are routing results, not verdicts on a market.
- Everything else: arm routed away in that leaf (no bet or the best forward arm, decided by the next map).
- 12 NBA/NFL leaves lose with an interval wholly below 0 (e.g. NBA spread T2 fav 50-65 up MOMENTUM -0.083 [-0.137, -0.031]; NFL team total T2 fav .35-.5 flat RIDE -0.210). 

## P1 / P2
P2 (verdicts issued): +83 scored tests (1 BH-rejected, 82 routed away). P1: 83 of the 116 leaf and lead tests are at a scored look; 27 more are at n and unscored (cut part); 6 leaves are below n. The 2 pooled tests that reached n are unread too (29 unread looks in all). Source: `12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json`, box task result `20261205T0849Z_leaf_map_forward_read.md`. These are paper rows, not fills (GG-527).

## What is still open (do in this order)
1. **#721** (records the 83 looks, makes output compact: tallies and pooled first). CI: the only failing step is the skip ceiling, because `tests/test_w128_5_data_offload.py::test_run_outside_window_does_nothing` skips between 09:00 and 15:00 UTC. Re-run CI after 15:00 UTC, merge on green.
2. After the box has the merge (deploy_truth_read), run `leaf_map_forward_read` again. It carries the 83 and scores the other 29 (NHL leaves, pooled, remaining) on their first read. They are scored at their n on that day, which is later than 08:50Z; BH flags for the 83 stay as issued. Then update the LOOKS file with that run's printed lines, and change the HYPOTHESIS_DOCTRINE row from "29 pending".
3. Not mine, logged here: Docs Guard is red on every main commit since GA-8 (`generate_gap_arm_index.py --check`: gaps-by-arm index stale). The skip-ceiling test above needs a fix too (a test that fails the ceiling for 6 hours a day).

## What I did NOT verify
- The 29 unread tests (NHL leaves after NHL_GAME_TOTAL T2|2|flat, 2 pooled results, anything between). I have not seen their numbers.
- That every settled ledger row was read: I streamed `PREGAME_SHADOW/settled` and `data/shadow/nhl` (+ settled outcome join) as `retro_route/run.py` did; I did not reconcile against a ledger row count on the box, and the skip counters only count rows missing a required field (the run printed none besides dedupe).
- The 83 recorded values are the box's printed 4-decimal figures, not the unrounded ones.
- No Mac-side reproduction (the ledgers are on the box only).
- The 6 leaves that did not reach 15 games were not listed by name (cut part).

surface_delta: +1 read-only box task (`leaf_map_forward_read`), no cron, no service. Pushback: the PREREG's "modal outcome" line was wrong and should be said so, not edited (the PREREG is frozen). Dependencies: #721 -> deploy -> second run.
