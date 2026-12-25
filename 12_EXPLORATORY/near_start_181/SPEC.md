# W181.5: the board priced again near the start (spec)

Written 2026-12-25, before any code. Challenger only: every row stays NO_BET, Kelly 0, no order path, nothing installed.

## Expert sheet

**Who I am for this:** the person who runs live operations for a trading desk on small machines.

**What that person would reject:** a second copy of the pricing path; a job that starts when the machine is full; a late price that ignores the
news it was run for; a missing run that nobody notices; a memory figure from a Mac quoted as the server's.

**Methods.**
- M9 (1 GB server): a parent that imports only the standard library; each heavy step its own process under `run_board_engines.run_step`
  (lock, `MemoryMax`, peak printed); one game's draws at a time; price rows of the slate only, never a whole day file.
- M12 (one row end to end): the replay runs schedule, quote pass, challenger, ledger row, state file, and then with a draws file missing and
  the machine full. A band is marked done only after its rows are written, so a failed firing is tried again.
- M3 (what changes near the start): the row carries the draws' age, the news since they were made, and the move with its time span and
  spread. The move uses an earlier quote than the one the row is priced on.
- Toolbox: `io_jsonl` for any line file; start times from the draws' own `tip_utc` stamp (the sport's schedule), never expiration minus 3h.

**Failure modes checked, and how.**
1. Two heavy jobs at once: same lock as the board run (`/tmp/board_engines.lock`), gate 280 MB before any child.
2. `big_lock` waiter times out and runs anyway (W175.3): the gate is checked again before each step.
3. A stale price shown as fresh: `news` is `NONE_SINCE_DRAWS` only when a news file was read and held nothing newer; otherwise
   `STALE_NEWS` or `NEWS_UNKNOWN`.
4. A second pricing path: the runner calls `archive_market_prices.py`, `run_board_challenger.py` and `run_nba_late_reprice.py --reprice`.
5. The morning price lost on a busy day: one small file per game, never a ledger tail.
6. A live job changed by merging: every change to a file the 07:05Z / 14:30Z runs read is behind a flag or switch, default off, with a test
   that off gives identical output.
7. (Found from the week table, after the first code.) The shared lock costs the morning run: its lines use `flock -n`, so a near-start run
   still going at 07:05Z or 14:30Z would skip it silently. No near-start run starts in the 15 minutes before either, and no new game
   starts after 8 minutes of a run.

## Design

1. **Light look** (`scripts/run_board_near_start.py`, standard library). Reads each saved draws file's `__meta__` entry (zip + UTF-32 text,
   no numpy) for `tip_utc` and `as_of`, and the game's state file. Due: T2 from 420 to 240 minutes before the start, T3 from 45 to 15, and no
   row yet in that band. Nothing due: exit, nothing else loaded.
2. **One quote pass per sport** into a scratch folder. The same file feeds the anchor (`--quote-root`) and the row prices (`--markets`), so
   the board is listed once and the challenger never loads a whole day of all sports.
3. **One game at a time** through the existing challenger, on a folder that links only that game's draws.
4. **News** since the draws: NBA through the existing late re-price (it re-simulates when the report or lineup moved); NFL inactives and NHL
   goalie rows newer than the draws mark `STALE_NEWS`.
5. **State file** `exp_output/BOARD_NEAR/<sport>/<event>.json`: bands written, latest quotes with time and spread. The morning run writes
   the same file (the first quote kept, so every look can say the move since the morning) when `PM_BOARD_GAME_QUOTES=on` (default off), which gives T2 a move since the morning.
6. **Memory short** (under 280 MB free): write one log line naming the gate and the games, write the reason on each, and exit; nothing is started.

## Bars (from the block)

Every game in the replay gets a T2 row and a T3 row or a written reason; peak under 200 MB in all; nothing left behind on failure; identical
rows from the shared path; challenger under 100 MB if it can be made so, else kept and the light look limited to one sport at a time.

## One week of starts (2026-12-28 to 2027-01-03, UTC)

From `week_of_starts.py` (start times only). Each window runs from the first game's first due minute to the last game's last.

| day (ET) | sport | games | starts UTC | T2 due UTC | T3 due UTC |
|---|---|---|---|---|---|
| 2026-12-28 | NBA | 4 | 00:30-03:30 | 17:30-23:30 | 23:45-03:15 |
| 2026-12-28 | NFL | 1 | 01:15-01:15 | 18:15-21:15 | 00:30-01:00 |
| 2026-12-28 | NHL | 7 | 19:00-02:30 | 12:00-22:30 | 18:15-02:15 |
| 2026-12-29 | NBA | 9 | 00:00-03:30 | 17:00-23:30 | 23:15-03:15 |
| 2026-12-29 | NHL | 11 | 00:00-03:00 | 17:00-23:00 | 23:15-02:45 |
| 2026-12-30 | NBA | 6 | 00:00-03:00 | 17:00-23:00 | 23:15-02:45 |
| 2026-12-30 | NHL | 5 | 21:00-03:00 | 14:00-23:00 | 20:15-02:45 |
| 2026-12-31 | NBA | 9 | 18:00-02:00 | 11:00-22:00 | 17:15-01:45 |
| 2026-12-31 | NFL | 1 | 01:15-01:15 | 18:15-21:15 | 00:30-01:00 |
| 2026-12-31 | NHL | 8 | 19:00-02:00 | 12:00-22:00 | 18:15-01:45 |
| 2027-01-01 | NBA | 6 | 22:00-02:30 | 15:00-22:30 | 21:15-02:15 |
| 2027-01-01 | NHL | 5 | 19:00-23:00 | 12:00-19:00 | 18:15-22:45 |
| 2027-01-02 | NBA | 10 | 18:00-03:00 | 11:00-23:00 | 17:15-02:45 |
| 2027-01-02 | NHL | 14 | 18:00-03:00 | 11:00-23:00 | 17:15-02:45 |
| 2027-01-03 | NBA | 8 | 22:00-01:00 | 15:00-21:00 | 21:15-00:45 |
| 2027-01-03 | NFL | 14 | 18:00-01:20 | 11:00-21:20 | 17:15-01:05 |
| 2027-01-03 | NHL | 5 | 20:00-01:00 | 13:00-21:00 | 19:15-00:45 |

**What else runs then** (`deploy/cron.conf` and the NBA engine lines): price archive passes every few minutes 17Z-05Z; the MLB, NFL-pregame
and NBA pregame shadow runners every 10 minutes; NHL shadow every 10 minutes 17Z-02Z; in-play shadows every 1-2 minutes; the live NBA engine
every 10 minutes 16Z-04Z (the largest, about 520 MB at peak as last recorded). So the windows above fall in the box's busiest hours, and
the 280 MB gate, not the schedule, is what decides whether a look runs.
