# W181.7 — the chain, news to price (measured 2026-12-25, window 12-11 to 12-25)

"Announced" and "at the source" times are **not recorded by any source**: every Muse row carries only the time Muse read it. So the chain is
timed from Muse's read stamp. "Server" = the repo plus the box's 5-minute pull; **no server timing was read** (no box access in this block).

| Sport, news | Source | Muse wrote it (last) | Copy into our repo: scheduled runs | Price that would read it | Switch on the server | First broken link |
|---|---|---|---|---|---|---|
| NBA lineups (with "out" rows) | Muse, from rotowire | 12-25 18:58Z (first game 17:00Z) | 4.3 h (12-23); 12-25 was by hand, 0.3 h | late reprice every 15 min 17Z-03Z; board engines | late reprice ON (set on its command line); **board engines OFF** (no `nba:lineups` family) | **copy lands late** |
| NBA injury report | league site: refuses our server | no file ever | no source | late reprice and board read `data/raw/nba_injury` (empty on 12-25: 0 of 5 games) | ON | **no permitted source** (the lineup "out" rows are the only substitute) |
| NBA scratches (game-time) | same as lineups | same | same | same | same | covered by lineups only; no separate feed |
| NHL goalies | Muse | 12-22 22:01Z (none 12-23 on) | 1.7 h (12-21), 13.8 h (12-22) | board engines, NHL goalie input | `PM_MUSE_SNAPSHOT_VENDOR` on in `.env`, **but `NHL_MUSE_DIR` names the old folder** | **the price reads the frozen test folder** (newest goalie file 12-08); and no Muse file since 12-22 |
| NHL injuries | Muse family `nhl:injuries` | never delivered | no source | `who_plays_nhl.injury_rows` (feeds team form, ON) | ON, 0 rows | **Muse has never delivered the file** |
| NHL scratches | free NHL API `right-rail` | n/a (no publication time) | not copied: read by the server itself | `injury_rows` with `PM_NHL_SCRATCHES=on` | **OFF** (built in this block), no runner | **built, not switched on** |
| NHL lineups | none | no family | no source | none | n/a | **no source** |
| NFL inactives (with the starting quarterback when listed) | Muse | 12-25 16:36Z (kickoff 18:00Z) | 3.6 h (12-21), 3.6 h (12-24); 12-25 by hand, 2.7 h, after kickoff | board NFL player props (`box_sources.nfl_availability`) | `PM_NFL_AVAILABILITY` **OFF** (readback 12-23) | **copy lands late**, then **switch off** |
| NFL practice report | Muse; also `nfl_injury_snapshot.py` capture | 12-25 01:33Z | 3.9 h median (2 files) | **none** | n/a | **no reader** |
| NFL roles / depth chart | Muse | 12-23 21:24Z | 6.3 h (1 file) | **none** | n/a | **no reader** |
| NFL quarterback change | — | — | — | — | — | 181.2's block; not measured here |

Copy delay = commit time minus the newest row stamp the commit brought (read from `git log --first-parent` on the live folder; the
script is not kept, because research files may not start other programs). The files added when the live folder was first
filled are backfills (delays of 24 to 140 h) and are left out of the table.

## Why the copy is late: scheduled GitHub jobs do not run on schedule

| Workflow | Asked | Got (last 100 scheduled runs, 11-20 to 12-25) |
|---|---|---|
| `nba_ir_relay` (every 15 min, 14Z-04Z) | about 76 starts a day | 2 to 6 a day; median gap 358 min, p90 983, max 1303 |
| `nhl_goalie_probe` (every 10 min) | dozens a day | about 2 a day; median gap 360 min |
| `muse_live_refresh` (23:52Z, 04:37Z) | on time | starts 3.5 to 7 h late |
| any workflow started by `workflow_dispatch` | now | started in about 21 s |

So a more frequent schedule changes nothing. "The server asks" needs a secret on the server, which the block forbids. Chosen: a run that
loops and then starts its successor by dispatch (public repository, so no charge).

## Readers, replayed on real files (`reader_replay.py`, `nfl_replay.py`)

These are time stamps from the normal reader. They are not prices: the engines need the server's event stores.

- **NBA 12-25:** 4 games read, all stamped 18:58Z; players out: MIA@BOS 1, PHI@LAL 2, OKC@MIN 9, DEN@GSW 7. Before this block the shared
  reader read **0 games** from the same file (GG-2176); two of the price paths used a workaround.
- **NHL 12-22:** the goalie reader finds 11 of 11 games, stamped 22:01Z, when given the live folder. The folder the server is pointed at has no 12-22 file.
- **NFL:** 12-24 HOU@PHI read 23:52Z, 1.4 h before kickoff; 12-25 GB@CHI read 16:36Z, 1.4 h before. 12-20: 11 games stamped, only 1 before kickoff.
  Names matched / unmatched with the switch on: 12-20 66 / 43, 12-24 9 / 2, 12-25 7 / 0 (the rest are players the layer would not price).
