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
   the same file when `PM_BOARD_GAME_QUOTES=on` (default off), which gives T2 a move since the morning.
6. **Memory short** (under 280 MB free): write one log line with the free figure and exit; nothing is started.

## Bars (from the block)

Every game in the replay gets a T2 row and a T3 row or a written reason; peak under 200 MB in all; nothing left behind on failure; identical
rows from the shared path; challenger under 100 MB if it can be made so, else kept and the light look limited to one sport per firing.
