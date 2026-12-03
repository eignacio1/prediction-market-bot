<!-- session-meta
task_id: W138.5
tier: STANDARD
timestamp: 2026-12-03T04:45:00Z
commit: e949f72
one_line_summary: W138.5: 20 recurring whole-log readers now stream; recurring readers on the allowlist 30 -> 16 (all JSON documents); allowlist 101 -> 80 entries; PR #670 open, CI red on a W138.3 test that also fails on main
gg_touched: GG-2014
adr_touched: ADR-0079 (progress only)
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: recurring whole-log readers on the allowlist; allowlist lines
gap_delta: 30 -> 16 recurring; 103 -> 82 lines (tests/ledger_read_allowlist.txt, git 5d5dc44 vs branch); box memory effect not measured
pattern_sweep: whole-file read of an append-only ledger; searched src/ scripts/ via tests/test_no_whole_file_ledger_reads.py; 20 sites fixed, 16 JSON-document readers remain (BURN_DOWN.md)
surface_delta: 0
-->

## Strategic Decisions This Session
None - implementation-only session.

## Pending
PR #670 not merged: Test Suite fails only test_w138_3_pot_of_gold::test_flag_off_is_byte_identical_to_pre_wave, which also fails on main at a760ea1 (W138.3). Merge after it is fixed, or on operator say-so. Then run the box memory read to measure the effect.

Resume: cd PM-worktrees/20261203T034343Z-w138-5-whole-log-readers; gh pr checks 670.

# W138.5 handoff - whole-log readers to streaming (PLUMBING, GG-2014)
**Measure:** recurring whole-log readers on the allowlist **30 -> 16**, and the 16 left all read JSON documents, not append logs (excluding the one owned by
another block). Allowlist 103 -> 82 lines, 101 -> 80 entries, 155 -> 130 reads (source: `tests/ledger_read_allowlist.txt`, git 5d5dc44 vs this branch).
**Did:** 20 reader sites converted (list in `12_EXPLORATORY/box_memory/BURN_DOWN.md`); new helpers `io_jsonl.iter_lines`, `io_jsonl.last_line`,
`scoring.first_row_per_market_stream`; `tests/test_w138_5_streaming_readers.py` (old expression vs new on fixtures with blanks, CRLF, torn rows, ties;
old-vs-new subprocess run for autoflip / flip check; tracemalloc peak). 2 bounded reads marked `# ledger-read-ok`.
63 one-off entries marked `# one-off`; `--prune` keeps comments in place (test file edit).
**surface_delta:** 0. **pattern_sweep:** src/ scripts/ greps for the same pattern are the allowlist itself; the rest are listed in BURN_DOWN.
**Not verified:** nothing run on the box; real-ledger memory unmeasured; the recurring classification is a static import closure; sizes of the 16 remaining
JSON documents unknown; `iter_lines` differs from `splitlines` only for rows containing raw U+2028/U+0085/etc (JSON writers escape them); io_jsonl reads
UTF-8 where `read_text` used the locale default. No deploy_truth_read used.
