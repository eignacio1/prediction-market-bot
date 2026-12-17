# Handoff W160.3 + 160.3-A (MLB board draws, park, bullpen, platoon tests, 2026 backtest) — 2026-12-16

<!-- session-meta
task_id: W160.3
tier: STANDARD
timestamp: 2026-12-16T05:00:00Z
commit: 9ab3bcc
one_line_summary: W160.3: MLB engine park factors, K/TB/HR/RBI draws, bullpen hook, GameDraws emitter, 2026 backtest; engine bias found (GG-2085).
gg_touched: GG-2085
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, BREADTH
gap_measure: D4, D6, B4
gap_delta: none on the distance measures; engine bias on 2,429 held-out 2026 games measured (RESULTS_W160_3.json)
pattern_sweep: n/a (no defect fixed); sim consumers grepped (simulate(, "hits"]) in src/ 12_EXPLORATORY/ scripts/ tests/: only joint_board, untouched
surface_delta: 0
-->

**Last reviewed:** 2026-12-16. Branch `session/20261216T032137Z-w160-3-mlb-board-draws`. Kelly 0, demo only, nothing new runs on the box.

- vision_pillar: DEPTH D4 / D6, BREADTH B4 (engine side only; nothing wired)
- gap_measure: DEPTH D4 (engine calibration known and measured) · gap_delta: +1 (GG-2085 opened: engine bias on 2026); none closed
- surface_delta: 0 (no runner, no cron, no registry entry; every new code path default-OFF; `sim.simulate` earlier outputs bit-identical, golden test)
- pattern_sweep: sim consumers checked (`grep simulate( / "hits"]`): only `joint_board`; its price_draws and `MLBEngineForecaster` untouched; 40 existing MLB engine tests pass.

## What was built
1. `pa_model.py`: `ParkHistory` (home/road PA-class ratio, strictly before date, shrunk by K_PARK=2000), `apply_park`, optional `game_inputs(park=)`; new keys `starter_id`, `home_team`, `away_team`.
2. `sim.py`: per-batter K, TB, HR, RBI, PA, starter K / BF, first-five score on the same draw index; `pen_u` / `P_tired` bullpen hook (no extra draw when None).
3. `bullpen.py`: reliever load D-1..D-3 (pitches, back-to-back), training-window fit, unavailability ramp.
4. `board_draws_v1.py`: `emit_game_draws` in the frozen spec (home/away, periods {"F5"}, players (side, id, stat) for hits/tb/hr/rbi/k and starter p_k, inputs_stamp, PIT assertion). **Stand-in GameDraws** until 160.1's `board_draws.contract` is on main (same pattern as W160.4); the field-set test pins both.
5. `PREREG_DRAFT_MLB_BOARD_1.md` (DRAFT, power table, 2027 decision calendar as arithmetic) + HYPOTHESIS_DOCTRINE row.
6. Backtest `12_EXPLORATORY/mlb_engine/w160_3/` + `RESULT_W160_3.md`; Kalshi counts (no candles fetched).

## Park factors' effect on known answers
Known-answer tests: a planted 2x-HR park is recovered (factor 1.5 to 2.2), neutral and unknown parks give 1.0, factors are point-in-time. On 2026 held-out: indistinguishable from nothing on 9 of 10 families, slightly worse on batter HR (+0.0008 log-loss, CI excludes 0). Bullpen fatigue: fitted shift about zero.
Platoon was already in W126.3; known-answer tests added.

## Memory (box)
None: nothing here runs on the box. Off-box backtest peak not measured.

## Findings for the window
Base engine under-prices runs (total -0.068, first five -0.063) and over-prices batter hits / TB / K (+0.03): GG-2085. Blocked block text said the 2026 archive was postseason only; the local store holds the full regular season (2,429 games); only Kalshi's LIVE list is postseason-only (history is under `/historical/markets`).

## TO RUN
- `TO RUN: none` (no box task added). Window decision: fetch Kalshi MLB candles off-box for the price join (about 1.4 h KXMLBGAME, about 6 h four series at 1.5 req/s) — not done.

## Not verified
RBI vs a real scorer; lineups/starters as played (leak); Kalshi series names for TB/HR/K/RBI; real `GameDraws` import (stand-in used); 1,000 draws only; the 2027 calendar and 70% / 50% shares in the PREREG draft are assumptions; the PREREG draft is not approved or frozen.

## Strategic Decisions This Session
None from the operator. Window-owned: PREREG draft left unfrozen; GG-2085 registered.

**One thing pending:** window decides the Kalshi candle fetch and approves or amends the PREREG draft by name.
**Resume:** `git checkout session/20261216T032137Z-w160-3-mlb-board-draws`; PR #800.
