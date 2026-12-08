# W151.4 coverage: NBA team shot-zone chunks (archive eignacio1/sports-intel-archive, pinned SHA 8d8d615275c5e10f3c43501388aab66cb54f39ba)

Read through the git trees API and blobs API only; no clone. Chunks are at `L3-split/nba/splits/C-<id>.claims.jsonl`; the QUEUE lists 335 shot-zone chunks, 95 are present at this SHA.

| season (queue) | chunk ids | teams present | of |
|---|---|---|---|
| 2025-26 | C-5800..C-5829 | 30 | 30 |
| 2024-25 | C-5830..C-5859 | 30 | 30 |
| 2023-24 | C-5860..C-5888 | 29 | 30 |
| 2025-26 as_of re-records | C-6132..C-6136 (ATL, BKN, BOS, CHA, CHI; source_date 2026-12-01) | 5 | not needed for this score |
| 2015-16 .. 2022-23 | C-5889.. and C-6100.. | 0 | queued, not delivered |

Checks: each chunk has 42 rows (7 zones x fgm/fga/pct, own and opponent), all REPORTED; team and season in each file match the queue, including C-5846 (MIL 2024-25), C-5875 (MIA 2023-24) and C-5882 (PHI 2023-24), which are included keyed by queue team and season. No chunk mentions SUPERSEDED, so none excluded.

Result of step 2: **2024-25 has 30 of 30 teams, so the score may proceed.** 2025-26 games use 2024-25 profiles only (prior season). Not yet done: derived table, the pooled and per-leaf score on the 397 priced games (rows: `12_EXPLORATORY/nba_arch_w109/applied_path_out_rows.csv.gz`, bid/ask/mid at tip-1h, outcome y), `nba_archive.py`, HYPOTHESIS_DOCTRINE row, handoff. Chunks are cached only in a scratchpad, not committed.
