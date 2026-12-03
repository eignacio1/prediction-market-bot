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
