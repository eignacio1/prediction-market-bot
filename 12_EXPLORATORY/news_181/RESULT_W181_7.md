# W181.7 — the news, from announced to priced

**First line: the lead number (0 of 5 NBA games, 0 of 11 NHL games with injury news on 12-25) was not re-read from the server.** It agrees with
the repository: Muse has never delivered an `nba:injuries` or `nhl:injuries` file. The table is in `CHAIN.md`.

## What was found
1. **The server's hockey price does not read today's goalies.** The server's `.env` names the old Muse folder, which now resolves to the frozen
   test folder of H-DEPTH-NHL-1 (newest goalie file 12-08). Found from the code and the last recorded `.env` value, not read on the box.
2. **The shared basketball lineup reader read 0 games** from today's 59-row file (GG-2176). Fixed here; it now reads 4 of 4.
3. **Basketball lineups reach only the late reprice.** The board engines do not have the `nba:lineups` family switched on.
4. **More frequent schedules do not work.** GitHub starts our 10 and 15 minute schedules 2 to 6 times a day.
5. **NFL inactives land after kickoff more often than not** (12-20: 1 of 11 games had them in time) and the switch that uses them is off.

## What was built (nothing live moves on merge)
| Built | State |
|---|---|
| Copy job that keeps looking every 10 minutes and starts its own successor (`muse_live_refresh.yml`) | **OFF**: commented schedule, 4 marked lines. Never run on GitHub |
| `PM_NHL_SCRATCHES` reader from the free NHL API | **OFF**, no runner |
| News alarm per sport and game day (`muse_freshness.py`): RED when a game day has no news 2 h before the first start | in the governance scan on merge; alarm only |
| GG-2176 reader fix (`nba_engine/availability.py`) | live on merge for one path that is off (`PM_NBA_AVAILABILITY`); the two paths in use already translate the names |

The alarm on 12-25: NBA **RED** (nothing new before the 17:00Z start; due 15:00Z), NFL inactives on 1 of 3 games, NHL no games. An empty
folder goes RED (test).

**Hockey scratches, ten finished games (12-22):** 55 rows, lists on both sides in all 10. Of 59 recent regulars who did not play, 34 (58%) were
on the list; the rest were injured reserve, sent down or traded. The API gives no publication time. The window times it on 12-26:
`python3 -m prediction_market_bot.nhl_engine.who_plays_nhl 2026-12-26`.

**Football with the switch on:** 12-20 matched 66, unmatched 43; 12-24 9 and 2; 12-25 7 and 0. Nothing reads the practice report.

## Minutes from announced to priced
The announcement time is not recorded by any source, so this is from Muse's read to the price.

| Sport | Today | With the copy job on (expected, not measured) |
|---|---|---|
| NBA lineups | 12-23: 4.3 h to the repo. 12-25: by hand, after the first game | about 16 min to the server, 31 min to a late reprice |
| NHL goalies | never (wrong folder) | never until the folder is fixed |
| NFL inactives | never (switch off) | about 16 min to the server; never to a price while the switch is off |

**Feeds that reach a price:** before 1 (NBA lineups, late reprice). After merge 1. Nothing was switched on.

## For the window
1. Fix the hockey goalie folder: the board source should read `vendored_dir("nhl", kind="goalies")`. Do not move `NHL_MUSE_DIR`; the frozen
   test reads it. (`box_sources.py` is not this block's file.)
2. Turn on the copy job: the 4 "POLLER ON" lines, then watch the first day. Not tested: the run starting its successor with the repository
   token, and whether GitHub objects to a job that holds a runner all day.
3. Add `nba:lineups` to the board engines' families. Then, with approval, `PM_NFL_AVAILABILITY`.
4. Proposed health line, **PAUSED**: hourly, `python3 scripts/muse_freshness.py`, report only lines starting `RED`. No install made.
5. `RUNTIME_REGISTRY.toml` line 1117 describes only the 36 h alarm; it needs the game-day alarm added (not this block's file).

## To ask Muse for (Earl sends)
1. NHL injuries, every game day, by 16:00Z (never delivered).
2. NHL goalies every game day (none since 12-22), with a second read about 1 h before the first game.
3. NBA lineups: a read 90 minutes before each start, not only the evening one.
4. NFL inactives: one file per kickoff window, 80 minutes before it.
5. Every row: the time the source published it, if the page shows one.

## The one choice for Earl
The NBA injury report has no source we are allowed to use on the server. Either (a) we treat the "out" rows in Muse's lineups (rotowire) as
the injury news and mark NBA prices "lineup source only, no official report", or (b) we leave NBA marked "no injury source". I recommend (a).

## Not verified
Server draws and server timing; the `.env` values today; the poller on GitHub; scratch publication time; the NBA and NHL replays stop at the
reader's time stamp, not at a price.
