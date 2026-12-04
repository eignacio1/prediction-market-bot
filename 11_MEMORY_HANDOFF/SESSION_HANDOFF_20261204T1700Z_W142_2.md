<!-- session-meta
task_id: W142.2
tier: STANDARD
timestamp: 2026-12-04T17:00:00Z
commit: 63af466 (PR #702, merged, on the box)
one_line_summary: W142.2: NBA rotation provider for the PAM / archive splits (GG-2046), props runner loads only the 3 logging keys (GG-2047), archive `overall` snapshot bug found and fixed (GG-2048); switches stay OFF
gg_touched: GG-2046 (fixed in code, OPEN until box measure), GG-2047 (fixed in code, OPEN until install note), GG-2048 (new, fixed in code)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) NBA
gap_measure: D5(b) NBA (PAM / archive applied: leaves can now be known)
gap_delta: none counted yet: switches OFF, no flag-on row on the box
pattern_sweep: grep PM_PAM_SPLITS / PM_ARCHIVE_SPLITS / pam_inputs / archive_inputs / table_as_of across src scripts tests; the one-day-scrape-gap class checked on every vendored file (only `overall` differs)
surface_delta: 0 runtime components (3 modules, 1 read-only probe)
-->
# Handoff W142.2 — NBA PAM / archive splits get a rotation provider

## What changed
- `decision_trees/nba_pam_inputs.py`: `nba_pam_inputs` (PAM ids) and `nba_archive_inputs` (names), via `default_supply()`. EXPECTED rotation = the team's top 10 by mean minutes over its last 10 games in the CURRENT season `players_<season>.json` (absence counts 0), only games that started >= 4 h before the row. < 3 games = None = explicit `unknown`. ESPN id -> NBA.com id by `pam_pit/nba/name_map.json`. Props: player resolved by team + initial + surname, exactly one match else None; `opp` needs only the ticker's team. Returns None with its flag off without touching the store; lazy.
- `archive_splits.py` (GG-2048): the vendored table's `overall` rows are source_date 10-28, other categories 10-29; the old (asof, source_date) snapshot dropped `overall` for everyone, so `arch_def_overall@*` was `unknown` on every row regardless of provider. Now per-asof, rows filtered `source_date <= D` (the PREREG's wording). 3 of the 6 archive filters were dead.
- `decision_trees/logging_switches.py` + props runner (GG-2047): loads only `PM_FILTER_LEAVES / PM_PAM_SPLITS / PM_ARCHIVE_SPLITS`, uncommented, never overriding the environment. The runner has no order path (5 `run_once` calls, all `on_row=None`, AST-tested). Cron line unchanged; nothing to install beyond the existing `nba_engine_props_shadow_install` (still PAUSED).
- W141.1 order test flake fixed (`submit_ts_utc`, a wall-clock stamp).
- `scripts/w142_2_nba_pam_probe.py`: replays real stored games through the real supply, flags off vs on.

## Measured (local, real box store copy: 311 games, 8,207 rows; replay of the last 40 games = 280 rows, 7 series)
| | off | on |
|---|---|---|
| rows with filter leaves | 0 | 280 |
| rows whose leaves are ALL known | - | 268 (95.7%) |
| rows with at least one known leaf | - | 280 |
| peak RSS (macOS local) | 28.1 MB | 59.1 MB (+31) |
| sec / row | 0.0016 | 0.092 |
Per filter known/n: arch overall + rim (side, total, player) and pam_lineup_mix (side, total) 100%; `pam_player_x_opp@player` 108 / 120 (the 12 misses: top player has no PAM record).
Fixture test (`test_known_share_of_nba_rows_on_the_real_engines`): 20 of 21 leaf values known, 6 of 7 rows fully known (the unknown is a deliberately unresolvable prop player).
Order-identical: flags off vs on, 5 NBA game rows (RIDE / FADE / MOMENTUM) + 1 prop, real provider: router block differs only in `filters_fired / filters_n / split_untested_n / filter_leaves`; venue orders equal.

## Measured ON THE BOX (12-04 18:49Z, box HEAD a7ec211d contains 63af466; same probe, real `data/raw/nba/players_2027.json`, 280 rows)
- Known: identical to local, 268 / 280 rows fully known, `pam_player_x_opp@player` 108 / 120, every other filter 100%.
- Peak RSS: **30.6 MB off -> 50.6 MB on (+20 MB)** (Linux). Box had 419 MB available at the time. 0.22 s per row on.
- `deploy_truth.py check`: OK, box HEAD = origin/main, t4-mlb and dashboard on HEAD code. `deploy_truth_read` task file not filed: the same command was run over ssh.
- Still NOT measured: a real flag-on ledger row (switches are OFF), and known share on real upcoming boards.

## Window checklist
1. +20 MB per NBA writer on the box (local macOS read +31; W141.1 estimated +27) under the same box gate: `mem_sample_read` GREEN and lowest hour >= 280 MB before the switches go on. Box RAM 961 MB total, 567 available at 12-04 16:5xZ.
2. After the switches go on: a flag-on NBA row must carry known leaves; then measure the known share on the box (closes GG-2046 / GG-2048).
3. `scripts/w141_1_split_calendar.py` still says "never" for NBA PAM / archive; re-run it with the measured known share before quoting a date.

## NOT verified
- No flag-on ledger row on the box (switches OFF). The box probe above is a replay, not live rows.
- The replay is past games with a rotation from the store as of 3 h before tip; real boards add injuries, trades and API-NBA source differences (the +-1 minute differences W141.7 found).
- Expected rotation is NOT the confirmed lineup: a late scratch is a wrong leaf, not unknown.
- Early season / a team traded-in player: unknown by design (current-season file only).
- Full suite and CI coverage jobs not run locally by instruction; ran test_w141_1, w142_2, archive, pam, w138_2, w137_3, w121_2 files.
- `PM_NBA_BOX_SOURCE` still espn: the store keeps ESPN-only games until the window flips it.

## Window error (W85)
I ran `git stash` / `git stash pop` and popped another session's stash into my worktree. Restored as `stash@{0}` ("RESTORED by W142.2", NFL matchup book v3 WIP, 89 files); the owner should pop it in its own worktree.

Pushback: none. Surface: no live component. Dependencies: memory-box GREEN before switching on.
