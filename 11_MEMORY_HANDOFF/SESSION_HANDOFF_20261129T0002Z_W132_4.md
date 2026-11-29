# Session Handoff — 2026-11-29T00:50Z (W132.4)

<!-- session-meta
task_id: W132.4
tier: STANDARD
timestamp: 2026-11-29T00:50:00Z
commit: 4ea89bc
one_line_summary: W132.4 NBA engine v4 (matchup class) merged flag OFF (PR #614), EXP-NBAMATCHUP-001 pre-registered, GG-2016 zone gap.
gg_touched: GG-2016
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1, D3
gap_delta: none yet (D1 NBA matchup counts only once PM_NBA_V4 is on; D3 +1 challenger registered, PREREG @ PR #614)
pattern_sweep: grepped src/ scripts/ tests/ for other callers of team_game_table / build_team_box / price_event_rows; only live_v3 and tests, all re-run green.
surface_delta: 0
-->

# Handoff W132.4 — NBA engine v4 (matchup class), flag OFF

**Last reviewed:** 2026-11-28. PR #614. `vision_pillar: DEPTH` — moves D1 (NBA factor classes: personnel, team, venue -> + matchup, **counts only once the flag is on**) and D3 (+1 pre-registered challenger, EXP-NBAMATCHUP-001). Hard Rule 12 measure: D1 / D3 as above, source `engine_v4.py` + PREREG.

## What shipped
- `nba_engine/engine_v4.py`: v3 + 7 matchup factors (d/s_mix, d/s_perim, d/s_int, s_pace) added INSIDE the margin / total means via `engine_v3.game_means`. hca, tbias, SDs, Platt stay v3's.
- Frozen `12_EXPLORATORY/nba_matchup_engine/frozen/v4_matchup_frozen_2027.json`, sha `7e82f8c3…aaad`, bound to the v3 sha, hash verified on load.
- `live_v3.py`: `PM_NBA_V4` flag, ledger `exp_output/NBA_ENGINE_LIVE_V4/`. `nba_factors.py` / `nba_current_season.py`: additive shot columns (optional; absent -> built as before).
- `tests/test_nba_engine_v4.py` (10 tests). 277 selected tests pass locally (`precheck_changed.py`).

## Inputs and as-of rule
Box-score shot profile per team: 3PA share, 3P%, 2P%, and the same allowed to opponents, plus pace. A game counts for a profile only if `tip_latest + COMPLETION_BUFFER <= tip_earliest` of the game priced (`ratings.add_ratings` predicate; live `profile_asof` tested equal). K=10 shrink to prior season; league reference = prior season. Free data only.
Training: seasons <= 2025-26 (store 2026), tips <= 2026-06-30, n=11,979 games; `assert_training_frame` + tests fail on any later row.

## PREREG
`12_EXPLORATORY/nba_matchup_engine/PREREG.md` + HYPOTHESIS_DOCTRINE row EXP-NBAMATCHUP-001. Judged n **238 games per leaf** (`games_needed`, sd 0.1301, effect 0.021, proxies from the 11-23 power ledger). At 8.62 games/leaf/week that is ~27.6 weeks after flag-on: **not reachable in the 2026-27 regular season** if on in December. First look: descriptive only, 2027-03-01; judged look when a leaf holds 238 forward games, else 2027-28. Comparison: does v4 change which arm a leaf gets, net after costs (gross / cost / net side by side); calibration last.

## Peak memory (local, Mac, store + 2026-27 table, RSS)
Fit 253 MB. Run load phase: v3 285.0 MB, v4 286.1 MB (+~1 MB). v4 + 15-game pricing pass 328.6 MB — **an upper bound**: my measuring script loaded history twice; a clean pricing-phase figure was NOT re-measured. Box is RED (GG-2014, ~39 MB free); do not turn the flag on until W132.1 is GREEN.

## "Changes nothing on the box while the flag is off" — code path
`live_v3.main()` reaches v4 only inside `if v4_enabled():` (true only when `PM_NBA_V4` == "on"). `run(..., v4=False)` default; with v4 unset `price_event_rows` emits `engine_version="v3"` and the factor dict is untouched. Test statically checks `v4=True` appears once, under that guard, and that v4 with no matchup input prices exactly v3. Import of `engine_v4` is the only always-run change (no data loaded at import). `nba_factors.team_game_table` adds columns only when present; v1-v3 outputs unchanged (tests).

## Gaps
GG-2016 (no point-in-time zone data; orthogonality to v3 factors assumed). Gap-by-arm index regenerated.

## NOT verified
Anything on the box; v4 on 2026-27 forward rows (none exist); orthogonality to v3 factors / joint refit; true zone mix; 2020 season sensitivity; ESPN vs nba_stats parity of shot columns in the live path; clean pricing-phase peak memory; whether v4 changes any arm (that is the pre-registered test).

pattern_sweep: grepped `src/ scripts/ tests/` for other callers of `team_game_table` / `build_team_box` / `price_event_rows`; only live_v3 and tests, all re-run green.
surface_delta: 0 (no cron, service, workflow or RUNTIME_REGISTRY entry; flag OFF).
directive_conflicts: none. SEATS/nba.toml, ROLLING_BACKLOG.json, frozen PREREGs / hashes / v1 leaf map untouched.
CI: Test Suite and Docs Guard both green on PR #614 code head (no red check to name); handoff push is docs-only.
