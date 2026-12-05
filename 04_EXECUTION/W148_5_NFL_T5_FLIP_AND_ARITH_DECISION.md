# W148.5 — NFL T5 flip lines, dry-run numbers, and the ARITH decision

**Last reviewed:** 2026-12-05 (W148.5). Purpose: BREADTH (B1H). Nothing here is switched on: no cron, registry, env or pre-registration was changed.

## 1. Per cell: count and cause (B1H 63 writing / 129, box 12-05 17:13Z)
| Cells | n | State | Cause | Counted in B1H |
|---|---|---|---|---|
| T4NFL-ARITH (ML, spread, total, team total) | 4 | box read: no rows | ESPN scoreboard 403s the box since 12-04 01:15Z (GG-2037); the pricer logs BLIND. **Also a map bug found here:** the NFL in-play writer files rows lower case (`nfl_moneyline_T4NFL-ARITH.jsonl`), the B1H map looked up upper case, which on the Linux box matches nothing. So "no rows" is **not verified**; ESPN-era rows (11-26 to 12-03) may exist and read "stale". Fixed in this PR; the box listing task confirms it. | no (either reading) |
| T4NFL-FLOW | 4 | identity copy | same price as ARITH, `mode=flow_identity` | never |
| T5 (last quarter, API-Sports) | 4 | NOT_IMPLEMENTED | code-ready, `PM_NFL_INPLAY_SOURCE` unset, `PM_NFL_INPLAY_TIMER` unset (EXP-NFLINPLAY-002) | not registered as logging yet |

Unmapped B1H families (this PR maps them **from the writers' code, not from the box**): NBA_SAME_GAME_COMBO (one file, all bands, row carries band;
T3 is the only logging cell), NFL_PLAYER_PASS_YDS (daily `snap_*.jsonl`; T1 = `slot == pre24h` rows, the only slot inside a registered band),
MLB_PLAYER_PROP_HITS (T1-T3 + T4M-PROJ: no cell ledger in the map; reported "out of season", not silent, while MLB has no game in the window).

## 2. T5 dry run (offline; `scripts/nfl_t5_dryrun.py`, tests `tests/test_w148_5_nfl_t5_dryrun.py`)
The real `run_pass_apisports` over a synthetic API-Sports scoreboard built from nflverse play-by-play, one cron tick (2 min) at a time, simulated clock.
Slates: Sunday 11-29 (**10 games**: 6 at 13:00 ET, 1 at 16:05, 2 at 16:25, 1 at 20:20; not 13) and Monday 11-30 (1 game). Two game-length assumptions
(wall time per game second 2.95 and 3.2, i.e. about 3h10 and 3h25 per game).

| Run | Calls | Per UTC day | T5 rows (ML / spread / total / team total) | Peak RSS |
|---|---|---|---|---|
| Sun 11-29, 2.95 | 56 | 29 + 27 | 5,040 (144 / 1,800 / 1,368 / 1,728) | 58 MB |
| Sun 11-29, 3.2 | 59 | 30 + 29 | 5,460 | 59 MB |
| Mon 11-30, 2.95 / 3.2 | 19 / 20 | 19 / 20 | 490 / 560 | 52 MB |

- Calls: **at most 30 of 100 per UTC day (59 over the slate), soft stop 80, hard 90.** The Sunday slate crosses 00:00Z, so the day counter is split.
  The block's "<= 56 on a 13-game Sunday" holds: the cadence is one `live=all` call per poll, so it does not grow with games (the real 12-06 board has 12 games on Sunday + 1 Monday; simulated 29 + 27).
- Rows: all four T5 cells write. **5,040 rows is an UPPER bound**: each game gets the market shape Kalshi's public API showed for the 12-06 slate pre-game (2 ML, 25 spread, 19 total, 24 two-sided team total), all quoted 0.40/0.44; real Q4 books drop far strikes.
- Memory: 58 MB peak for the whole replay on this Mac's Python 3.9 (6 MB bare interpreter, 34 MB after importing the runner). **Not the box's number.**
  The box's hourly MemAvailable minimum 17-21Z on 12-01..12-02 was 35-256 MB, so a ~60 MB process in the Sunday Q4 window (20:30-21:10Z) is not free: it needs the box listing / a measured RSS on the box. 12-06 first Q4 polls fall inside that red window.
- **Not verified (dry run cannot):** the timer's unit (synthetic timer = whole minutes REMAINING, and the replay declares `remaining`, so the decode is circular), API-Sports' lag and the real `live=all` body in play, the box's RSS, the real Q4 book depth.
- The replay made no fix necessary: T5 rows appeared with no code change in the pass.

## 3. The flip (window's action; all lines commented here, none applied)
Two env values, one registry line. Unit: `PM_NFL_INPLAY_TIMER` is `remaining` or `elapsed` (whole minutes or M:SS; **unit unverified until a live capture**, EXP-NFLINPLAY-002).
```
# deploy/cron.nfl_inplay AND RUNTIME_REGISTRY.toml key "cron|*/2 17-23,0-6 * * *|scripts/run_nfl_inplay_shadow.py" `command` (mirrors must match; the box crontab follows via the install task):
#   was:  ... cd /opt/prediction-market-bot && PM_NFL_INPLAY=1 BOT_ENV=paper PYTHONPATH=... nice -n 10 ...
#   stage 1 (captures only, no price):  PM_NFL_INPLAY=1 PM_NFL_INPLAY_SOURCE=apisports BOT_ENV=paper ...
#   stage 2 (price):                    PM_NFL_INPLAY=1 PM_NFL_INPLAY_SOURCE=apisports PM_NFL_INPLAY_TIMER=<remaining|elapsed> BOT_ENV=paper ...
# src/prediction_market_bot/c5_execution/market_type_registry.py, in the SAME change as stage 2 (the comment block already holds it):
#   for _mt in _NFL_FAMILIES: promote_cell_status(_mt, ExecutionBand.T5_LATE_GAME, CellStatus.SHADOW, superseding_reference="EXP-NFLINPLAY-002")
# then: python3 scripts/claude_md_now.py --write   (the SHADOW pin moves by +4)
```
The key `API_SPORTS_KEY` is already in the box `.env` (NBA uses it). The install-class question (the 11-25 approval of `nfl_inplay_install` was for the ESPN install; whether re-running it with a changed env is covered) is the window's call.
**Order that follows the pre-registration:** stage 1 before 16Z on 12-06 (box edits are outside 16Z-04Z only); read `apisports_capture.jsonl` (raw timer at every poll: Q4 polls are 6 minutes apart, so two Q4 readings of one game show the direction); set stage 2 after 04Z on 12-07.
First T5 rows then come from Monday night (12-08 ~03:40Z, 1 game) and the 12-13 Sunday. **Faster alternative:** declare a unit before 16Z on 12-06 and let the unit contradiction rule void the rows if wrong (the pre-registration says the unit is declared after reading captures, so that is a deviation; shadow only, no money). Window recommends the pre-registered order.
Expected B1H when T5 writes: +4 (63 → 67 of 129).

## 4. Decision for Earl: should the 4 full-game ARITH cells run on API-Sports? (needs a pre-registration change)
Today ARITH is EXP-NFLINPLAY-001 (`EXP048…`): ESPN plays feed (down, distance, yard line, possession), polled every 2 minutes. It is BLIND on this box. The API-Sports scoreboard gives
score, quarter and a one-minute clock only. Running ARITH on it means a **different model** (drive term off) at a **coarser cadence**, so it is a dated addendum / new pre-registration with its own n clock, not the same test.
Budget arithmetic (calls per UTC day on the real 12-06 slate, T5's own polls included; `scripts/nfl_t5_dryrun.py budget`; cron ticks every 2 min, so a gap is quantised to 2 min):

| Full-game cadence | Calls 12-06 / 12-07 | Fits the 80 soft / 90 hard cap |
|---|---|---|
| T5 only (today's plan) | 29 / 27 | yes |
| every 20 min | 33 / 31 | yes |
| every 10 min | 44 / 42 | yes |
| every 6 min | 60 / 56 | yes, 20 and 24 calls to spare |
| every 3 min (4 min effective) | 90 / 84 | no: hits the hard cap on day 1 |
| every 2 min (the registered cadence) | 180 / 168 | no: twice the plan |

- **A 2-minute ARITH cannot run on API-Sports.** The most it can do is 6 minutes (60 / 56 calls a day), which leaves 20-24 for retries and the NBA-independent counter (football has its own 100).
- What you get: the 4 ARITH cells write again in season (B1H 67 → 71 with T5 on, FLOW stays an identity copy and uncounted) from Q1-Q3 states as well as Q4, with the drive term off.
- What it costs: a new pre-registration and a new n clock; ARITH-on-ESPN stays registered and BLIND until ESPN lets the box back. Nothing closes.
- Window recommends: **yes, as a dated addendum with its own id (6-minute cadence, drive term off, same pricer), and not an edit to the frozen 001 file** (it carries a sha256). Say yes / no.

## 5. Owed
- Box listing `b1h_ledger_listing_read` (new, read-only) outside 16Z-04Z: files + last row of every ledger directory B1H reads. Until it is in the repo, the combo / pass-yds / NFL in-play mappings are "from the writer's code".
- A box RSS of one live T5 pass (the Mac figure is not the box's).
