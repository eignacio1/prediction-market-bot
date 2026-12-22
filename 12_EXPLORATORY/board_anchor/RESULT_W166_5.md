# W166.5 — NHL engine on the box: what ran, what it priced (REPORT ONLY, no verdict)

**Last reviewed:** 2026-12-19. Challenger only, Kelly 0, nothing installed, no orders.

## 1. Producer on the box: RAN (key `board_draws_nhl_dry --next-slate`, 2026-12-19 06:42Z, result `20261219T064245Z_board_draws_nhl_dry.md`)
| | |
|---|---|
| slate | 26DEC19, 9 games |
| built / skipped | **9 / 0** (25 other open games counted `outside_next_slate`; `nhl_inputs_not_on_box` and `game_not_in_schedule` never fired) |
| seconds | 25.7 (whole run, includes the store compaction) |
| peak RSS | **167.6 MB** (key cap 250 MB; macOS 155 MB) |
| bytes | 549,273 total, 61,030 per game, max 61,908 |
| joint_version | base (k = inf, Poisson: GG-2155 still applies) |

GG-2090's close line (written > 0, no `nhl_inputs_not_on_box`) is met on the box for the build; the dry run writes nothing by design.

## 2. Challenger board mode on an NHL scratch store: NOT YET RUN ON THE BOX (needs this PR on main for the new keys)
Run locally on 8 built games and a synthetic board of every NHL family (fixture, not Kalshi): **320 of 328 rows engine-priced.** Priced: GAME, SPREAD, TOTAL, TEAMTOTAL and all of 1P / 2P / 3P (period winner incl. TIE, spread, total, team total) from the draws' period split, which the frozen fit measures (`frozen_fit:<id>`, not uniform). Unpriced: KXNHLGOAL (`player_not_in_draws`, the NHL player layer is `None`), KXNHLOT and KXNHLF10G (special / unknown series, counted before pricing).

**Defect found and fixed:** board mode never gave a row its horizon, so every board row, for every sport, routed `NO_BET started_or_unparseable` whatever the engine said. `produce_nhl` now stamps the scheduled tip (`inputs_stamp.tip_utc`) and `run_board_challenger.py --board` turns it into `horizon_hours_to_start`; rows now carry a band and reach leaf lookup (they then read `leaf_not_in_map` for the engine price on this fixture: a leaf-map matter, not measured here). NBA and NFL do not stamp a tip yet, so their board rows are still horizon-less: the same one-line stamp is needed in their producers (not mine).

## 3. NHL acceptance (engine vs anchored stand-in vs mid vs raw): NOT YET RUN ON THE BOX
Built and exercised end to end locally on a synthetic archive (plumbing only; those numbers are not results and are not reported). Population: archived NHL game-line events with a scheduled tip (event-store schedule, not the 23:00Z proxy) before 2026-12-14T00:00Z, so nothing in H-POOLED-1's NHL_PUCK_LINE x MODEL_FADE window is read. Admission (3 main lines + a held-out leg) is checked per game before any settlement is fetched. The run is resumable (900 s box limit): per-game checkpoint, `STATUS: INCOMPLETE` / `COMPLETE`, tables only on COMPLETE.

## 4. In routing words
Not yet earned or unearned: no NHL engine-vs-mid number exists until `board_anchor_accept_nhl` prints `STATUS: COMPLETE`. Pre-registered modal outcome: the engine's anchored p lands within noise of each held-out leg's own mid (as the stand-in did on NBA), and the NHL result routes to ride on game lines unless engine - mid log loss is below zero with its interval excluding 0 on spreads / totals. Period families have no archived quotes, so they are priced but cannot be scored against a market.

## TO RUN after merge (outside 16Z-04Z, one request per push)
1. `board_draws_nhl_scratch_run` then `board_draws_nhl_scratch_challenger` then `board_draws_nhl_scratch_read` (per-family priced / unpriced with reasons).
2. `board_anchor_accept_nhl`, repeated until it prints `STATUS: COMPLETE` (settlement fetching alone is ~4 s a game).
