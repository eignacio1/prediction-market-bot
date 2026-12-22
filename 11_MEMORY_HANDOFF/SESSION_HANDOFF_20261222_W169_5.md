# W169.5 — PARKED, not finished (2026-12-21 ~23:05 PT)

Branch `w169-5-exec-prints` (worktree `pm-w169-5`). Committed locally; not pushed, no PR. Nothing installed, nothing written on the box.

## Done
- `archive_dense_capture.py --mode history`: per-ticker prints pull with coverage manifest, resumable, <=8 req/s.
- Backfill, calibrate read and DESK read the manifest; net per placement added; `tests/test_w169_5_prints.py`.
- Box key `exec_backfill_pull_prints` (TO RUN, after merge).
- prepush_check: one failure (ledger-read guard), fixed and that guard re-run green; the full check not re-run since.

## Findings so far
- No prints were archived anywhere checked, so item 3 needed this pull first.
- Install gate on the box: REFUSE at any capture size. Disk 77%, existing growth 0.50 pct/day -> 92% in 30 days with no capture (95.7% with the built design). Request rate passes (7.92 < 10). Do not run `archive_dense_install`.
- Lean pull, estimated: ~890 new tickers/day, ~0.3 MB/day, one-off backfill of 65k tickers ~25 MB.

## Left to do
1. Resume the pull (skips covered tickers):
   `python3 scripts/archive_dense_capture.py --mode history --want exp_output/W169_5_PARK/open.json --out exp_output/W169_5_PARK`
2. Re-copy from the box `exp_output/PREGAME_SHADOW/settled` and `data/shadow/nhl` (read-only), then run
   `scripts/exec_backfill_net_read.py --tape exp_output/W169_5_PARK/TRADE_PRINTS --shadow-dir .. --nhl-dir .. --sealed-dir <scratch>` (never open the sealed file)
   and `scripts/desk_explore.py DESK-HOW --stdout-only` with the same dirs.
3. Full prepush_check, push once, PR, finish this handoff.
