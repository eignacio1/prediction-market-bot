# W143.3 — NHL T5 (final 5 min of regulation) slice of the in-play pricer, 2026-12-04

PILLAR: BREADTH B1 / B3 (NHL T5). SURFACE DELTA: 0 new crons, 0 new components (the installed `nhl_inplay_shadow` cron writes the extra file).
BLOCK-TEXT CORRECTION CONFIRMED: ARITH was already SHADOW (3 cells); the nine unbuilt were T4 coarse, T4NHL-FLOW and T5 (3 families each).

## State in one line
Code, prereg, probe and tests are done; **no T5 row exists yet, so the three T5 cells are still NOT_IMPLEMENTED and B1 / B3 have NOT moved.** They move
in the change that first reads a `*_T5.jsonl` row on the box (first puck tonight 12-05 00:00Z; a game reaches the last 5 min ~2h15 later, ~02:15-02:30Z).

## Cells built
- **T5 x {NHL_MONEYLINE, NHL_PUCK_LINE, NHL_GAME_TOTAL}**: window `period 3, REG, 0 < minutes_left_reg <= 5.0` (frozen in
  `05_RESEARCH_EXPERIMENTS/EXP-NHLINPLAY-002_T5_FINAL_5_MIN_PREREGISTRATION_2026-12-04.md`, sha256 beside it, committed before any T5 row).
  `scripts/nhl_inplay_shadow.py` writes each in-window ARITH row ALSO as a tagged copy (`band` "T5", `t5_source_band`, `t5_window_max_min_left`) to
  `data/shadow/nhl_inplay/<MARKET_TYPE>_T5.jsonl`, after the ARITH write. Same price / quote / state: a **judged slice, not a second model**; T5 and ARITH
  overlap by construction and are judged on their own n (>= 40 games and >= 300 priceable rows per cell). Modal outcome stated: no net beat; routes to ride / no bet.
- **Not built, with reasons (prereg + registry comment):** T4 coarse = a relabelled ARITH copy; T4NHL-FLOW = no flow adjustment exists, identity copy would inflate B1.
- Probe `nhl_inplay_t5_shadow` (silent_arms.py; CRON_BINDING + WRITER_COVERAGE wired; reads only `*_T5.jsonl`; a game counts after 3h, window 6h, run-gated).

## To flip (first window to see a row) — one change
1. On the box: `ls data/shadow/nhl_inplay/*_T5.jsonl` and read one row (band "T5", `period` 3, `minutes_left_reg` <= 5).
2. In `market_type_registry.py` uncomment the promotion in the EXP-NHLINPLAY-002 comment block (3 cells, `superseding_reference="EXP-NHLINPLAY-002"`).
3. Pins: SHADOW count in `tests/test_pregame_shadow_framework.py` **+3** (it reads 72 on this base; W143.2 also moves it: rebase and sum); `tests/test_w143_3_nhl_t5.py::test_t5_cells_and_flow_not_shadow_until_rows_exist` becomes "T5 SHADOW"; `test_nhl_shadow_registry.py::test_nhl_non_pregame_bands_untouched` must also skip T5.
4. Regenerate the CLAUDE.md Right-now block.

## Tests
New `tests/test_w143_3_nhl_t5.py` (8). ARITH byte-identity: `tests/fixtures/nhl_inplay_arith_golden_pre_w143_3.jsonl` was produced by the **pre-change runner from origin/main**
on the same fixture; the test compares field for field with only `code_sha` and the measured `feed_latency_ms` normalised (those two are the run-dependent fields). Also: window edges,
source row not mutated, no order-shaped keys, probe silent / ok / idle. Ran locally: the 816 tests matching registry|prereg|runtime|doctrine|silent|nhl|shadow|sha pass; the full suite is CI's.
(Local python3.9 has no `tomllib`; `test_silent_arms_coverage.py` ran under 3.11 separately: 6 pass.)

## What I did NOT verify
- No real T5 row (no live game since the install). The window logic is proven on a fixture clock edited to period 3 / 03:00, not on a live feed. First look at the real `minutes_left_reg` near the end of P3 (clock is an event-refreshed snapshot, can lag) is the first thing to check.
- That the box runs this code tonight: merge then `deploy_truth_read`; I report that result in the PR / queue, not as assumed here.
- Rows per game: ~2-3 polls in the window per market at a 2-min cadence, so n = 300 per cell is weeks away (moneyline slowest). Not scored.
- A blowout can leave no two-sided quote in the last 5 min; the probe reads the arm, not one game.

## Filed, not fixed (Hard Rule 11)
GG-2050: the existing `nhl_inplay_shadow` probe globs `*.jsonl` and so counts `pass_log.jsonl` (written every pass), which means it cannot go SILENT; and the RUNTIME_REGISTRY NHL in-play entry still says "paused" though installed 18:49Z.
