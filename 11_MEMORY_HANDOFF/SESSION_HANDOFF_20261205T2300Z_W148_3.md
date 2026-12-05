# Session Handoff — 2026-12-05 (W148.3: NFL v3 credited in D1, weather / matchup connector pre-registered)

<!-- session-meta
task_id: W148.3
tier: MICRO
timestamp: 2026-12-05T23:00:00Z
commit: see PR #738
one_line_summary: NFL engine v3 credited in D1 (matchup, weather) from a meta built off the code; H-DEPTH-NFL-V3-1 pre-registered and a logged-only nfl_v3 router field wired behind PM_NFL_V3_SPLITS (OFF); not a D5(b) move
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NFL, D5(b) NFL
gap_delta: D1 NFL classes {personnel, team} -> {matchup, personnel, team, weather} (scripts/distance_to_optimum.py); D5(b) NFL 2 aggregated / 6 interpreted / 18 applied of 27, unchanged
pattern_sweep: models/ is gitignored (the meta needs git add -f, as the other model artifacts); checked src/ scripts/ tests/ deploy/ for other places that enumerate logging keys: only tests/test_w142_2_nba_pam_inputs.py pins LOGGING_KEYS (updated)
surface_delta: 0 (no cron, service or workflow; one OFF logging key; one small sidecar file written by an existing stage only when the key is on)
-->

## Strategic decisions
None. Operator-facing: the key `PM_NFL_V3_SPLITS` is pre-committed OFF; the window turns it on after a memory read.

## What changed
- **D1 NFL before / after (scripts/distance_to_optimum.py):** {personnel, team} (v1, QB challenger) -> {matchup, personnel, team, weather}. Global "classes no live model conditions on": matchup, weather, qualitative -> qualitative. Credit comes from `models/nfl_board_v3_meta.json`, built from `WeatherContext`, `GameConditions` x `SideCross` and `v3_params.json` by `scripts/nfl_v3_meta_build.py`; a test fails if the code and the file drift.
- **PREREG id H-DEPTH-NFL-V3-1**, dated 2026-12-05, `12_EXPLORATORY/nfl_v3_splits/PREREG.md`, committed before any row (key OFF). Four splits, 13 leaves; cut points frozen from the historical matchup book 2024-25 (`cuts.py`, `cuts.json`), none from logged v3 rows.
- **Connector:** `decision_trees/nfl_v3_splits.py`; v3 stage writes `_carry.json` (key on only), router row carries `nfl_v3` (key on only, NFL game series only, not in `filters`). Router row, arm-order result and v3 ledger rows byte-identical key on / off (tests).
- **PROOF_CALENDAR:** a STATIC row in `scripts/proof_calendar.py` (need 1,161 games = 3 x 387); it appears at the next `proof_calendar_read` regeneration. Not hand-edited into the generated file.
- **D5(b) NFL, what it needs:** it does NOT move from this block. N22 weather and N23 matchup are already `applied` on v1 inputs (W110.1, 0 / 82 leaves earned an arm). The v3 splits are new candidate splits of the same two classes; they count as extra applied factors only with their own seat rows, and "applied" needs a per-leaf scored test. Judged n: 387 / 619 games per leaf (5c) and 1,074 / 1,718 (3c). Earliest on 272 games a season: tercile leaves 387 at the end of the **2030** season (Jan 2031), 619 end of 2033, 1,074 end of 2038, 1,718 end of 2045; windy / cold / wet never alone. First descriptive look: early January 2027.

## Not verified
- Nothing ran on the box: the carry file size and the stage's memory with the key on are measured only on a one-game fixture; the box has had no row. The window's memory read before turning the key on is the check.
- Whether `parse_event_ticker` (router) and `parse_market_ticker` (v3) agree on a game key for every NFL ticker form is proven by the round-trip test on the fixture slate, not on a live slate.
- Share of games in each shift leaf (v3_up / flat / down) is unknown until rows exist; the judged-n calendar assumes tercile fill for it and for the matchup leaves. The weather shares come from 454 stored games read as outdoor (roof not stored); the "about a quarter indoor" figure is an assumption.
- Router v2 pooling does not read `nfl_v3` (`weekly.split_leaves_of` reads `filter_leaves` / `depth_leaves`); no scorer for this hypothesis exists yet (first-look task). A seat row for the v3 splits was not added (window decision).
- Look 2 import check: #735 (147.1) had not merged; this block imports neither `coverage.py` nor `d6_read.py`, so no rebase was needed.

## One thing pending
Window: read memory, then uncomment `PM_NFL_V3_SPLITS=on` in `deploy/demo_fill.env` (needs `PM_NFL_ENGINE_V3=on`, which is on since SW-10 D9). Until then no row carries the field.

Resume: `git log origin/main --oneline -5; python3 scripts/distance_to_optimum.py | grep D1`
