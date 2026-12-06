# W149.4 — ARITH on API-Sports: what was built, the numbers, the flip

**Last reviewed:** 2026-12-06 (W149.4). Purpose: BREADTH (B1H, +4 NFL ARITH cells when the window flips). Built to EXP-NFLINPLAY-003 (sha256 `91bb8293…`, e2c8b12).
Nothing here is switched on: no cron, registry, env or pre-registration was changed. Shadow only: no order, stake, fill, kelly.

## 1. What the switch does (`PM_NFL_INPLAY_ARITH_SOURCE`, default OFF)
- Read only on the API-Sports path (`PM_NFL_INPLAY_SOURCE=apisports`), only the exact value `apisports` turns it on. On the ESPN path it does nothing.
- ON: one `live=all` call per poll now also writes the four `T4NFL-ARITH` files for **Q1-Q4**: the pricer with `possession=""`, `yards_to_endzone=None`, `down=0`;
  `source=apisports`, `mode=arith_no_drive` (team total keeps its declared `team_total_ext_unvalidated_no_drive`), `experiment=EXP-NFLINPLAY-003`, `quarter`, `q4_overlaps_t5`.
- Seconds left = (4 - quarter) x 900 + the quarter's remaining seconds, under the declared `PM_NFL_INPLAY_TIMER` unit. **Timer undeclared: no price** (counted `clock_unverified`; the capture still logs the raw timer).
- Halftime and overtime: no row, counted (`halftime_abstain`, `overtime_abstain` in the pass log). Q4 ARITH rows carry the same state and price as that poll's T5 rows; they are tagged, to be reported apart and never counted as independent of T5.
- Cadence under the switch only: `poll_due(arith=True)` = one call per 6 min across [kickoff, kickoff + 4.25 h]. OFF keeps today's 30 min / 6 min late-game cadence.
- No feed-lag gate (-003 has none; `scoreboard_update_utc` stays null). FLOW is not written on this path.
- **OFF is byte-identical:** `tests/fixtures/w149_4/golden_off/` was written by the BASE runner (commit bd5e52a) over a 166-tick synthetic day (Q1-Q4, HT, OT); the test re-runs the current code with the switch unset / empty / `espn` / `0` / `on` and compares every output file row for row and key for key (byte-identical on the Mac; in CI floats are compared to 1e-9 because the runner's libm differs in the last digit of a price; every non-float value exact).

## 2. Call budget with T5 and ARITH both on (one `live=all` call serves both, so calls depend on the schedule, never on the game count)
Cron ticks every 2 min; a 6-min gap is exactly every third tick. Window per game = kickoff to +4.25 h = 42.5 polls; windows that overlap share polls.

| Slate (UTC day 1 / day 2) | T5 only | T5 + ARITH | vs soft 80 | vs hard 90 | vs football's 100 |
|---|---|---|---|---|---|
| 13-game Sunday: 8 at 13:00 ET, 1 at 16:05, 3 at 16:25, SNF 20:20 | 29 / 27 | **60 / 56** | 20 / 24 spare | 30 / 34 spare | 40 / 44 spare |
| Real 11-29 slate (10 games) | 29 / 27 | 60 / 56 (matches -003's 60 / 56) | same | same | same |

Arithmetic for the 13-game Sunday: games 13:00 ET = 18:00Z through 20:20 ET SNF = 01:20Z, windows overlap end to end, so polling runs 18:00Z to 05:35Z = 695 min.
Day 1 = 18:00Z-24:00Z = 360 min / 6 = 60 calls. Day 2 = 00:00Z-05:35Z = 335 min / 6 = 55.8 -> 56. Adding ARITH costs +31 / +29 calls; T5 does not stack.
The code's routine stop is the **soft 80** (`spend(routine=True)`); the 90 hard stop is reached only by a non-routine call (`/status`). Every attempt counts, including a retry of a 5xx or a rate-limit wait: the spare calls are the retry margin.
**Where it breaks:** a slate whose windows cover more than 8 h inside one UTC day. With an extra 9:30 ET game (14:30Z) the same Sunday simulates to **95** calls on day 1 (> 80): the budget would refuse later polls and log BLIND, which is T5's Q4 polls for the late games. No such game is scheduled in December; it is a 2027 September-November check, and the fix (drop ARITH polls once the day passes some count) is **not** built because -003 pre-registers 6 minutes.

## 3. Dry run (offline, Mac; `scripts/nfl_t5_dryrun.py replay --arith`; synthetic scoreboard from nflverse play-by-play for Sun 11-29, 10 games, mock Kalshi books 0.40/0.44)
| Run | Calls (day 1 + day 2) | ARITH rows ML / spread / total / team total | by quarter Q1 / Q2 / Q3 / Q4 | T5 rows | Peak RSS |
|---|---|---|---|---|---|
| ON, 2.95 s wall per game second | 116 (60 + 56) | 628 / 7,850 / 5,966 / 7,536 = **21,980** | 5,390 / 4,970 / 6,930 / 4,690 | 4,690 | 61.7 MB |
| ON, 3.2 | 116 (60 + 56) | 688 / 8,600 / 6,536 / 8,256 = **24,080** | 5,600 / 5,600 / 7,420 / 5,460 | 5,460 | 62.6 MB |
| OFF, 2.95 (control) | 56 | 0 | - | 5,040 | 58.3 MB |
- OFF reproduces W148.5's 56 calls / 5,040 T5 rows / 58 MB, so the harness is the same. `nfl_t5_dryrun.py budget` re-run: T5 only 29 / 27, switch ON 60 / 56 = -003's 60 / 56 with no deviation.
- **Rows are an upper bound** (every strike of the 12-06 market shape two-sided all game; real books drop far strikes, and Q1-Q3 ARITH is the larger part). Disk: ~36-42 MB per Sunday at that bound (vs ~9 MB for T5 alone); the box's disk room is Wave 118's item.
- ON's T5 count (4,690) is below OFF's (5,040) only because the 6-minute polls land on a different phase of the game; T5's per-poll rows are byte-identical with and without the switch (tested on a single Q4 poll).
- One ON pass writes up to 910 rows and makes 4 Kalshi market reads per live game (0.25 s sleep each, ~40 reads with 10 games): seconds, not measured on the box. `flock -n` stops overlap with the next tick.

## 4. The flip (the window's action; commented, none applied)
```
# The env lives IN the crontab command (deploy/cron.nfl_inplay and RUNTIME_REGISTRY key "cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py" `command`; mirrors must match).
#   today:                        PM_NFL_INPLAY=1 BOT_ENV=paper ...
#   T5 stage 1 (W148.5, unchanged): PM_NFL_INPLAY=1 PM_NFL_INPLAY_SOURCE=apisports BOT_ENV=paper ...
#   T5 stage 2 (price):             + PM_NFL_INPLAY_TIMER=<remaining|elapsed>   (after reading apisports_capture.jsonl)
#   ARITH (this block):             + PM_NFL_INPLAY_ARITH_SOURCE=apisports
#   all on: PM_NFL_INPLAY=1 PM_NFL_INPLAY_SOURCE=apisports PM_NFL_INPLAY_TIMER=<remaining|elapsed> PM_NFL_INPLAY_ARITH_SOURCE=apisports BOT_ENV=paper ...
# Promote line: NONE for ARITH. The four T4NFL-ARITH cells are already SHADOW (market_type_registry.py ~1114, superseding_reference EXP-NFLINPLAY-001);
# status does not change, so claude_md_now.py's SHADOW pin does not move. B1H counts them when their files are fresh. T5's promote line is W148.5's, still commented.
```
**Install-class or window flip? Install-class.** The switch is an env value and the box reads env from the crontab line, not from a file, so setting it is a crontab change.
`scripts/nfl_inplay_install.py install` answers "ALREADY INSTALLED: nothing changed" when the block exists, so re-running the named task does **not** apply it:
the window needs a task that rewrites the block (a new or amended `_install` entry in the `box_tasks.py` allowlist), run only with **Earl's yes to that task by name**, as -003 says ("install-class, like 002 stage 2"). T5 stage 1/2 needs the same edit; do all three in one.
Setting ARITH at stage 1 (before the timer is declared) is allowed: no price is made, but polls run every 6 min from kickoff, so the captures that settle the timer's unit come in Q1-Q3 as well as Q4.

## 5. Not verified
- No live capture exists: the timer's unit and API-Sports' lag are unread. The replay's timer is whole minutes REMAINING and it declares `remaining`, so the decode is circular.
- RSS is the Mac's (Python 3.9), not the box's. The box's MemAvailable minimum on 17-21Z was 35-256 MB (W148.5) and ARITH polls now run from kickoff through that whole window (T5 alone only in Q4), so a measured RSS on the box is the open risk, not a Mac number.
- Real Q4/Q1 book depth; the box's schedule fetch; the systemd/cron timer unit itself (nothing here touches it).

## 6. For the window
1. **-003 says "Q1-Q4" under What is tested and "Q1-Q3" under Build.** Built: Q1-Q4 rows with Q4 tagged (`quarter`, `q4_overlaps_t5`), which satisfies both readings; a scorer that wants Q1-Q3 filters on `quarter`.
2. **-003 names `mode=arith_no_drive` for all rows; the team-total market keeps `team_total_ext_unvalidated_no_drive`** (as in T5/002 and the W130.1 addendum). Say if -003 meant one mode.
3. **The ARITH files are shared with 001's ESPN-era rows** (`nfl_moneyline_T4NFL-ARITH.jsonl` etc.). -003 forbids pooling: any scorer must filter `source == "apisports"`. None exists yet.
4. The 80-call day limit fails on a long-spanning slate (section 2).
