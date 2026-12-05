# Session handoff — W146.3 (NHL FLOW real build + honest B1)

**Last reviewed:** 2026-12-05. PR #723 (draft until CI is read). Purpose: BREADTH B1/B3. vision_pillar: BREADTH. gap_measure: B1.

## What changed
- **NHL FLOW built for real**, `src/prediction_market_bot/c3_forecasting/nhl_inplay_flow.py` + `scripts/nhl_inplay_shadow.py`, behind
  `PM_NHL_INPLAY_FLOW` (**OFF**; not in `deploy/cron.nhl_inplay`). FLOW = (mid move over ~10 min) minus (ARITH's own price move), x0.25,
  capped at +-0.03, added to the ARITH price. K, tolerance, shrink, cap are frozen in `EXP-NHLINPLAY-003` (committed before any row; sha256 file
  beside it), not fitted. No lookback sample = no row (skip `flow_no_history`), never an identity copy. History is its own state file
  `_flow_history.json` (bounded, pruned each pass, no ledger read). ARITH and T5 files proven byte-identical flag on vs off (fixture test).
  HYPOTHESIS_DOCTRINE row added.
- **B1H (honest B1)** in `scripts/distance_to_optimum.py`: a registry-logging cell counts as WRITING only if its exact-name ledger has a row
  newer than 36 h before its sport's last game start. Stale / no rows / unverifiable (no ledger map) / identity-copy (NFL FLOW) are listed
  separately. Off the box: `n/a`, never 0. Old B1 and B1H both print (one wave). Reaches the box through the existing `distance_read` task.
- Registry: the three T4NHL-FLOW cells **stay NOT_IMPLEMENTED** (comment holds the exact flip line). Seats unchanged for the same reason.
  The SHADOW pin (+3) moves with the flip, not before.

## Not done, on purpose
- **Cells NOT flipped to SHADOW.** There are no FLOW rows: the flag is off and turning it on is a cron edit on the box (install-class,
  operator approves by name). Flipping now would make B1 claim logging with no rows, the exact thing B1H exists to stop.
  So **B1 does not rise from this block until the flag is on and a `*_T4NHL-FLOW.jsonl` row is read on the box**; then the window flips the three cells (+3 SHADOW pin).
- No silent-arm probe for FLOW yet (surface grows on green; the arm is off). Add one when the flag goes on.
- GG-2037 option (b) (API-Sports T5 path) not touched: the operator's W140.1 call.

## Measures (source: tests on fixtures; box not read)
- FLOW rows: **0**. MB/day: **not measured** (no rows exist). History file bound: tested < 500 KB for 400 tickers x full lookback; ~88 KB with short floats.
- **B1 old vs honest, read on the box 2026-12-05T17:13Z** (`results/20261205T171349Z_distance_read.md`, box HEAD 6a53c477 = merge of #723):
  old B1 **77 / 129**; B1H **63 writing**, 0 stale, 10 no rows, 0 unverifiable, 4 identity-copy not counted. Of the 10 no-rows, 6 cells (NBA combo T3,
  NFL pass-yds T1, MLB player hits x4) are outside the B1H ledger map: a map gap, fixed in #731 to read "unverifiable". The other 4 are the NFL ARITH
  in-play cells (path `data/shadow/nfl_inplay`, the runner's own): no file, consistent with GG-2037. The 4 NFL FLOW cells (identity copies) also have no file.
  Honest after #731 should read 63 writing, 6 unverifiable, 4 no rows (not re-read on the box after #731 deployed).

## What I did NOT verify
- B1H on the box: the exact-name ledger map (`B1H_LEDGER_ROOTS`: PREGAME_SHADOW MLB_/NFL_/NBA_, PREGAME_SHADOW_EXP047 NBAENG_, data/shadow/nhl, nhl_inplay, nfl_inplay)
  comes from the silent-arms code and docstrings, not from a listing of the box. Cells whose ledgers sit elsewhere (combos, other prop dirs) show as
  "unverifiable", not silent. Read the first box `distance_read` and extend the map from it.
- The 36 h window is my choice (pre-game cells write 24-48 h out); it is not derived from data.
- The block's claim that the 8 NFL in-play cells have written nothing since ESPN's 403: B1H will say it from the box; I did not read the box myself.
- CI green on #723 and #731 (test 9m59s / 8m33s); #723 merged 17:04Z, deploy_truth_read OK (box HEAD = origin/main). #731 merged, its deploy not read.
- Local env: Python 3.9 here has no tomllib (`tests/test_silent_arms_coverage.py` needs 3.11, ran green there); 3.11 lacks a working pyarrow here, so the rest ran on 3.9 (163 passed).
- 63 writing counts a cell as writing if any row lands within 36 h of the sport's last start; it is a floor test for 'not dead', not proof of one row per game.
- Branch hygiene: a force-push after my rebase was refused by the harness; I merged instead of rewriting, so PR #723 carries one merge commit.
