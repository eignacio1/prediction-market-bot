# W181.5 result: the second and third look at the board (CHALLENGER ONLY)

**The block's lead number does not reproduce:** it says the challenge step is about 135 MB. The box read 136.5 to 137.1 MB on 12-24 and
**176.2 (NBA), 180.0 (NFL), 178.1 MB (NHL) on 12-25**.

**Verdict:** the runner is built and replays clean on NBA. Nothing is installed and nothing running changes on merge. The challenger was
**not** made smaller than 100 MB, so it is kept and the runner prices one sport, one game at a time. One path does not fit the 200 MB bar:
NBA with a changed report, which re-simulates.

## What it does
`scripts/run_board_near_start.py`, every 10 minutes: a standard-library check asks whether a game is in T2 (420 to 240 minutes before the
start) or T3 (45 to 15) with no row. If so: one quote pass for that sport, then the existing `run_board_challenger.py` on the saved draws,
one game at a time. Each row gets `near`: band, minutes to start, age of the draws, what changed in the news, the move since the last look
and since the first quote kept. Rules in `SPEC.md`.

## Replay: 12-23, 15 NBA games, 16:00Z to 04:30Z
Real archived prices (171,070 rows), real start times, real runner, challenger and anchor. **Synthetic draws** and an archive-served quote
pass. Thrown in: a full machine 23:10-23:50Z and one game's draws file missing through its T3 window.

76 firings, 8,039 rows, 0 errors, nothing left in the temp folder. Every game has a T2 row and a T3 row or a written reason.

| Game | Start | T2 | T3 |
|---|---|---|---|
| CHAORL, CLEWAS, DETATL | 00:00Z | 102 rows each | none: `no_memory_room` |
| CHIMIA, HOUPHI, PORBOS, SASBKN, UTANYK | 00:30Z | 315-360 | 351-370 |
| MINMIL, OKCNOP, TORMEM | 01:00Z | 278-310 | 314-356 |
| INDPHX, DALSAC, DENLAL | 02:00-03:00Z | 261-367 | 316-429 |
| GSWLAC | 03:30Z | 320 | none: `draws_missing` |

| Cell (KXNBASTL is not registered) | T2 rows / games / with a move | T3 rows / games / with a move |
|---|---|---|
| NBA game total | 435 / 15 / 435 | 319 / 11 / 319 |
| NBA moneyline | 30 / 15 / 30 | 22 / 11 / 22 |
| NBA spread | 495 / 15 / 495 | 363 / 11 / 363 |
| NBA team total | 570 / 15 / 570 | 418 / 11 / 418 |
| NBA assists | 425 / 12 / 150 | 464 / 11 / 380 |
| NBA points | 493 / 12 / 174 | 519 / 11 / 438 |
| NBA PRA | 350 / 12 / 119 | 395 / 11 / 311 |
| NBA rebounds | 542 / 12 / 186 | 571 / 11 / 487 |
| NBA threes | 539 / 12 / 241 | 587 / 11 / 469 |
| KXNBASTL | 250 / 12 / 0 | 252 / 11 / 221 |

A row with no earlier quote carries no move (many player ladders were not listed at 14:40Z). Every row reads `NEWS_UNKNOWN`: the replay had
no news feed. Time per firing that priced something, on the Mac: median 52 s, longest 173 s (a challenge step 12 to 45 s, a quote read from
the archive 2 s, so the live Kalshi pass will be slower than shown).

## Memory by step (one step at a time)
| Step | Peak | Where measured |
|---|---|---|
| Runner itself (every firing) | 18 MB | Mac |
| Quote pass | 42 MB | box, 12-24 |
| Challenger, one game, its own quotes | **145 MB** | Mac, one real slate, synthetic player arrays |
| Same game reading the whole day's quote file | 211 MB | Mac |
| Challenger, whole sport, as the morning runs it | 137 (12-24), 176-180 MB (12-25) | box |
| NBA late reprice (a re-simulation) | 232-252 MB expected | box `produce` steps, 12-25; the reprice itself was not measured |

- Runner plus challenger is about 163 MB on the Mac: under the 200 MB bar.
- **Where the memory goes:** about 54 MB is imports, and reading a whole day's quotes adds about 100 MB. Loading only one game's quotes takes
  117.6 MB of quote file down to 4.3 MB and 211 MB down to 145. Rows were byte-identical both ways (376 rows, 102 anchored). The 100 MB
  target was not reached.
- The same one-game quote filter would shrink the morning challenger. It was not applied there.
- **The NBA news path misses the bar.** It starts only with 280 MB free and would leave as little as 28. Window's call whether it needs a
  higher gate of its own.

## When memory is short
No step starts under 280 MB free. The games get `no_memory_room` in their state file and the log; the next firing inside the window tries
again. A band that closes with no row keeps its reason. No run starts in the 15 minutes before a morning run, and no new game after 8
minutes, because the shared lock would otherwise skip the morning run silently.

## Schedule line (proposed, PAUSED in the registry, not installed)
`deploy/cron.board_near_start`:
```
9-59/10 * * * * ( flock -n 9 || exit 0; cd /opt/prediction-market-bot && export $(grep -v '^#' .env | xargs) && BOT_ENV=paper PM_NBA_WHO_PLAYS=on PYTHONPATH=/opt/prediction-market-bot/src:/opt/prediction-market-bot nice -n 10 /opt/prediction-market-bot/venv/bin/python scripts/run_board_near_start.py >> logs/board_near_start.log 2>&1 ) 9>/tmp/board_engines.lock
```
Install: box task `board_near_start_install` (with `_readback` and `_uninstall`), **not run; needs approval by name**. It refuses unless every
minute of the last 24 hours had 280 MB or more. The box had a 185 MB low on 12-23, so it may well refuse; the last 24 hours were not read.

## Cells reachable
| | T3 (17 cells) | T2 for evening NBA / NHL starts |
|---|---|---|
| Today, and after merge | none | none |
| After install | NBA cells shown above; NFL and NHL use the same code, **not replayed** | same |

## Window's calls
1. The install.
2. `PM_BOARD_GAME_QUOTES=on` on the morning lines (new switch, default OFF, off is the same steps and no new files). Without it a T2 row has
   no move since the morning, and T3's earliest quote is T2's.
3. The gate for the NBA reprice.

## Not verified
- Nothing ran on the box. Box memory of the runner and of a one-game challenge.
- A live Kalshi quote pass (0 of the 60 allowed calls used).
- NFL and NHL end to end; the late reprice as a real child process.
- Whether the box's news feeds are on; with them off NFL and NHL rows read `NEWS_UNKNOWN`, never "none".

## Main moved while this was built (merged 12-25)
- The NBA late re-price lines are installed (19:30Z) and read Muse's lineups. The near-start run gives its re-price call the same two keys.
- Three football switches are now on in the morning run (operator 11:13 PT). The near-start run shares that environment. Box dry run for them:
  240 MB of 300. The NFL near-start peak is not measured.
