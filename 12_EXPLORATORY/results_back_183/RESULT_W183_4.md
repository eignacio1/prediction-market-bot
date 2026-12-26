# W183.4: what settled results teach the shared layers

**Not finished.** Rows are settled. The return path is built. No lesson from a real row exists yet, so no cell's estimate has moved. The job needs a merged main and one box run (`results_back_run`).

## Rows (box, 2026-12-26 08:27Z, counts read 08:30Z)
| | rows |
|---|---|
| logged | 9,726 |
| settled by this run | 4,787 |
| sealed (spread and puck line, H-POOLED-1) | 2,616 |
| left, game not started | 2,323 |
| left, started and unsettled | 0 |

By sport, settled / left / sealed: NBA 3,623 / 1,070 / 1,786; NFL 1,164 / 186 / 544; NHL 0 / 1,067 / 286. NHL has no settled row: none of its logged games had started.
Before the run: 7,653 logged, 0 settled (06:26Z read). The ledger grew in between. 2,533 calls, no cap hit.

## Truth check
50 full-game NHL total and moneyline contracts, 12-14 to 12-25, Kalshi's public settlement against api-web.nhle.com finals: **0 of 50 differ** (70 finals loaded). These are public markets, not our rows (we have no settled NHL row). NBA was not checked; the job checks NBA and NHL rows against box finals and refuses a sport above 2% differing. NFL has no score source on the box and is reported unchecked.

## Built
- `attribution.py`: the first pre-start row per ticker and price version; link ladder information, game, price, unexplained; choice and fill "not read" where no field shows them; old-map `dual` arms never read.
- Lessons: `price_error` and `ll_vs_mid` (game), `did_not_play` and `late_move` (information), clustered by game, floored error, shrunk to the level above. Test cell: `attribution.correct`.
- `evidence/weekly.py`: each look also appends count lessons to `<out_dir>/lessons.jsonl` and says what changed since the last look. No net.
- Job `scripts/results_back.py` (daily 11:20Z once installed): settle, split, write, `ALARM` and exit 1 if it wrote no lesson. Installer prepared, **not run**.

## Not there
- The two committed files `decision_trees/lessons/{game,information}.jsonl`: the box run prints the rows, `lessons_from_results.py --from-result <result.md>` writes them.
- Largest link by sport, last week's slate by link, which cells move and by how much: all printed by that run.
- Ten lessons with errors: shown only on made-up rows.
- Box memory: not measured (76 MB peak on a Mac, 8,000 made-up rows; cap 250 MB; the run prints `peak_mb`).

## To run, after merge
1. `results_back_run` (outside 16Z-04Z, not at 07:05Z or 14:30Z), then commit the two lessons files from its result.
2. `results_back_install`: needs Earl's approval by name, after step 1 shows the memory.
