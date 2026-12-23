# Session Handoff — 2026-12-23T17:25:01Z — W174.6 hygiene

<!-- session-meta
task_id: W174.6
tier: STANDARD
timestamp: 2026-12-23T17:25:01Z
commit: 2046d8e
one_line_summary: W174.6 hygiene: 127 pages inventoried, 37 wrong or superseded now fixed or marked; G6 not met; ADR-0080 proposed
gg_touched: none
adr_touched: ADR-0080
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: doc_registry 7 STALE -> 0; wrong or superseded unmarked 37 -> 0 (04_EXECUTION/HYGIENE_W174_6.md)
pattern_sweep: grep PM_LEAF_MAP_NEXT / PM_SLATE_COVERAGE over src scripts deploy tests .claude: logging_switches.py, running_inventory.py, demo_fill.env marked DEAD; one existing test names them
surface_delta: 0
-->

## RESULT
All detail: `04_EXECUTION/HYGIENE_W174_6.md`.
- 127 files inventoried. 42 changed (12 with a superseded or do-not-follow banner); 68 history left as written. Wrong or superseded and unmarked: 37 to 0.
- G6 not cleared. Met in code: exposure gate enforcing, daily / drawdown / deployment limits, per-event cap, Kelly 0. Not met: a cell WIN at judged n, tail fits (GG-1191), DS sign-off, per-game cap, current model card.
- Security: `main` unprotected while the box pulls it as root; secret scanning, push protection, Dependabot updates off; six workflows lack `permissions:` (deploy, docs_guard, mlb_features_sync, mlb_games_cache_sync, post_game_resolve, tests); Kalshi key rotation looks overdue. Findings only, in the security folder README.
- Mac: 73 untracked files; 60 moved to `Claude outputs/_dupes_2026-12-23/` with MANIFEST.txt; the rest listed in the report. Nothing deleted.

## METHODS
Inventory committed before edits, so before/after is checkable. Facts from code, dated records and read-only GitHub API (M11, M14). Untracked files matched by git blob hash, or every line found in a tracked file, so a unique draft is not filed as a copy (M10). Failure modes checked: a date on an unchecked page; removal without trace; editing ADR or frozen text (M13: findings, no fixes on secrets or deploy).
LIBRARY: M11 - a "Last reviewed" date claims a check; compare untracked files to git objects, not names, before calling them copies.

## TO RUN
No box keys.

## OPEN FOR THE WINDOW
- Ten ranked items in the report. First three need the operator: branch protection on `main` (the rule must still allow claim pushes), Kalshi key rotation, scanning switches.
- Accept or reject ADR-0080.
- Three untracked queue drafts hold lines found in no tracked queue or log.

## NOT VERIFIED
No box readback or ssh: runbook commands, box users, file modes, `.env`. Dated records classed, not re-proved. Lock files not regenerated. TEST_STRATEGY, PREGAME_FEATURE_ARCHITECTURE, NON_FUNCTIONAL_REQUIREMENTS not re-checked line by line.
