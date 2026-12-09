# Session Handoff — 2026-12-09T02:10Z (W152.3)

<!-- session-meta
task_id: W152.3
tier: STANDARD
timestamp: 2026-12-09T02:10:00Z
commit: 99b9731
one_line_summary: W152.3: NHL xG luck/trend splits scored on 2025-26 moneyline, nothing earns after costs; built OFF; PR 759 open
gg_touched: GG-2065
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5b (NHL xG factor class applied as a tested split); Muse families reaching a tree
gap_delta: Muse groups reaching a tree 1 -> 4 (ASSET_REGISTRY.toml, asset_registry.py check GREEN); open gaps +1 (GG-2065)
pattern_sweep: grep goalies-|refs-|lineups-|snapshots( in src/ scripts/ -> only nhl_depth reads goalies; NHL refs and NBA lineups/refs snapshots read by nothing (GG-2065)
surface_delta: 0 (built OFF: filters/nhl_archive_xg.py, PM_NHL_ARCHIVE_XG default off; nothing on the box)
-->

**Last commit:** `99b9731` on branch `session/20261208T052445Z-w152-3-nhl-xg`, pushed; **PR #759 (draft) NOT merged**.

## Strategic Decisions This Session
| Decision | Where |
|---|---|
| NHL xG splits scored, nothing routed; hypothesis closed (EXP-W152.3-NHLXG-1, parked for R&D); registry corrected by import path | DECISION_LOG 2026-12-08 W152.3 row; HYPOTHESIS_DOCTRINE H-DEPTH-NHL-XG-1 |

## What changed
- 1,309 priced 2025-26 games, 457 held out: no leaf-arm above zero, BH min q 0.964, routed no better than fade-everything. Detail: `12_EXPLORATORY/archive_nhl_xg/RESULT.md`, COVERAGE.md.
- xG game rows live in Muse chunks C-1378..C-1751 (`L3-split/nhl/splits/`). MoneyPuck.com credited, research only.
- Registry: goalie snapshots and NBA referee register corrected; xG row added (built OFF). GG-2065 opened. Tests 12 new, 278 pass locally in the affected suites.

## Pending (merge) — T-NNN to register: land PR #759
CI `test` is red on 4 stale post-Look-2-flip tests that also fail on main and touch none of my files (test_w148_1 shipped_env_line, test_w146_4 registry_not_flipped, test_demo_fill_policy repo_mirrored_config, test_w149_2 order_switch). Rule 11: not merged on red. Window fixes or waives them, then merges; guard passes. `generate_session_artifacts.py` refused (commits not on main): rerun after the merge.

## One thing pending
Land PR #759 once the four stale post-flip tests are fixed or waived.

## Resume
`gh pr checks 759` then `git -C ../PM-worktrees/20261208T052445Z-w152-3-nhl-xg log --oneline -5`.

Not verified: 11 other seasons sampled by one chunk only.
