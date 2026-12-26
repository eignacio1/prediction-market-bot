# W182.6 — room on the server for the board run (PLUMBING, RUNNING R1)

**First line, as the wave rules ask:** the lead numbers are the server's own dry-run files (290.5 / 250.0 / 205.4 / 195.6 MB). They do **not**
reproduce exactly on the Mac (same code: 298.5 hockey draws writing, 190.1 / 214.7 / 206.4 facts NBA / NFL / NHL). **Nothing here is measured on the
server.** The upgrades stay off until the window runs the three dry-run tasks.

## The switch

`PM_BOARD_LOW_MEM=on` (default OFF; OFF is byte-identical to the code on main). It does two things:

1. **`ARROW_DEFAULT_MEMORY_POOL=system`, set before pyarrow is imported** (`board_draws_produce.py`, `run_board_challenger.py`). pyarrow's default
   pool keeps memory it has freed; with the C allocator it comes back. An operator's own value of that variable is left alone.
2. **The facts step reads only the slate's quotes.** `slate_price_root()` streams the price-archive day files, keeps the rows of the slate's own
   tickers in a temporary folder, and anchoring reads that.

Draws were already built one game at a time, so no per-game loop was rewritten: what stayed in memory was the allocator's, not ours.
`read_games`, `filter_supply.py` and the near-start runner are unchanged.

## Memory, peak MB

| Step | Server today (limit) | Mac, switch OFF | Mac, switch ON | Bar |
|---|---|---|---|---|
| Hockey draws, players on, 11 games, writing | 290.5 dry (300) | 298.5 | **147.3** | ≤ 240 |
| Facts, NBA | 250.0 (200) | 161.1 | **101.6** | ≤ 160 |
| Facts, NHL | 195.6 (200) | 190.6 | **110.2** | ≤ 160 |
| Facts, NFL | 205.4 (200) | 181.8 | **139.1** | ≤ 160 |
| NBA draws, 8 games, writing | not run | 223.1 | 210.2 | none |
| NFL draws, 9 games, writing | not run | 258.2 | 211.1 | none |

The Mac is inside every bar. That is not the bar met: see "Not verified".

## Seconds (Mac), OFF → ON

| Step | OFF | ON |
|---|---|---|
| Hockey draws (players) | 387.0 | 375.4 |
| NBA draws | 24.6 | 21.6 |
| NFL draws | 574.4 | **704.0** (+130 s, one run each; the weather fetch is inside it and the cause was not separated) |
| Facts NBA / NHL / NFL | 25.1 / 60.9 / 165.8 | 19.3 / 66.7 / 156.8 |

Hockey's second run is not slower here, so the 15:00Z deadline is not at risk on this evidence. NFL's extra 130 s has to be read on the server.

## Identity (OFF against ON)

- **Facts rows:** byte-identical on NBA (16 rows), NHL (143) and NFL (2,415). OFF is also byte-identical to origin/main's code on all three.
- **Draws:** NBA 16 files identical (664 arrays). Hockey 11 files identical (1,377 arrays). NFL: every array identical; 7 of 9 files differ in one
  metadata field, the time the weather forecast was fetched (`inputs_stamp.weather`), which changes on every run.
- **Test:** `tests/test_w182_6_low_mem.py` (switch off / on / an operator's value kept; allocator is `system` before pyarrow loads; same quotes from
  the filtered folder; same rows OFF and ON; filtered read used only when ON). With the neighbouring board tests: 57 passed.

## Dry-run tasks for the window (new, not run)

`board_lowmem_nba_dry` · `board_lowmem_nfl_dry` · `board_lowmem_nhl_dry` (`scripts/box_tasks.py`). Each runs draws as a dry run, then facts with rows
to `/tmp`, under `MemoryMax=300M`, switch on, and prints two JSON lines with `peak_rss_mb` and `seconds`. No order, no ledger row. Run outside
16Z–04Z. Read: hockey's first line ≤ 240; each facts line ≤ 160. If they pass, hockey players and the facts can go on the same day with
`PM_BOARD_LOW_MEM=on` on the board jobs. The facts limit in `MEMORY_MAX_MB` was not raised.

## What else sits in memory (nothing switched off)

| Process | Seen | Needed all day? |
|---|---|---|
| `thin_market_depth_capture.py` | 141–154 MB in most hours of 12-23 / 12-24 | It is an hourly cron (`51 * * * *`), not a resident process; the sampler catches it each hour. It matters around games (depth cannot be backfilled). Worth asking whether it needs to run in hours with no game inside 48 h, and why it holds 150 MB. |
| `run_t4_mlb_live.py` | 46–114 MB on 12-24 06–09Z | **No.** Baseball is over and the registry says `paused` (approved 12-08 22:14 PT), but the `t4_mlb_stop` box task has no request and no result file. **File it** (GG-2193). |
| `web_dashboard.py` | 75–125 MB | Only when someone is looking; not checked whether anyone does. |
| `pregame_shadow` | 132–137 MB | Yes (live shadow logging); not examined. |

## Step 5 (Linux)

No container on this Mac (docker, podman, colima not found), so no Linux reading.

## Not verified

- **The server.** No Linux or box measurement. The allocator effect is the part most likely to differ: glibc is not the Mac's allocator.
- **NBA facts at slate size.** The Mac slate had 16 markets; the server's dry run had 942 rows. This is the weakest number in the table.
- **NFL anchoring.** No NFL game-line quotes in the Mac window (anchored 0, as in the server's dry run), so that path was not exercised for NFL.
- **The near-start runner** was not changed or measured.
- The `t4-mlb` process state comes from the memory samples; the box was not looked at.

## Method

M9 (one-gigabyte box): measure by phase, change where memory is held instead of raising the limit, keep the change behind an OFF switch with a
byte-identity test. Expert sheet: `SPEC.md`, committed before the code. Failure modes checked: rows or arrays changing with the switch; OFF drifting
from main; the variable set too late to take effect; a save that costs the deadline. Sources for the allocator:
[Arrow MemoryPool](https://arrow.apache.org/docs/python/generated/pyarrow.MemoryPool.html),
[pandas issue 59969](https://github.com/pandas-dev/pandas/issues/59969).

LIBRARY: M9 - pyarrow's default pool keeps freed memory; set ARROW_DEFAULT_MEMORY_POOL=system before the import, and filter day files to the slate.
