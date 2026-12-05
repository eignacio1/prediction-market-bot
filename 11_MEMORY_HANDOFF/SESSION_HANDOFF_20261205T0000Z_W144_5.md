<!-- session-meta
task_id: W144.5
tier: STANDARD
timestamp: 2026-12-05T00:00:00Z
commit: 414753f
one_line_summary: W144.5: EXP-047 closed days rotate into gz segments under the writers' lock (writers untouched), every reader reads the union, box tasks wait (bounded) for memory. Rate PROJECTED ~0.33 -> ~0.02 pct/day; nothing measured on the box yet.
gg_touched: GG-2049 (still OPEN until the 24 h snapshot diff is read)
adr_touched: ADR-0079 (PROPOSED, item 4 held: writers unchanged; this block is an EXP-047-only prefix-rotation variant, not the monthly design)
vision_pillar: PLUMBING (disk gate on four approved installs, NFL combos, depth switches)
gap_measure: box disk growth pct/day (gate basis) and MB/day by writer
pattern_sweep: grepped src/ scripts/ 12_EXPLORATORY/ deploy/ for PREGAME_SHADOW_EXP047 / NBAENG_; every hit is in AUDITED in tests/test_w144_5_ledger_rotation.py (a new unaudited hit fails CI)
gap_delta: none measured (projection only: gate basis ~0.33 -> ~0.02 pct/day if the rotation runs; source W143.5 table, not read on the box)
surface_delta: 0 components (rotation runs inside the existing run_disk_retention cron)
-->
# W144.5 handoff - EXP-047 rotation + box-task memory wait (GG-2049, fourth pass)
**Bottom line:** merged code makes the daily `run_disk_retention` cron rotate closed EXP-047 days out of the four live ledger sets (base, C2, S, PAM5) into compressed segments. The writer (`CellLedger`, `run_nba_engine_props_shadow.py`) is not edited. **Nothing has run on the box. The rate below is a projection.**

**How it works** (`src/prediction_market_bot/ledger_rotation.py`, tests `tests/test_w144_5_ledger_rotation.py`, 23 tests, all green on python 3.11)
- Per live file `NBAENG_*.jsonl`: the longest PREFIX of rows older than 3 UTC days (stops at the first newer / unparseable / unterminated row, so order never changes) goes to `<dir>/segments/<ledger>/NNNNNN_<first>_<last>.jsonl.gz`, with `INDEX.jsonl` (rows, bytes, sha256 per segment). Compression runs outside the lock; the swap runs under the writer's own `X.jsonl.lock`: the prefix is re-hashed, and sha(segment decompressed + remainder) must equal sha(original) before two renames. A crash between them leaves a PENDING marker; readers hide that segment and the next run undoes or completes it. Nothing is deleted; any failed check leaves the ledger as it was.
- Readers: `io_jsonl.iter_ledger_lines / ledger_files / glob_ledger_files / ledger_tail_lines / ledger_tail_lines_bytes` (shared lock while opening handles, so no reader straddles a swap). Converted: run_props_arm_orders (glob `*NBA_PLAYER_*_T[23].jsonl` by `ledger_files`), silent_arms (`dir_files`, `_tail_lines`), d6_read, state_of_the_bot (glob + counts), props_c2_read, espn_block_inventory, the props_shadow install readback. evidence_pull.sh needs no edit: `find` over `exp_output/PREGAME_SHADOW_EXP047` is recursive (segments come along; `*.tmp` staging is excluded). It does not list the C2 / S / PAM5 dirs and did not before - not changed.
- Proof (in tests): digest rows/bytes/sha equal before and after rotate; two rotations; each reader gives identical output on a rotated and an unrotated copy; replay of `recent_rows` + `pao.act` over both gives identical outcomes and skips; the writer keeps appending and dedup still refuses a duplicate after rotation; rotation blocks until the writer releases the lock. No EXP-047 reader feeds Look 2.
- Box tasks: `remote_command` now prefixes non-exempt tasks with a poll of `/proc/meminfo` (floor 250 MB, W134.6 slate-peak figure; poll 5 s; max wait 40 s; 40 + 900 + 15 <= ssh_run's 960 s, asserted). It runs anyway at the bound and prints `[mem-wait] waited Ns; MemAvailable=XMB ...` as the first result line. Exempt: `exec_fills_export`, `first_look_verdicts_read`, `box_memory_read*`. Allowlist unchanged.

**Rate by writer** (W143.5 measurements, MB/day plain; compression 20x from the same handoff, NOT re-measured: this Mac holds no box ledgers)
| writer | before | projected after |
|---|---|---|
| EXP047 four dirs | 81 busy / 93 life | ~4.1 / ~4.7 (segments only; live window is steady-state) |
Gate basis (`pct_now + (existing + new) x 30 < 80`): existing ~0.33 pct/day after W143.5 -> ~0.33 - 77/249 = **~0.02** (busy) or ~0 (life). MLB board new = 400 kB x 4 / 24.9 GB = 0.0064 pct/day. At 75%: 75 + (0.02 + 0.0064) x 30 = **~75.8 < 80**, headroom ~0.147 pct/day (~37 MB/day) for NFL combos and depth switches. Before: 75 + (0.33 + 0.0064) x 30 = ~85 (refused). The gate reads a 7-day df slope, so it lags: it will keep reading the old slope until a week of samples passes.
**One-time GB:** not measured. Run `disk_retention_dryrun` on the box after deploy: it prints "would rotate ... freed" per file. Estimate = bytes of the four dirs minus 3 days of writes, x ~0.95.

**TO RUN (window):** (1) deploy_truth_read; (2) `disk_retention_dryrun` for the one-time bytes; (3) `writer_rate_read.py --sizes` now and 24 h after the first rotation, `diff` them - that is the true rate; (4) `python3 -m prediction_market_bot.ledger_rotation --verify` on the box after the first apply (needs `PYTHONPATH=src`).

**NOT verified:** anything on the box (deploy, first-run duration, writer-lock hold time on ~100 MB files, free space during staging, the 20x ratio on these exact files); the box's `disk_retention` cron time vs the writers' cron minute; ad-hoc scripts outside the repo that open these ledgers directly (they now see only the live 3 days); the full suite: on this Mac (python 3.11) it ends 151 failed + 37 collection errors, none in files this block touches (MLB seasonal tests, numpy/pyarrow mismatch); 15 of the 16 failures in the files I compared fail identically on a clean origin/main; the 16th (test_no_param_ledger_reads, my own whole-file reads) is fixed. CI is the check. C1 is not in the rotation set (not named by the block). `Not done:` MLB log, log rotation, ride_board / arm_orders / PRICE_ARCHIVE, the 29 PREGAME_SHADOW readers (NBA game ledgers still HELD).
**Pushback:** the rate numbers are projections from W143.5's table; do not file the four installs on them until the 24 h diff is read. **Surface:** 0. **Dependencies:** deploy of this PR; ADR-0079 stays PROPOSED (this is a narrower variant; a superseding note belongs with the monthly-segment work).

**Deploy truth (read 2026-12-05T07:24Z, after merge 414753f at 07:23Z):** box HEAD f7becfcd (W144.4) does NOT contain 414753f; the check's "box HEAD = origin/main" compared the box to its own stale view. So the rotation code is merged, NOT on the box, nothing rotated. Re-run `deploy_truth_read` after the next deploy tick, then `disk_retention_dryrun`, then two `writer_rate_read.py --sizes` 24 h apart. The `[mem-wait]` line appeared on the live result (MemAvailable=510MB, waited 0s): the wrapper runs from the workflow, so that part is live.
**One-thing-pending:** confirm deploy, then the dry run. Resume: `git fetch origin main`; read this file; queue `deploy_truth_read`.

**Stray branches on origin at close (not mine, not merged; operator routes):** data/nba-injury-reports (150 commits, 0d), session/w141-6-kv-cache-parked (3, 0d), w120-2-candidate-arms (5, 0d).
