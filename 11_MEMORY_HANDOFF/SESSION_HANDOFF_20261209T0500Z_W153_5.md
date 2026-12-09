# W153.5 handoff — Muse snapshots to the box (DEPTH; RUNNING R1)
Table and findings: `12_EXPLORATORY/muse_snapshot_intake/README.md` (data: `latency_2026-12-08.json`).
- **Result:** of six Muse snapshot families, NONE reaches the box. Only NHL goalies has a run-time reader (nhl_depth, shadow tag). NBA lineups source is gone (2 MISSED 12-08). Existing fetch is sound; the path is the problem (no token, no schedule, pinned to 11-25).
- **Built OFF:** `archive_intake/snapshots.py`, `scripts/muse_snapshot_vendor.py`, 30 NHL files vendored at the PREREG pin (byte-identical to nhl_muse_fetch), asset row `muse_snapshots_nhl_vendored`, tests `tests/test_w153_5_muse_snapshots.py`. Nothing runs on the box. nhl_depth.py untouched.
- **Earl, by name:** (1) switch-on = `PM_MUSE_SNAPSHOT_VENDOR=on` + `NHL_MUSE_DIR` to the vendored dir, after memory is green; (2) a pin bump (12-01 / 12-08 files) = H-DEPTH-NHL-1 amendment, then `muse_snapshot_vendor.py --sha <new>`.
- vision_pillar: DEPTH (D4 point-in-time layers); gap_measure: open GG; gap_delta: +2 (GG-2070, GG-2071); surface_delta: 0 running, +1 built-off script, +1 asset row; pattern_sweep: grepped src/ scripts/ tests/ for NHL_MUSE_DIR, lineup_snap, crew: only nhl_depth reads Muse files.
- TO RUN: none (light ssh reads done: NHL_MUSE listing, env key names, crontab, vendor dir).
- Not verified: NBA 12-08 tip times; shadow cells' real decision times; pre-12-01 latency.
