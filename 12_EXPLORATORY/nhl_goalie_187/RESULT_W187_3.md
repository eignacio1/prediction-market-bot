# W187.3: news on time, and hockey priced again once its goalie is named

**Last reviewed:** 2026-12-30. Challenger only. No order, no server, no install, $0. No new raw data.
**Verdict: built and passes the replay bar; nothing is on.** The poller is off (the window turns it on), the hockey pass is not installed
(needs approval by name), so under COMMON_RULES 6 this block is **not finished**: no decision the server takes has changed yet.

## 1. News on time (`ON_TIME.md`)
A game counts when its file was on the server 20 minutes before its start. 12-19 to 12-29.

| sport | today | with the poller (slowest case) | ceiling at Muse's write |
|---|---|---|---|
| NHL goalies | 2 of 70 (3%) | 62 of 70 (89%) | 62 of 70 |
| NBA lineups | 4 of 80 (5%) | 56 of 80 (70%) | 66 of 80 |

The copy is the whole delay for hockey. For the NBA, 14 games start before Muse has written the file.

## 2. The poller (`.github/workflows/muse_live_refresh.yml`, OFF)
- **Turn on:** `python3 12_EXPLORATORY/nhl_goalie_187/poller_on.py`, then commit. It flips the four marked lines together and refuses a second run.
- **Cost:** one runner all day, about 4.4 chained runs and 2 revivals a day, about 720 API calls a day plus a schedule read at each look. Public repo, no charge.
- **Cannot pile up or loop:** one concurrency group, a time-bounded loop, one dispatch after it. It commits only when a `.jsonl` changed or the heartbeat is 12 h old, never empty.
- **If it dies:** two daily crons revive the chain.
- **One alarm:** `run_nhl_late_reprice.py --alarm` turns the run red when a game has started with no goalie (NHL) or lineup (NBA) row from that day.
- **A status-only goalie file** (the new source's shape) was refused and turned the workflow red on 12-30. It is accepted only with `PM_MUSE_STATUS_ROWS` on. Both source names are accepted.

## 3. Hockey's pass (`scripts/run_nhl_late_reprice.py`)
Only games not started, only when a goalie was just named or changed, same seed and same saved inputs, one game in memory, at most one pass per change.
Not named: the game is reported `not_named` and nothing is overwritten. If the draws are saved but the rows fail, the next pass writes the rows only.
The NBA pass is not edited.

## 4. Two evenings replayed (`EVENING_2026-12-19.md`, `EVENING_2026-12-28.md`)
The block named 12-19; 12-28 was added because its real file landed the next day, the normal case. Mac, not the server.

| evening | file as it really landed | with the poller | pass | peak | lines moved | player prices moved |
|---|---|---|---|---|---|---|
| 12-19 | 0 of 9 | 6 of 6 that could be caught (3 had started) | 13.4 s | 149.2 MB | 26 of 144, mean 1.04c, max 2.56c | 211 of 1,024, mean 0.34c, max 1.31c |
| 12-28 | 0 of 7 | 7 of 7 | 19.4 s | 151.4 MB | 65 of 112, mean 2.22c, max 7.11c | 539 of 802, mean 0.73c, max 3.39c |

**Choices re-run on the same quotes:**

| evening | rows with an engine price | moved | arm | model side | fade side | tree route | gap bin or route |
|---|---|---|---|---|---|---|---|
| 12-19 | 917 | 206 | 0 | 4 | 0 | 0 | 5 |
| 12-28 | 743 | 533 | 0 | 18 | 0 | 0 | 33 |

**One real game:** Minnesota at Vegas, 12-28. Goalies Carter Hart and Filip Gustavsson, neither the assumed man. Home win .578 to .507, total 6.227 to 6.256, priced at 18:21Z for a 19:00Z start.

**Bar:** every game with a goalie named 20 minutes before its start was re-priced, once; a pass takes under 20 s here (155 s on one run with the Mac heavily loaded); peak under 220 MB; saved inputs give the same draws byte for byte (16 of 16). The NBA pass and its cron lines are unchanged.

## 5. What the right goalie is worth (`goalie_worth.py`, 2022-23 to 2025-26, 5,248 games)
Each season with weights from the other three. Assumed = the team's previous starter. Reported, not a gate.
- A side's goalie value differs from the assumed one 55% to 59% of the time.
- Winner prices move 1.4c to 2.5c on average, up to about 13c.
- Log loss, started minus assumed (negative is better): winner +0.00065 [-0.00059, +0.00187], totals -0.00040 [-0.00094, +0.00013]. **Neither is clear**, as in 182.4: a better value for a goalie is the next test.
- A starter starts the team's next game 43% to 47% of the time: 50% to 54% rested, 5% to 11% on a back-to-back.

## 6. Ready, not installed
`deploy/cron.nhl_late_reprice` (15Z to 03Z, minutes 6, 21, 36, 51, waits for the board lock), box keys `nhl_late_reprice_install`,
`_readback`, `_uninstall`, two paused registry rows, the asset row. Before an install the 07:05Z and 14:30Z board runs need `PM_NHL_LATE_REPRICE=on` in `.env`, or there are no saved inputs.

## Not verified
- Who actually started on 12-19 and 12-28: this Mac's store holds those games as not yet played.
- The new goalie source: no live file has been seen.
- Nothing ran on the server. Memory and seconds are Mac figures.
- How fast GitHub's chained runs really are; the poller has never run.
- A data-only commit reaches the server within 5 minutes only while no code commit is waiting on the deploy gate.

## Seen and not fixed
- `decision_trees/filters/nhl_depth.py` reads only confirmed goalies, while the engine also uses expected ones.
- The news check in `muse_freshness` pools hockey's file kinds.
- The second-price pass of the board switches is not re-priced here.
- Edited outside the owned list: `archive_intake/snapshots.py` (the status column, behind its switch) and one line of `tests/test_box_tasks.py`.
