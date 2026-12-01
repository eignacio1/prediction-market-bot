# SESSION HANDOFF — W136.1 (archive splits connector)

**Measure moved:** DEPTH D5(b) NBA (a scraped archive factor now offered as candidate splits in the router supply, unjudged, flag OFF). Cohesion (WINDOW_RULES 25). surface_delta: +0 cron / service / order; +1 flag (`PM_ARCHIVE_SPLITS`, OFF).

## Families vendored
| Family | Archive SHA | Size | Note |
|---|---|---|---|
| NBA defense dashboard 2025-26 (`L3-split/nba/defense-dashboard-2025-26.claims.jsonl`, strict gate clean R-043) | `eb2b3e69e4783c51c09b10c93f86ba73ae91c0fe` | 953,808 B, 3,467 rows, 582 players (upstream 51.4 MB) | `qualitative_data/archive_vendor/nba/`, MANIFEST.json has sha256 of both files |

**Deviation from the block:** the block assumed small tables. Upstream is ~50 MB, so a compact projection is vendored (one row per player-category, the five values verbatim). Stated in the manifest.
**Skipped on purpose:** matchups (player pairs, ~150 MB, past id-collision defects; its edges already reach the tree via W119.2 depth profiles); shot zones (only C-5800..5803 done); team advanced / four-factors / referees (already consumed via depth profiles and percentiles).

## Splits offered (`decision_trees/archive_splits.py`)
Two filters (overall, rim <6 ft) x cell: side (KXNBASPREAD, KXNBAGAME) `home tier>away tier`; total (KXNBATOTAL, KXNBATEAMTOTAL) pooled tier; player (KXNBAPTS/REB/AST) opposing-lineup tier. Tiers tough / mid / soft from frozen 2025-26 terciles of volume-shrunk DIFF%.
PIT: `asof < D`, `source_date <= D`, latest qualifying snapshot only (games before 2026-10-29 see `unknown`).

## PREREG + judged n
`12_EXPLORATORY/archive_intake/PREREG.md`, H-DEPTH-ARCH-1 row in HYPOTHESIS_DOCTRINE. Judged n at 3c: 1,717 games per side leaf, 1,073 per total leaf, 716 player-games per prop leaf. Modal: NOT YET JUDGED through 2026-27.

## ASSET_REGISTRY entry (for the owner of that file)
`archive_vendor/nba_defense_dashboard` | source eignacio1/sports-intel-archive @ eb2b3e69 | `qualitative_data/archive_vendor/` | consumer `decision_trees/archive_splits.py` via `FilterSupply._with_archive` | flag `PM_ARCHIVE_SPLITS` OFF | refresh = rerun `scripts/archive_intake.py --sha <new pin>` | REPORTED, shadow only.

## NOT verified
- **No roster provider exists** (names + minutes, point in time). With none, every live leaf is `unknown`: nothing can be scored until one is wired. This is the next block.
- Values are REPORTED, not checked against NBA.com by the bot; table is keyed by name, teams as of 2025-26, frozen all season.
- Full test suite not run to completion in this session (the targeted run is in the PR); `tests/test_silent_arms_coverage.py` fails to import on local py3.9 (`tomllib`), unrelated and pre-existing.
- Not run on the box; flag is OFF everywhere.
- Surprise worth knowing: archive data already reaches the NBA tree via W119.2 depth profiles, so "reaches no tree" was only partly true; the player-level defense dashboard was the unconsumed family.
