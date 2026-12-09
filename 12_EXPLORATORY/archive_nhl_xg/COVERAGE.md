# W152.3 coverage: MoneyPuck game-by-game NHL team rows in Muse's archive (eignacio1/sports-intel-archive, pinned SHA feab5346af580ae17496c4a6e9a62b2bb75bca74)

Read through the git trees API (listing) and the contents API (one raw file at a time). No clone, no write. `fetch_xg.py` verifies each downloaded file
against its git blob SHA from the tree before parsing, then deletes it. Archive HEAD at 2026-12-08T05:00Z. The earlier pin in `closing_lines.py`
(018634eca) predates these chunks; this block pins its own SHA.

## Where the game rows live (the answer to "files = []")
Muse's xG asset row (`muse_nhl_xg_lines_edge_sources`) has `files = []` and R-080 covers xG *definitions*. The game rows are somewhere else:
**`L3-split/nhl/splits/C-<id>.claims.jsonl`** (a monolith, 94-99 MB, all five situations) **or `C-<id>-<situation>.claims.jsonl`** (five files of ~19 MB, 178
chunks are monoliths and 196 are split), for **chunk ids C-1378..C-1751** in `QUEUE.md` ("NHL | moneypuck team game-level | Team=<abbr> | <season>").
One chunk = one team-season, Regular Season only, five situations (`all`, `5on5`, `5on4`, `4on5`, `other`), 100 metric columns per game row. The source card is
`sources/nhl/splits-moneypuck-game-level-teams.md`. At this SHA the 374 chunks are 1,158 files and about 35 GB: the box must never carry them.

## Seasons x teams (QUEUE rows vs files at the pinned SHA)
| season | chunks queued | chunks with files | sample chunk parsed | per-game rows with date and game id, blob verified |
|---|---|---|---|---|
| 2014-15 | 30 | 30 | ANA 82 games, 20141009..20150411 | yes |
| 2015-16 | 30 | 30 | ANA 82 games, 20151010..20160410 | yes |
| 2016-17 | 30 | 30 | ANA 82 games, 20161013..20170409 | yes |
| 2017-18 | 31 | 31 | ANA 82 games, 20171005..20180407 | yes |
| 2018-19 | 31 | 31 | ANA 82 games, 20181003..20190405 | yes |
| 2019-20 | 31 | 31 | ANA 71 games, 20191003..20200311 | yes |
| 2020-21 | 31 | 31 | ANA 56 games, 20210114..20210508 | yes |
| 2021-22 | 32 | 32 | ANA 82 games, 20211013..20220429 | yes |
| 2022-23 | 32 | 32 | ANA 82 games, 20221012..20230413 | yes |
| 2023-24 | 32 | 32 | ANA 82 games, 20231014..20240418 | yes |
| 2024-25 | 32 | 32 | ANA 82 games, 20241012..20250416 | yes |
| 2025-26 | 32 | 32 | ANA 82 games, 20251009..20260416 | yes |

374 of 374 queued chunks have files (30 teams 2014-15..2016-17, 31 for 2017-18..2020-21, 32 from 2021-22). 2019-20 stops at the 03-11 pause (ANA played 71), and 2020-21
is the 56-game season. Playoff games (`playoffGame=1`) are not in these chunks. Per-team lists are in `coverage.json`. Only 2025-26 was reduced to a table
(`xg_team_games_2025-26.csv.gz`: 32 teams x 82 games x 2 situations = 5,248 rows, all 32 files blob-verified, `SOURCES_2025-26.json`); the other eleven seasons are
verified by one sample chunk each, not parsed in full.

## Are rows per game, with dates? Yes, but the structure is in the claim text
Each record is ONE metric of ONE game (`id` like `ana-c1378-2025020021-all-xgoalspercentage`, 8,200 records per team-season per situation = 82 games x 100 metrics).
- The record's own `game_id` field is **null**; the NHL game id is in the `id` and in the `claim` text.
- The game date, opponent and side exist **only in the `claim` string**: `... game 2025020021 vs SEA (AWAY, 20251009), situation=all ...` (YYYYMMDD, the
  MoneyPuck `gameDate`). Older seasons spell dotted opponents (`S.J`, `L.A`, `N.J`, `T.B`); the parser handles both.
- So point-in-time is possible (a date on every row, strictly-before cut), but a consumer must parse the claim; there is no date column.
- Integrity: in 2025-26, goals-for at situation `all` equals the Muse closing-table final score in 985 of 985 regulation games, and the table passes a mirror test (one
  team's goals-for and xG-for are its opponent's against, every game appears twice) in `tests/test_nhl_archive_xg.py`.

## Point-in-time limits (said, not corrected)
- Game rows are published after the game, so a feature built from games dated strictly before the target game is clean; same-day rows are never used.
- MoneyPuck's xG model is a fitted model whose training span includes later seasons. The numbers in each row are fixed as published (the sampled chunk's `source_date` is 2026-11-15), but the
  xG vintage is not point-in-time. A strictly point-in-time xG would be the bot's own out-of-time xG (`nhl_engine/inputs.py`).

## Terms
MoneyPuck.com: free for non-commercial use and journalists; **credit MoneyPuck.com**. Used here for research only. The MoneyPuck game-by-game file is also in the bot's own
SCRIPT family (`data_offload/TRIAGE.md`), install pending Earl (B-128); this block installs nothing and puts nothing on the box.
