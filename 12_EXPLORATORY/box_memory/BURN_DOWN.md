# Whole-log reader burn-down (W138.5, GG-2014, ADR-0079)

**Last reviewed:** 2026-12-04 (W139.3 section added at the end). Allowlist: `tests/ledger_read_allowlist.txt` 103 lines / 101 entries -> 82 lines / 80 entries (155 -> 130 reads).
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

One-offs (installers' `readback`, repairs, preflight, one-time analyses) stay on the allowlist: 63 entries in 59 files, each marked `# one-off` above it.
`--prune` now keeps comments in place (it used to move them to the top), so the marks survive.

## Not done
- No box read: nothing here was run on the box; memory effect on the real ledgers is **not measured**. The tracemalloc test shows an 8 MB fixture peaks >20x lower.


---

## W139.3 (2026-12-04): what the hourly minima name, and what was fixed
Source: `mem_sample_read` stem `20261204T0048Z_w139_3_mem_sample_read` (box, ran 00:56Z; 4,332 samples, 12-01 00:45Z -> 12-04 00:56Z). `--since` is fixed at 12-01 in the box
task, so the rows below are that output filtered to hours after 12-03 05:12Z. Floor 250 MB. Hours not listed were at or above it.

| UTC hour | Min MB | Top process (RSS) | Label |
|---|---|---|---|
| 12-03 13 (13:50) | 188 | `calibration_engine.py` 365 MB | **named** (also 12-01 13Z 409 MB, 12-02 13Z 311 MB: the daily 13:49 cron, three days running) |
| 12-03 16 (16:54) | 159 | `python` 385 MB | cron match, below |
| 12-03 17 (17:14) | 158 | `python` 375 MB | cron match |
| 12-03 18 (18:25) | 58 | `python` 276 MB | cron match |
| 12-03 19 (19:04) | 105 | `python` 398 MB | cron match |
| 12-03 20 (20:54) | 86 | `python` 491 MB | cron match |
| 12-03 21 (21:44) | 127 | `python` 289 MB | cron match |
| 12-03 23 (23:43) | 50 | `python` 459 MB | cron match |
| 12-04 00 (00:23) | 156 | `python` 304 MB | cron match |

**"python" is a match to `deploy/cron.conf`, not a reading.** A job started as `python scripts/x.py` is already named `x.py`, so an unnamed `python` is a `-m` job (or `-c`). Every
one of the eight minutes falls 0-3 min after a start of the NBA engine crons in game hours (16-23, 0-4Z): L663 `nba_engine.live` + `live_v2` (`:2,:12,...`), L666 `nba_engine.live_v3`
(`:3,:13,...`); the 23:43 and 00:23 minutes are also within 6 min of L670 `nba_engine.catchup`. The three share `/tmp/nba_engine_live.lock`, so they do not overlap each other, only the other jobs of those minutes.
Which of the four it was is **not known** until the `-m` naming (below) is on the box and read. The same unnamed `python` also fills 12-01 02Z/16-18Z/23Z and 12-02 17Z -> 12-03 04Z.

**Fixed (all with old-vs-new on fixtures; nothing run on the box):**
- `scripts/mem_sample.py`: `python -m pkg.mod` is logged as `pkg.mod`, `-c` as `python_-c`; the second-largest process is logged too (optional 7th/8th fields; the reader still takes the first six, and prints `+ name MB` when present), so a minute with two heavy jobs can be named next time.
- `nba_engine/live.py`, `live_v2.py`, `live_v3.py` (three processes every 10 min in game hours): the price archive (all series, ~100 MB per day on the box, `disk_read` 11-24) was loaded for two days as a list of dicts, the first day's list still held while the second built.
  Now two streamed passes (`live.pending_quotes`): events, then the quote of each event still to log. Parquet reads project the columns used (`load_history`, `abbr_id_map`). `live_v3`'s injury-snapshot log is streamed (it was read whole twice per run).
- `pregame_shadow/calibration_engine.py` (daily 13:49Z): each cell's ledger (47-90 MB) was loaded as dicts to take a row count and two timestamps; now one streamed pass (`ledger_summary`). NHL joins keep only the ledger rows a settled row joins to.

| Fixture | Old peak RSS | New peak RSS | Output |
|---|---|---|---|
| `live.run`, 2 archive days of 110 MB, 300k NBA-series rows each, wide parquet store | 1,179 MB | 127 MB (the pandas baseline) | rows.jsonl, status.json, coverage.jsonl byte-identical (small fixture: 12 rows, ties, post-cutoff rows, torn lines) |
| `calibration_engine.run`, 5 cells x 76 MB ledgers | 750 MB | 147 MB | result JSON byte-identical |

**What the fixtures do not say:** the box's real share of NBA-series rows in the day file, and the real width of the `team_box` store, are unknown, so the real saving is unknown. Peak RSS on the fixture includes ~127 MB of
pandas that no change here removes. The settled-rows list in `calibration_engine` and the injury-snapshot dicts in `live_v3` are still held whole.

**Blind spot in the detector (GG-2034):** `tests/test_no_whole_file_ledger_reads.py` finds reads of a path literal or a module constant. `calibration_engine._jsonl(p)` and `live.read_archive(day, dir)` take the path as a parameter,
so neither was on the allowlist and neither was counted in the 30 -> 16 of W138.5. Allowlist entries pruned by this block: **0** (no entry was for a reader fixed here). The `load_manifest` entry stays (a manifest per cell, small).

## What is left (W139.3)
- Hours 12-02 17Z -> 12-03 04Z and 12-03 16Z -> 12-04 00Z stay unexplained until a read after the deploy names the `-m` job.
- `capacity_read.py` 574 MB (12-03 01:18Z, min 42 MB): a box task run by hand, before the 05:12Z window; not fixed here.
- Other recurring processes that were the top process at a minimum above the floor (06:15Z `demo_fill_markout_collector.py` 253 MB min): not touched.
- No stagger prepared: the sampler logged one process per minute, so no pair of overlapping heavy jobs can be named from the data. The second-process field is how the next read names one.


---

## W140.4 (2026-12-04): the detector now sees readers whose path is a parameter (GG-2034)
New test `tests/test_no_param_ledger_reads.py` + baseline `tests/ledger_read_param_baseline.txt` (shrink-only, own growth test, every entry marked `recurring` or `one-off`).
It flags, in `src/` and `scripts/`, `read_text / read_bytes / readlines / read()` / `json.load` / `pd.read_*` / `np.load*` / `list(f)` / unconditional `[.. for l in f]` on a path that is a
parameter, a variable, a glob loop, an attribute or a config subscript. Not detected (stated in the test docstring): append-loops that accumulate rows, reads hidden inside a wrapper, handles of unknown origin.
The old detector's hits are not counted twice (`flagged_calls` added to it; its behaviour is unchanged). Files W140.1-3 edit are in `EXEMPT` (listed in the baseline, not enforced until the next batch).

| | Entries | Of which recurring (reachable from a live or paused registry job, service or healthcheck; same static closure as W138.5) |
|---|---|---|
| Found by the new detector on origin/main d460aec | 309 (354 reads) | **94** (6 in exempt files) |
| After this block | 276 (312 reads) | **61** (6 exempt, 55 enforced) |

Recurring: 94 -> 61. 33 left the count: **2 converted**, **31 marked** `# ledger-read-ok: <why>` where the bound is structural and checked (frozen models / maps / tables / schedules committed to git, 4-200 kB; `/proc`; a PEM key; `.env` and override files), plus detector fixes
(a `seek()`-then-read tail, `json.load(urlopen(..))`). Nothing was added to `ledger_read_allowlist.txt` and nothing could be pruned from it: neither converted reader was ever on it (that is the blind spot).

**Converted (streamed with `io_jsonl.iter_lines`; old-vs-new in `tests/test_w140_4_param_readers.py`):**
- `scripts/combo_rfq_demo.py::nightly_remaining`: the demo RFQ ledger (append-only, daily 18:17Z). 8 MB fixture: peak 0.1x of the file or less, was >1x; counts identical (torn, blank, CRLF, other-day rows).
- `scripts/run_band_monitor.py::load_t4_ledger`: the T4M-PROJ resolved ledger (weekly Mon 14:20Z; local copy of the box's `t4_mlb_resolved_ledger.jsonl` is 2.7 MB, 12-03). Output list identical; a corrupt row still raises. The result list still dominates its memory.

**Recurring and still read whole: 55 enforced entries, none an append-only log.** All "size unmeasured on the box" unless noted. By class:
- **State documents (classed from the code, not size-checked, except where noted):** `run_ride_board._load_state` (every 5 min; pruned to 48 h), `nba_lineup_window_capture.load_state` (every 15 min; last report + book), `thin_market_depth_capture.load_state` (hourly; settled tickers deleted), `validators._load_state`, `exposure_gate.load_state/load_settled`, `nhl/nfl_*_shadow.load_prev`, `catchup`, `weekly.load_state`, `archive_dense_capture._load_state` (paused), `demo_fill_markout_collector.get_epoch`.
- **Paper portfolio JSON (not streamable as one document):** `paper_trader` x2, `t4_fill_status.closed_t4_positions`, `build_t4_resolved_ledger`, `exp_retrospective_core`, `run_mlb_calib_monitor`, `t571_verify`. Measured: the local cache copy of the box's MLB T4 portfolio is **9.6 MB** (12-03), i.e. roughly 100 MB parsed. Weekly or MLB-season; MLB idle. **This is the largest item left**; the fix is incremental state or an index, not streaming.
- **Per-day / per-season documents and tables:** `run_t2/t3/t4` pregame context, `t3_signal_loader`, `nba_combo_shadow.make_forecaster` (`box.json`, about 1.8 MB at 12-02 from the GG-2035 error offset), `nba_engine.live*` `team_game_<season>.parquet` (about 1k rows x columns: small by arithmetic, not measured), `passyds_model` parquet frames, `nhl_event_store` / `nhl_ingest`, `calibration_engine.load_schedule`, `mlb_board_daily` and `nfl_combo_shadow` (paused).
- `disk_retention.read_bytes`: the helper's contract is to return whole bytes; its callers are a survey script and a test.

**Left for the next batch because W140.1-3 own them (6 recurring entries, listed in the baseline as exempt):** `run_nba_engine_props_shadow` (`load_tips` x2, `refresh`: `box.json`, tips), `nba_ingest.load_season`, `nba_player_ingest.load_players`, `run_nfl_inplay_shadow.load_prev`, `coverage.d6_layers` (the other exempt files had no recurring hits). Also 216 one-off entries (installers, repairs, analyses) stay.

**Not verified:** nothing run on the box; sizes above are from a local cache copy or arithmetic, not a box read; the closure is static (a dynamic import or a `-m` job outside the registry key is missed); the "marked" entries rest on the file being committed to git, which a caller passing another path would not satisfy.

Merge note (W140.4): W140.2 landed `nba_static_schedule.load_runtime_amendments` and `refresh_amendments` (two new `read_text` calls on a path parameter, the schedule amendments file) while this PR was open. The file is in `EXEMPT` with the other W140.2 files; they are not in the baseline, so the next batch must measure and convert or mark them when it un-exempts the file.
