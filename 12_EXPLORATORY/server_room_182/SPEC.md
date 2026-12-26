# W182.6 — memory of the board run (S-01)

## Expert sheet
1. Discipline: data engineering on a one-gigabyte Linux box (METHODS_LIBRARY M9, M12).
2. Terms: peak = the process's high-water resident memory (VmHWM; `ru_maxrss` on a Mac). Identical = same output bytes, clock and input pinned.
3. Method: measure by phase, then hold less — one game's inputs at a time, streamed, released before the next.
4. Rejected: raising `MEMORY_MAX_MB` (forbidden); allocator tuning alone (Linux behaviour, cannot be proven on this Mac).
5. Web (one search): [Arrow pools](https://arrow.apache.org/docs/python/generated/pyarrow.MemoryPool.html) `release_unused`, [pandas 59969](https://github.com/pandas-dev/pandas/issues/59969) `malloc_trim` after `to_pandas`. Nothing better than loading less.
6. Evidence: Mac figures are labelled "not the box"; only the window's box dry-run decides. Every saving carries an identity test.
7. Reference class: 181.5 one-game quote filter, 211 to 145 MB, rows identical.
8. Likely failures: a Mac saving taken as the box's; a filter that drops a quote the full file would have used; a released table silently re-read (memory saved, time lost).
9. Have: NHL/NBA event stores, price archive, box dry-run peaks. Lack: Linux container, box access.
