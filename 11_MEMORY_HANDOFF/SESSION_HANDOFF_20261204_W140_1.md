<!-- session-meta
task_id: W140.1
tier: STANDARD
timestamp: 2026-12-04T04:30:00Z
commit: 33900ac
one_line_summary: W140.1: NFL resolver on Kalshi settlement, injury snapshot on nflverse with own-clock stamp, in-play pricer logs BLIND and registry live; proof read from the box: identical on 100%
gg_touched: GG-2037, GG-732, GG-746
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF / BREADTH B4 (data integrity, GG-166 class)
gap_measure: GG-2037 items 1-3 code done; verification waits on the 12-06 slate
gap_delta: GG-2037 stays OPEN
pattern_sweep: stale "paused nfl_inplay" statement swept: registry, deploy/cron.nfl_inplay, market_type_registry comment, box_tasks comment, espn_block_inventory text
surface_delta: 0 on the box (registry map 98 -> 99 live = correction of an already-running cron)
-->

# W140.1 handoff - NFL resolution, injuries, in-play BLIND

## Resolution (item 1)
`apply_resolved_nfl_game_markets.py` now = `position_sweep.sweep_open_positions` (Kalshi `result`), dry-run default, backup before `--apply`, exit 3 on LOOKUP_FAILED. Default book is `logs/paper_portfolio_t1_nfl_game_market.json` (the one the daily cron sweeps; the old default never existed). Proof tool `scripts/nfl_resolution_proof.py`, box task `nfl_resolution_proof_read`. **Proof: IDENTICAL ON 100%, see "Proof read".**

## Injuries (item 2)
nflverse injuries via `nfl_event_store.http_get/source_url`; games/kickoff from `exp_output/NFL/cache_w47/schedule_extended.parquet`. Stamp = `captured_utc` (our clock), beside HTTP Last-Modified and sha256. **License: CC-BY-4.0** (GitHub license API, nflverse-data LICENSE.md); the `nfl_ingestion.py` docstring still says MIT (T586 flagged it; untouched). Real-data dry run 12-04 02:55Z: 14 games, 206 rows, 13 QB rows; week 14 TNF and Mon SEA-DAL had no injury rows yet and are named, not read as healthy. Players absent from the report have no row.

## In-play pricer (item 3)
Registry live (approval DECISION_LOG:3755). Scoreboard failure -> row `recency BLIND`, `live_games null`, error text kept; state untouched. `--health` prints BLIND; `healthcheck.sh` WARNs on it (one case line, outside the 140.1 file list). **No permitted scoreboard source: filed in ACTIVE_QUEUE "Needs your decision".** Nothing uninstalled.
**Silent-arms probe added** (CI required a classification once the entry went live): `nfl_inplay_shadow` in `silent_arms.py` + `state_of_the_bot.py`, excluding `pass_log.jsonl` (written every pass, would mask a dead pricer). **Expect it to read SILENT for the next NFL game while the scoreboard 403s: that is true, not a regression, and it can keep the SURFACE BUDGET red until the operator picks a source.**

## Tests
New/rewritten: `test_apply_resolved_nfl_game_markets`, `test_w140_1_nfl_resolution_proof`, `test_w66_3_nfl_injury_snapshot`, additions to `test_nfl_inplay_shadow`. Full local suite: 6778 passed, 44 skipped (Python 3.9; `test_silent_arms_coverage.py` ignored, needs `tomllib`; CI covers it).

## Not verified until a live game (12-06 13:00 ET; the block said 12-07, which is Monday night)
BLIND rows during a real kickoff; a pre-kickoff injury snapshot on the box; schedule cache freshness on the box (its mtime is stamped on every snapshot).

## What I did NOT verify
Box venv has `zoneinfo`/pyarrow/pandas for the injury script (pregame shadow uses them, not run); Kalshi reads from the box IP; the proof against real data until the box read below; a live `--apply` of the resolver (dry/sandbox only; the NFL book may be empty); the 28-day-old CLAUDE.md RIGHT NOW block was not regenerated (not this block).

## Proof read
Merged PR #678 -> `33900ac`; box HEAD `32344c35` contains it (`deploy_truth_read`, stem `20261204T0559Z_deploy_truth_read`; first read at 05:49Z was pre-deploy, proof then failed with the file missing, as expected).
Box task `nfl_resolution_proof_read`, stem `20261204T0559Z_nfl_resolution_proof_read`, 06:00Z: **IDENTICAL ON 100%: 9527/9527 tickers, 27,789 settled shadow rows, 0 mismatched, 0 unresolved, 0 y-conflicts.** Every Kalshi result came from the live bulk read (`kalshi_bulk` 9527); the capture store held none of these NFL tickers, so no store provenance was used and **no backfill was made**.
Box read after the 06:22Z cron (stem `20261204T0625Z_espn_block_inventory_read`): in-play pass log shows `recency BLIND`, `live_games null`, the 403 text (new code running). Injury `checks.jsonl` age 0.1 h, i.e. the new script ran and wrote a heartbeat (the old one wrote nothing on failure); its `last_block_line` in that read is an OLD 403 line from the append-only log, I did not read the new line's content.
Not run: a live `--apply` of the resolver on the real NFL book (proof covers the shadow rows and the sweep is the existing cron path).
