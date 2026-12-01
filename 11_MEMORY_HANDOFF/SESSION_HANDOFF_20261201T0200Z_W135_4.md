<!-- session-meta
task_id: W135.4
tier: STANDARD
timestamp: 2026-12-01T05:40:00Z
commit: 5d772ce
one_line_summary: W135.4 lazy package exports cut NBA T3 runner peak (pregame 94->28, points 157->89 MB local); deployed, post-deploy memory unmeasured
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING (box MemAvailable >=250 MB at slate peak)
gap_delta: none measured on box; local peaks only (harness, not committed); box min MemAvailable 105 MB is pre-deploy (mem_sample_read 20261201T0526Z)
pattern_sweep: eager package __init__ imports of pandas/nba_api fixed in c1_signal_ingestion and archive_intake; other runners (NFL/NHL/MLB/run_pregame_shadow) not swept - open
surface_delta: 0
-->

# W135.4 — cut peak memory of the NBA T3 runners (PLUMBING)

**Status:** merged (#647, 80b23c8) and deployed; box HEAD 655724a (results/20261201T0523Z-ish deploy_truth_read, `noop`, HEAD = origin/main). Post-deploy memory NOT yet measured.

## Peak before / after (local reproduction, same synthetic 7-game slate, rows from box `data/raw/nba`)
| Runner | before | after |
|---|---|---|
| nba_pregame_shadow_t3 (run_nba_pregame_shadow.py) | 94 MB | 28 MB |
| nba_player_points_t3 (run_nba_player_points_shadow.py) | 157 MB | 89 MB |

Method: macOS Python 3.9 `ru_maxrss` marks around imports / load_season / run_once, origin/main vs this branch.
These are RELATIVE; the box's 227 / 210 MB (py3.12, Linux) was not re-measured on the box.
Inputs: games_2026 357 KB, games_2027 127 KB, players_2026 5.1 MB, players_2027 1.2 MB.
Cause: eager package `__init__` imports pulled pandas/nba_api/sklearn into every run; data was not the main holder.
Remaining ~70 MB in points is data (season load + features), not imports.

## Changes
- `c1_signal_ingestion/__init__.py`, `archive_intake/__init__.py`: PEP 562 lazy exports (public names kept).
- `archive_intake/archive.py`: pandas only inside `split_frame/families/snapshots`.
- `pregame_shadow/nfl_model.py`: FEATURE_NAMES imported inside `_lin`.
- `tests/test_c1_lazy_exports.py`: import-light guard + lazy names resolve.

## Proof no row changed
Dry-run ledgers, fixed `--now`, origin/main vs branch: 160 pregame rows and 425 points rows identical (only `code_sha` differs).
Tests: 1186 pass on branch vs 1179 on main (+7 new); only error `test_silent_arms_coverage.py` (no tomllib on py3.9) is identical on both.

## Allowlist
0 entries removed — neither runner is in `tests/ledger_read_allowlist.txt` (they already stream via `CellLedger._load`).

## pattern_sweep
Other runners importing these packages (NFL/NHL/MLB/pregame) also benefit; no further eager-`__init__` sweep done beyond these two packages — open item.

## surface_delta: 0 (no new component).

## Not verified
Box-side peak RSS; deploy_truth_read HEAD; mem_sample_read minimum MemAvailable after deploy; slate-peak MemAvailable; depth archive path on the box. Do not call GREEN until a slate has run post-deploy.

## Deploy + mem_sample (added at close)
- First deploy_truth_read read c955bfc (pre-pull); third read: box HEAD 655724ae = origin/main (includes 80b23c8).
- mem_sample_read (BOX_TASKS/results/20261201T0526Z_mem_sample_read.md): MIN MemAvailable 105 MB at 12-01 00:45Z with run_nba_player_points_shadow.py at 194 MB — that is PRE-deploy (deploy landed ~05:23Z). Samples under 250 MB: 1. Hourly mins since: 332/283/433/375/448 MB (all pre-deploy).
- No NBA slate has run on the new code yet, so the post-deploy minimum is unknown. Verdict stays MEMORY NOT GREEN. Window: re-run mem_sample_read after the next NBA slate peak (mins 14/24/44/54 points, 1/11/... pregame) and box_memory_read.
