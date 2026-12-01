# W135.4 — cut peak memory of the NBA T3 runners (PLUMBING)

**Status:** code merged-ready; box deploy, mem_sample and GREEN read NOT yet done (see "Not verified").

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
