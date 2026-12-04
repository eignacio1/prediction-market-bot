<!-- session-meta
task_id: W142.3
tier: STANDARD
timestamp: 2026-12-04T17:30:00Z
commit: 3c58340
one_line_summary: W142.3: dated point-in-time NFL matchup book (84 weeks, 2022-2026 wk 12) built off the box in the weekly nfl_event_store workflow and read ONLY by the v3 challenger; live book, filter_supply and router untouched; 12-06 slate replay weeks_missing 3 -> 0
gg_touched: GG-2044
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NFL (matchup input current), D4 NFL
gap_delta: v3 matchup staleness on the 12-06 slate 3 weeks -> 0 (replay, flag OFF); no pillar number moves until the flag is on and a live game writes rows
pattern_sweep: swept src/ scripts/ tests/ .github/ for readers of nfl_team_games.csv / NflProviders; only the v3 stage was repointed (default_nfl_providers is still what router, filter_supply and arm orders get)
surface_delta: +1 module, +2 scripts (build, proof), +1 data dir (data/nfl/matchup_book_v3, 356 kB), +1 step in an existing workflow; no cron, service, install or new workflow
-->

# Handoff W142.3 - dated NFL matchup book for the v3 challenger

## What exists
- `data/nfl/matchup_book_v3/<season>_w<WW>.csv` + `manifest.json` (sha256 per file). 84 weeks: 2022 wk 1 through 2026 wk 12. Each file is one week's offence-game rows (same `build_team_games` arithmetic as the live book) stamped `known_utc` (last game day + 30 h, the live snapshot's own convention).
- Built by `scripts/nfl_build_matchup_book_v3.py` inside `.github/workflows/nfl_event_store.yml` (existing weekly job, Tuesday 09:43Z, plus workflow_dispatch), after the store checks and PIT tests pass. Off the box. nflverse, CC-BY-4.0, $0.
- A week is written only when every scheduled REG game of it is in the pbp and finished. 2026 wk 13+ are therefore absent today (wk 13 is the 12-06 slate). A re-run rewrites only files whose bytes changed, so an unchanged week is no commit.
- Read by `V3Providers` (`nfl_engine/matchup_book_v3.py`), which `scripts/run_pregame_shadow.py` uses for the v3 stage only. Two PIT guards: `MatchupBook` reads only games before the priced game's (season, week); the loader drops any week whose `known_utc` is after the given `as_of`. Every file is checked against the manifest sha256 on load (a mismatch raises, the stage records it, frozen rows are untouched).
- Every v3 row now carries `v3_inputs.matchup.book_id` (`matchup_book_v3@<sha12>`, or `live_snapshot` / `live_snapshot_fallback`).

## Publish path
The workflow commits the week files to `main` (`git add -f`, because `*.csv` is git-ignored) in the same commit as the manifest refresh. The box only sees them after a deploy (git). **Until a deploy, the box has the files committed by this PR (through wk 12); wk 13 first appears in the Tuesday 12-08 09:43Z build, after the 12-06 slate.** So for 12-06 the book is "through wk 12", which is current for wk 13.

## Proof: rebuilt weeks vs the old snapshot (`scripts/nfl_matchup_book_v3_proof.py`)
NOT equal on the EPA columns, and that is upstream, not the build.
- Equal: all 2446 old rows are present (0 old-only), opponent and game_date 0 mismatches, `pressured` 0 rows differ. 86 new-only rows are wks 10-12.
- Differ: `pass_epa` all 2446 rows, `rush_succ` 1411, `pass_n` 6 and `rush_n` 4 rows by one play.
- Cause: nflverse re-released the 2022-2025 pbp after the 11-10 snapshot. The committed event-store manifest shows the 2022 file sha `931121d8` (11-10) -> `167dff92` (11-17) -> `4c5cb1a1` (11-28); 2024 and 2025 the same pattern. In the new pbp `success == (epa > 0)` on every play, and rush success rate rises ~1.5-2 points in every season, so it is a restated EPA model, not a changed filter. Old/new pass EPA per play correlate 0.994; league pass EPA/play is equal to within 0.006.
- Effect on what v3 reads (week-10 crosses, all 2026 team pairs, old vs new data on the same games): pass cross |shift| median 0.016 (cross sd 0.108), max 0.066; rush median 0.005 (sd 0.032), max 0.026; pressure exactly 0. So the restatement is about 15% of a cross sd at the median.
- Not verified: the 11-10 pbp bytes are gone (nflverse overwrites its release assets), so the old snapshot cannot be rebuilt bit for bit and I cannot prove the 6 one-play count differences are the same restatement at play level.

## Replay on the 12-06 slate (flag OFF on the box; run locally with `PM_NFL_ENGINE_V3=on`, live Kalshi quotes, row time 12-05 17:05Z)
12 games, 835 rows, 0 skips, on both books. Same seed, quotes and forecast.
- `weeks_missing` 3 -> 0 (`last_week_in_book` 9 -> 12, `data_through_utc` 11-10 -> 12-01).
- `p_yes_v3_neutral` and `p_yes_board_v2` identical to the last digit (they do not read the matchup book). Conditioned `p_yes`: mean |shift| 0.013, max 0.068.
- v3 stage 99.6 s, peak RSS 114 MB (dated book) vs 103 s / 118 MB (live). Mac, not the box.

## Switch
Unchanged: `PM_NFL_ENGINE_V3=on` in `deploy/demo_fill.env` then deploy. Operator's call. This block needs a deploy to reach the box either way.

## Operator line (after Look 2, 12-08 10:00Z)
"Switch the live NFL book to the dated one: point `NflProviders` / `filter_supply.nfl_adapter` at `data/nfl/matchup_book_v3` (one loader change) and retire `nfl_build_snapshots.py` team-games output. Router rows change inputs the moment this happens, so it is a new epoch for NFL per-leaf reads. Your call, not before Look 2."

## Not verified until a live game (12-06)
Box run with the file on disk, box RSS/CPU, `deploy_truth_read`, that the Tuesday 12-08 workflow run commits wk 13 (first real run of the new step; a GitHub Actions run was not triggered from here). No settle/calibration read. The workflow YAML was reviewed, not executed.

## What I did NOT verify
- The workflow step end to end: the build script was run on a hand-assembled store (nflverse pbp 2022-2026 + the nfldata games.csv, in my scratch space), not on the store the workflow builds. The workflow reads `raw/schedules/schedules_<stamp>.parquet` (naming read from `store_path`); the script handles parquet or csv. First real run is workflow_dispatch or Tuesday.
- `git pull --rebase` race with other pushes to main (same pattern the manifest commit already uses).
- Full-suite result: see the PR.
- Whether `*.csv` force-add survives a future `.gitignore` change (a test asserts the files are tracked).

Resume: merge, deploy, then workflow_dispatch `NFL Event Store` once before 12-06 if the operator wants wk 13's Thursday game excluded/included as the script decides (it will not include wk 13 until it is complete).
