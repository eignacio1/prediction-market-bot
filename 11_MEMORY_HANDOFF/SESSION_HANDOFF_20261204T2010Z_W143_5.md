<!-- session-meta
task_id: W143.5
tier: STANDARD
timestamp: 2026-12-04T20:10:00Z
commit: 2a56ba4
one_line_summary: W143.5: measured the box disk by writer; compress closed thin_capture days, one alarm line per cell in the NBA settle log, 3 registry lines live. Rate NOT cut to 0.2: NBA shadow ledgers (~120 of ~160 MB/day) stay HELD.
gg_touched: GG-2049 (still OPEN), GG-670
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING (disk, the gate on three approved installs)
gap_measure: box disk growth, pct/day (gate basis) and MB/day by writer
gap_delta: gate basis 0.50 -> ~0.33 pct/day PROJECTED (not yet read on the box); one-time ~1.6 GB from thin_capture
pattern_sweep: grepped src/ scripts/ 12_EXPLORATORY/ deploy/ tests/ for books_/candles_/thin_capture readers (only depth_stats.py reads the store; converted) and for consumers of the settle log's ALARM lines (none; project_ops reads its mtime)
surface_delta: 0 components added; 3 registry lines paused -> live (they already ran)
directive_conflicts: none found
-->
# W143.5 handoff - the disk (GG-2049, third pass)
**Bottom line: the install gate will still refuse. The rate is not at 0.2.** What I could prove safe cuts about 0.17 pct/day of the ~0.64 the box really grows. The rest is the NBA shadow ledgers, and I did not touch them.

**Rate by writer** (`scripts/writer_rate_read.py`, run on the box niced, tail-sampled; MB/day of plain bytes; "busy" = last <=8 MB of the file / the span its own timestamps cover, "life" = whole-file average):
| writer | busy | life | compressible | status |
|---|---|---|---|---|
| EXP047 props ledgers, 4 dirs (base, C2, S, PAM5) | 81 | 93 | 20x | HELD |
| NBA PREGAME_SHADOW game + props ledgers | 44 | 21 | 12x | HELD (29 readers, live appenders) |
| thin_capture (books ~18 + candles ~21; from file sizes) | ~40 | ~40 | 7x / 25x | **CUT** |
| PRICE_ARCHIVE (written plain ~90; net after the 14-day gzip ~9) | | | | already retained; Look 2 reads it |
| logs/ride_board | 8 | 55 (throttled 11-19) | 20x | HELD (Look 2) |
| logs/arm_orders | 9 | 12 | 38x | HELD (Look 2) |
| nba_pregame_shadow_settle.log (alarm spam) | 5 | | | **CUT** |
| nfl_inplay (in season, Sun/Mon/Thu only) | ~0 off-window | 28 | 33x | HELD |
| rest | <10 | | | |
Truth check: `disk_samples` 12-02 -> 12-04 = +165 and +157 MB/day (0.66 / 0.63 pct/day; 1 pct = 249 MB). The gate's own 7-day slope reads 0.50. The writer table sums higher than df (busy windows overstate); no writer is off by an order of magnitude.

**What changed (PR #709).**
1. `thin_capture` closed days (books_/candles_, age >= 3 d) compress with the sha256 round trip. ~1.8 GB store -> ~0.2 GB (one-time ~1.6 GB) and ~40 -> ~3.4 MB/day after. Its one reader (`12_EXPLORATORY/thin_markets/depth_stats.py`) reads .gz; the capture's 4 GB cap now counts `*.jsonl*`; the install readback counts rows through io_jsonl. Look 2 does not read this store.
2. `run_nba_pregame_shadow_settle.py`: 825k of its 825k log lines were ALARM LOOKUP_FAILED, one per unsettled row, re-printed every day (123 MB, ~5 MB/day). Now one line per (cell, reason) with n and 3 examples; `--list-alarms` prints all; exit code 3 unchanged; nothing parses those lines.
3. RUNTIME_REGISTRY: `run_props_arm_orders`, `nhl_inplay_shadow`, `run_disk_retention` set `live` (install results 20261204T184751Z / 184836Z; retention installed 11-18), RUNTIME_MAP regenerated. Their alarms can fire now.
4. `scripts/writer_rate_read.py` (`--sizes` writes a snapshot; two a day apart give the TRUE MB/day per file - do this before filing installs).
5. Tests: tests/test_w143_5_disk_rate.py (round trip byte-identical, .gz read, cap, alarm lines, registry); retention policy test updated.

**Projection with the gate's formula** (`data_offload_install.gate`: now% + (existing + new) x 30 < 80). Existing 0.50 -> ~0.33 (-41 MB/day = -0.165 pct/day). With level 74: 74 + 30 x (0.33 + 0.05) = 85 -> still REFUSED. After the one-time thin_capture cut the level is ~67-68: 67.5 + 11.4 = ~79 -> would pass, on the one-time cut, not on the rate. Both numbers are PROJECTIONS: nothing is deployed yet.

**Two things the window needs to know.**
- **The gate's rate is a df slope over 7 days.** The one-time cut makes it negative for a week (base is `max(rate,0)`), so the gate will pass on a flattered number while the true rate stays ~0.33 and grows with the NBA season. Use the snapshot diff, not the gate, to decide. Headroom after the cut: roughly 5 weeks to 80%, ~8 weeks to 90%, if nothing else changes.
- **Real fix = segment the NBA ledgers** (~120 MB/day, 12-20x compressible: ~0.45 pct/day). Dedup is per run_id so the writer is easy; the cost is every reader (EXP047: silent_arms, d6_read, state_of_the_bot, espn_block_inventory, props_c2_read, run_props_arm_orders; PREGAME_SHADOW: 29) must read the union, and I would not ship that before Look 2 (12-08 10:00Z) or without an audit test like `test_w119_4_readers`. One block. Alternative that needs no code: retire a challenger dir (C2 / S / PAM5 are ~20 MB/day each) - the operator's strategic call, not mine.

**Found, not fixed.** The NBA settle cron alarms on every `KXNBAPTS-*` player-points row as `unparseable_ticker` (17.7k of the last 20k lines): the game-market settler loops over the 3 player-points cells it cannot parse. Whether the props are settled elsewhere is not verified.

**NOT verified.** Box deploy of #709, the retention dry run, and the actual thin_capture freed bytes; the rate after the change (needs two snapshots 24 h apart: baseline `sizes_20261204T1935Z.json` is in the session scratchpad only, take a fresh one after deploy); full local suite (this Mac's numpy/pyarrow mismatch stops collection; CI is the check). Not done: ride_board / arm_orders / PRICE_ARCHIVE (Look 2 reads them), MLB idle logs (~1.5 GB, readers not proven), logrotate for *_cron.log (root config; would need a named install task), claim row (claim_session refuses from this branch; close from a clean worktree).
**Pushback:** the block's target (rate <= 0.2) is not reachable by anything provable before Look 2; I stopped at the proven cuts instead of changing 35 ledger readers on a betting day. **Surface:** 0 added. **Dependencies:** deploy of #709; the ledger-segmentation block; operator call on challenger dirs.
