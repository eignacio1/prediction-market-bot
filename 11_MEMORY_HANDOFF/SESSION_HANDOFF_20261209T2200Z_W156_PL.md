# Handoff W156 power-ledger refresh (2026-12-09): PROOF P3

vision_pillar: PROOF (P3) | gap_measure: forward tests that can decide this season | gap_delta: **15 of 34 (12-06) -> 17 of 42 (12-09)** | surface_delta: 0 live (one read-only allowlisted box task, not run)
pattern_sweep: n-now / rate arithmetic reuses STEPBACK_W150_1's reach rule (same flags reproduced: `changed_since_stepback` is empty, tested); no other file restates it.

## What changed
- `12_EXPLORATORY/edge_location/power_ledger/power_ledger.py`: new `--forward-asof` section (and `--counts`). Per live forward test: judged n, n now, rate per week in season, projected date of each look, units by season end, power at season end (fixed-sample one-sided 0.05; OBF rows n / 1.03; blank where the PREREG is a minimum n), a "cannot reach judged n" flag, and the pooled family it could join (B-198). The existing W124.1 section is untouched.
- `POWER_LEDGER.md` / `power_ledger.json` regenerated, source and date on the section header.
- `scripts/forward_counts_read.py` + box task `forward_counts_read`: COUNTS ONLY (games per sport x market type since each forward start, trailing-14-day rate); reads start_time_utc, sport, market_type, event_ticker and whether y is present, never a value (a test shows two ledgers with different y give identical output). Streams once.
- Fixtures: `tests/test_w156_power_ledger_forward.py` (9).

## Count, before -> after
15 of 34 (STEPBACK_W150_1's stored flags; the message that opened this block said 13: the file says 15, I used the file) -> 17 of 42. The 8 PREREGs added: H-POOLED-1 (can: 587 games by about 01-22, reach date, its looks open the first Tuesday on or after), EXP-NHLDEPTH-001 (can, 370 games by about 01-29), and six that cannot (H-DEPTH-ARCH-1 / PAM-7, PAM-5, PAM-8, NFL-COV-1, PAM-WR-1, EXP-NBAMATCHUP-001), each at the FAMILY rate, an upper bound, so "cannot" is firm. Pools named per row: H-POOLED-1 for spread leaves; H-POOLED-2 has no candidate (W156.2); the rest "none registered".

## TO RUN (window, after 04Z, one at a time)
`forward_counts_read`; then `python3 12_EXPLORATORY/edge_location/power_ledger/power_ledger.py --out ... --md ... --forward-asof <date> --counts <that output>` and commit the regenerated files.

## Not verified
- The committed section uses stored n-now and rates (counts source says "none"); nothing was read on the box.
- Counts are GAMES settled, not priced rows or positions: an upper bound for H-POOLED-1's games with a position and for in-play rows (the 300-row bound is not dated).
- Leaf-level rows (LEAF-MAP-FWD, V2, KEY-FAV, NFL v3) keep the 12-06 stored reach flags; their per-leaf counts need a leaf read this block does not do.
- Rows with flag OFF count from today (no PREREG clock). sd / delta for the 8 added rows are the leaf median 0.298 / +0.05 where the PREREG gives none; the 12-06 table's 0.5-ceiling rows are unchanged.
- The 8 added PREREGs are the ones I could name from HYPOTHESIS_DOCTRINE; a registry-wide sweep for others was not done.
- Also open from the same session: W156.2 (PR #781), GG-2076 read not yet run.
