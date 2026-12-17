# Muse daily snapshots: do they reach a decision in time? (W153.5, 2026-12-09)

Measured from Muse's commit times (`latency_2026-12-08.json`, archive head `8243720d`, read for timing only), the box over ssh (light, read-only),
and the code. First-game times: NHL API schedule for 12-08 (first puck 2026-12-09T00:00Z); NBA 12-08 games (BOS@ATL, SAS@MEM, from Muse's own refs file)
are not in the vendored schedule (Cup / amendment), so the NBA tip is "evening ET".

**Window:** Muse wrote files on 12-01 and 12-08 only in the last 9 days (no file 11-25..11-30 except `nhl closes` 11-30, none 12-02..12-07). So "the last three days" is one slate, 12-08.

| Family | Muse slot (PT) | Muse wrote (UTC) | On the box | Read by | Decision | In time? |
|---|---|---|---|---|---|---|
| NHL goalies | 14:00 | 12-08 22:09 (stamp 22:00; 9 min lag); 12-01 had 08:00 and 10:00 slots too | **No.** `exp_output/NHL_MUSE` empty since 11-26 (`nhl_muse_fetch` -> NO_TOKEN; no cron, no token) | `nhl_depth.depth_for_row` via `NHL_MUSE_DIR`; shadow tag on the `nhl_v2` arm, `split_applied` False | NHL game cells, first puck 12-09 00:00Z | **Muse side Y (110 min before first puck). Box side N: never arrives.** Any row tagged before 22:09Z gets `prior_only` by the PIT rule |
| NHL refs | 10:00 | 12-08 18:00 (stamp 17:59) | No | nobody (officials leaf is `unknown` by design) | n/a | Muse Y (6 h before puck); no reader, no box copy |
| NHL closes | 09:00 | 12-08 17:04 (describes 12-07) | No | nobody | none: it is the PRIOR day's score + closing moneyline | N by design: a record for backward scoring, never a pre-game input |
| NBA refs | 10:00 | 12-08 17:58 (2 games) | No | `nba_depth.ref_leaf` exists, but `filter_supply._default_depth_inputs` passes no crew: S5 is `unknown` on every row | NBA game cells, evening ET tips | Muse Y (~5 h+ before tips); box N; no run-time reader |
| NBA lineups | 16:00, 18:45 | **MISSED both** (12-08 23:57, 12-09 02:45): source page parlae.io/fantasy/nba/lineups is "Gone", second MISSED in a row | No | `nba_depth.lineup_leaf` exists; `filter_supply` passes no snapshot: S3 is `unknown` | NBA game cells | **N: no data exists for 12-08.** The box's lineup input is the league injury report cache (S7), and `data/raw/nba_injury` was empty on the box today |
| NFL inactives | game days | last file 11-23 (none for 11-26, 11-29, 12-03, 12-06) | No | nobody; the box has its own `nfl_injury_snapshot` cron (every 30 min) | NFL game cells | N: Muse stopped; redundant with the box's own source |

## What is broken, and what is not
- **The existing fetch is not broken.** `scripts/nhl_muse_fetch.py` at the pin, run locally today: 30 of 30 files, 451,508 bytes, 0 failed. The problem is the path, three parts: (1) the box has no token (`NO_TOKEN`), (2) nothing schedules the fetch, (3) it can only read the PREREG pin `ab9951c` (committed 11-25), so even a working box would hold 11-10..11-24 and none of the 12-01 / 12-08 files.
- **For three of the four NHL / NBA families there is no reader to deliver to.** Only NHL goalies is read at run time.
- **NBA lineups: Muse's source is gone.** It spent two of its daily runs on 12-08 to write MISSED markers. That needs a replacement source (Muse's call; registered as a gap).

## What was built (BUILT OFF, nothing runs on the box)
- `src/prediction_market_bot/archive_intake/snapshots.py` + `scripts/muse_snapshot_vendor.py`: vendor a family's snapshot files at an explicit pinned SHA (gh contents API, per file, no clone, never writes to the archive, caps 1 MB / file, 8 MB total, manifest with sha256 and PIT stamps, `--verify` offline, `--latency` read-only).
- Vendored today at the PREREG pin (moved byte-identical to `qualitative_data/archive_vendor/snapshots/pinned/H-DEPTH-NHL-1/` in W160.6; a live, daily-refreshed copy of every family is `snapshots/live/`): was `qualitative_data/archive_vendor/snapshots/nhl/` (15 goalies + 15 refs, 30 files, byte-identical to `nhl_muse_fetch` output; the reader parses 590 goalie rows from it).
- Key `PM_MUSE_SNAPSHOT_VENDOR` (unset = off). The switch-on step is two env lines on the box (`PM_MUSE_SNAPSHOT_VENDOR=on`, `NHL_MUSE_DIR=<repo>/qualitative_data/archive_vendor/snapshots/nhl`) after memory is green: **Earl approves by name.** `nhl_depth.py` is untouched (153.1 / #760 is still open).
- A pin bump (vendoring 12-01 / 12-08 or later) is one command with a new `--sha`, and a PREREG amendment to H-DEPTH-NHL-1 line 13 first: Earl's.

## Not verified
- When Muse's 12-08 NBA games tip (not in the vendored schedule); "in time" for NBA is therefore stated as hours before an evening tip, not minutes.
- When each shadow cell actually decides on a game day; I used the first game as the bound.
- Pre-12-01 latency (the window is the 9 days listed above).
