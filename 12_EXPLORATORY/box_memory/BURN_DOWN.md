# Whole-log reader burn-down (W138.5, GG-2014, ADR-0079)

**Last reviewed:** 2026-12-03. Allowlist: `tests/ledger_read_allowlist.txt` 103 lines / 101 entries -> 82 lines / 80 entries (155 -> 130 reads).
Method: allowlist x `RUNTIME_REGISTRY.toml` (key + command, because the registry truncates long commands) x a static import closure from each
live or paused cron entry, plus the `pmbot-web-dashboard` and `t4-mlb` services and the daily healthcheck. "Recurring" = reachable from one of those.
Closure is static: a dynamic import or a `-m` module outside the registry key would be missed (not verified).

## Recurring readers: 30 before -> 16 after
Converted by streaming (`io_jsonl.iter_lines`, `io_jsonl.last_line`, `scoring.first_row_per_market_stream`, a deque tail). Each has a test that
compares against the replaced expression; autoflip and the flip check were also run old-vs-new as subprocesses on one fixture (stdout, stderr, exit
code and promotion records identical).

| Reader | Runs | Log it read | Change |
|---|---|---|---|
| `scripts/nba_cell_autoflip.py`, `w59_3_nba_flip_check.py` | daily 12:40 | 12 NBA PREGAME_SHADOW cell files, 47-90 MB each (box read 12-01) | count valid rows as they stream; no row list |
| `scripts/run_pregame_shadow_settle.py` (NFL, MLB), `run_nba_player_points_shadow_settle.py` | daily (3 + 1 jobs) | the same cell files (up to 90 MB) | one row per (market, band) kept, not all rows; `have` set streamed |
| `nba_engine/live.py`, `live_v2.py`, `live_v3.py` (`rows.jsonl` done-set), `live.write_coverage`, `attempts.read_attempts` | every 10 min in game hours | engine rows / coverage / attempts ledgers (size not measured) | streamed |
| `scripts/passyds_prekickoff_snapshot.py::_recent_keys` | every 20 min | per-day snapshot file | streamed |
| `pregame_shadow/passyds_model.py::_injuries` | every 20 min | NFL injury snapshots (grows 2x/hour) | last line read from the end |
| `t4_fill_status.load_fill_status` | band monitor weekly, sweeper imports it | T4 fill sidecar | streamed |
| `market_type_registry._apply_nba_game_promotions` | every import of the registry (every-minute sweeper, archive crons) | `nba_promotions.jsonl` (small) | streamed |
| `scripts/project_ops.py::sec_services` | dashboard request | `logs/vps_deploy_decisions.jsonl` | streamed |
| `memory_guard.py` x2 | daily healthcheck | `/proc/meminfo`; a 64 kB tail | were already bounded: marked `# ledger-read-ok` |
| paused: `run_props_arm_orders.recent_rows`, `nhl_inplay_shadow.health`, `run_nfl_inplay_shadow.health` | paused crons | arm orders (~230 MB), in-play pass logs | deque tail / 24 h filter while streaming |

## What is left that recurs (16 files, next wave's batch)
None of these reads an append-only log; each reads one JSON document (or an md file). Sizes are **unmeasured**, so "bounded" is a belief until a box read.

| Reader | Runs | What it reads whole | Next step |
|---|---|---|---|
| `run_nba_engine_props_shadow.py::main` x7 | hourly :39 | `data/raw/nba_props/box.json` (season box store, grows per game) x5 parses, plus 3 small refs | measure box.json; if large, store as per-day files or parse once |
| `run_t3_pretip.py`, `run_pregame.py` x2, `run_paper_trade.py`, `run_t4_live.py` | 15 min / twice daily / daily | per-day `pregame_<date>.json`, `team_stats_cache_<date>.json`, `models/prod_model_meta.json` | measure; per-day files do not grow with log age |
| `calibration_engine.load_manifest` | daily | per-cell `*.look*.json` manifests | measure |
| dashboard service: `project_ops.sec_feeds`, `distance_to_optimum.proof` x2, `generate_project_state` x2, `build_visual_dashboard_html`, `runtime_registry.probe_local` | per request | result / status JSON | measure; the service's 127 MB peak (12-01) is not explained by these alone |
| paused: `mlb_board_daily`, `nfl_combo_shadow` | paused | stamp JSON, combos JSON | convert or mark when un-paused |
| `demo_fill_forward_report.py::main` | daily 11:25 | `logs/demo_fill_policy.jsonl` (~115 MB) | **owned by another W138 block** |

One-offs (installers' `readback`, repairs, preflight, one-time analyses, `t5xx`/`t57x`) stay on the allowlist; there are 59 files. They are not marked
with a `# one-off` comment (see "Not done").

## Not done
- The `# one-off` comment lines above the one-off allowlist entries: not written. `--prune` keeps only comment lines in the header, so a comment per entry is
  dropped on the next prune and the sorted-keys test would have to learn about them. Needs a decision on format; this table is the record for now.
- No box read: nothing here was run on the box; memory effect on the real ledgers is **not measured**. The tracemalloc test shows an 8 MB fixture peaks >20x lower.
