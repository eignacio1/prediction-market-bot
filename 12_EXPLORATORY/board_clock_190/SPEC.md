# W190.3: time budgets by horizon (SPEC, written before code)

## Expert sheet
Discipline: latency budgeting for a decision system (anytime algorithms, tail percentiles, staleness limits).
Terms: end-to-end latency, stage, p50 / p90, budget, deadline, staleness limit, precomputed lookup, job cadence.
Method: time each of five parts apart (p50 and p90 by sport and kind); budget from the horizon less the chain; age limit per sport, market, hours to start from our quote archive (age.py's measure). Depth = quality against compute time (Russell & Zilberstein, https://aima.eecs.berkeley.edu/~russell/papers/aij-anytime.pdf).
Rejected: one average and one age limit for all. An average hides the slow tenth that decides; one limit is wrong for most markets.
Evidence standard: each compute time measured twice on a real saved game, the two within a fifth; a stamp-based time states its n and days; no stamp = "not measured".
Reference class: our age.py limits and pilot.py timings; desk practice of per-hop percentiles.
Likely failures: (1) a job's rhythm mistaken for compute time; (2) a stamp that marks our fetch read as the event's time; (3) a Mac figure read as the box's.
Data: have play wall clock (NFL), report slot + capture (NBA news), Muse publish + snapshot times, order submit times; lack an NHL event time and any live-money fill time. No outcome is read.
Toolbox: M9 (measured time, box key), M12 (alert when missing), M10 (pinned inputs, tests that fail), M3 (not used: no markout is read).

## The five parts
| Part | From -> to | Stamp we log |
|---|---|---|
| 1 happens | event in the world | NFL in-play `play_wallclock_utc`; Muse `confirmed_at_utc` / `announced_at_utc`; NBA report `slot_et`; NHL in-play: none |
| 2 reaches us | 1 -> our file | NFL `state_fetched_at_utc`; Muse `snapshot_at_utc`; NBA `captured_utc`; NHL in-play: fetch only |
| 3 game made again | news in file -> new saved game | timed by running it on a saved game |
| 4 tree answers | saved game -> a string per line | timed (game loaded, and first row) |
| 5 order placeable | string -> order accepted | arm-order logs, rows before 12-17 only (demo seal) |

Parts 3 to 5 cannot start before the job that runs them: its cron rhythm is added as waiting time (worst case = the full gap).

## Rules the stage follows
- A band is served only if parts 2 to 5 at p90, plus the job's gap, fit inside the band's shortest time to act. Otherwise "cannot be served today", naming the longest part.
- The oldest fact accepted follows the string's horizon; news about that game (190.2's fact in `ctx`) ends it at once.
- Depth steps down (make again -> saved game -> prepared table -> refuse) when the budget is short, and the string says so.
- Every number in `clock.py` carries its source file and date.
