# Session Handoff — 2026-12-08T04:35Z

<!-- session-meta
task_id: W151.4
tier: STANDARD
timestamp: 2026-12-08T04:35:00Z
commit: fb5d5c5
one_line_summary: W151.4: ARCH-1 registry drift fixed; NBA shot-zone split scored on 397 games (thin, routes ride/no bet), built OFF; PR #752 merged
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5b (Muse families reaching a tree 1 -> 2)
gap_delta: ASSET_REGISTRY reaching-a-tree assets 11 -> 12 (scripts/asset_registry.py check @ fb5d5c5); no pillar score claimed from the split itself
pattern_sweep: n/a (registry drift fixed for the one named row only; other Muse groups read by decision_trees code not swept)
surface_delta: 0 (new module built OFF, no cron/service)
-->

# W151.4 handoff (DEPTH D5b)
vision_pillar: DEPTH D5b (Muse families reaching a tree 1 -> 2: ASSET_REGISTRY now shows defense tiers AND NBA team shot zones; reaches_tree rows 11 -> 12). gap_measure: none opened. gap_delta: 0. surface_delta: +1 module (built OFF), +1 vendored csv, +1 asset row; nothing on the box.
pattern_sweep: registry rows for other Muse groups read by decision_trees code not swept beyond muse_nba_defense_tracking_hustle (checker green).

Registry line: muse_nba_defense_tracking_hustle consumers [] / reaches_tree false / layer none -> [archive_splits.py] / true / layer 2 (correction, not the connector's count). New row nba_team_zone_table.
Coverage (SHA 8d8d6152…): 2025-26 30/30, 2024-25 30/30, 2023-24 29/30, 5 as_of re-records; no SUPERSEDED. See 12_EXPLORATORY/archive_nba_split/COVERAGE.md.
Result: 397 priced games, 199 held out. Pooled routed +0.041 [-0.004, +0.083] vs single best arm (ride) +0.018 [-0.035, +0.072]; no leaf resolves; min detectable net 0.055 pooled, 0.09-0.14 per leaf. Routing implied: ride in home/away-edge leaves, no bet in neutral; fade lost in both edge leaves. Details RESULT.md / RESULT_TABLE.md. Hypothesis row H-DEPTH-ARCH-2 (exploratory).
Built OFF: filters/nba_archive.py, PM_NBA_ARCHIVE_ZONES. 2026-27 games resolve `unknown` (no 2025-26 profile vendored). Table on the box is Earl's call (B-134).
Look 2 freeze: none of my files is imported by the frozen set (new module, new tests, registry/doc rows).
Not verified: momentum arm not scored (one quote per game, no candle file in repo); FADE here is the W109.1 p_t3 side, not router v2; CI not yet seen; PR not merged; no GG appended; asset allowlist untouched beyond removing one row.
TO RUN: none.
