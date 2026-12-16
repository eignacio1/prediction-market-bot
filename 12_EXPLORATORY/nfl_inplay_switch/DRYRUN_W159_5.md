# W159.5 — NFL in-play dry run on the 12-13 / 12-14 slates (T5 + ARITH on API-Sports)

**Last reviewed:** 2026-12-16 (W159.5). Offline, on the Mac. Nothing was switched on, nothing ran on the box, no key was used, no order exists.
Counts and schema only: this prints no price, margin or outcome and computes no score (COMMON_RULES_W159 rule 3; EXP-NFLINPLAY-002 / 003 are frozen until their looks).

## What was run, and what it is not
`scripts/nfl_t5_dryrun.py` (unchanged) drives the REAL `run_nfl_inplay_shadow.run_pass_apisports` over a synthetic API-Sports-shaped scoreboard,
one cron tick (2 min) at a time, with the switch ON (`PM_NFL_INPLAY_ARITH_SOURCE=apisports`, `PM_NFL_INPLAY_TIMER=remaining`) and, as a control, OFF.
The scoreboard is built from nflverse play-by-play (`play_by_play_2026.parquet`, fetched 12-15) + the nflverse schedule for **Sunday 12-13 (13 games)** and
**Monday 12-14 (1 game)**; wall time = kickoff + game seconds x STRETCH (2.95 and 3.2, the two values W148.5 / W149.4 used) + 13 min at halftime.
Kalshi books are synthetic (the 12-06 board shape, all strikes two-sided 0.40 / 0.44), so **row counts are an upper bound**.

**The block asked for the run "through API-Sports' free endpoints, within its 100 calls / day". That was not done, and could not be:**
(1) `API_SPORTS_KEY` lives only in the box `.env` (W142.6, W156.3: "no key off the box"); (2) `live=all` returns only games in progress, and the free plan serves
`/games?date=` only for the day before to the day after today, so 12-13 and 12-14 are not retrievable on 12-16 and a finished game has a null timer anyway.
The calls below are the replay's own accounting: one `live=all` per due poll, through the same `NflBudget.spend(routine=True)` the real client uses
(soft stop 80, hard stop 90, plan 100 per UTC day). **0 real calls were made.**

## Calls (per UTC day; the football API keeps its own 100 / day counter)
| Run | Calls | Per UTC day | Soft 80 / hard 90 / plan 100 |
|---|---|---|---|
| Sun 12-13, 13 games, ARITH ON (T5 included), 2.95 and 3.2 | **116** | 60 (12-13) + 56 (12-14) | 20 and 24 calls to spare under the soft stop |
| Mon 12-14, 1 game, ARITH ON, 2.95 and 3.2 | **43** | 43 (12-15, the game kicks off 01:15Z) | 37 to spare |
| Sun 12-13, ARITH OFF (T5 only, the control) | 56 | 29 + 27 | same polls W148.5 counted |
Calls depend on the schedule, not the number of games (one call serves every live game), so the 13-game Sunday matches W149.4's 60 / 56 exactly.
Both days stay under the soft stop. **The rest of the season, same `budget` subcommand on the nflverse schedule (switch ON, T5 included; kickoffs as the schedule lists them today):**
12-17 slate (TNF, 12-18 01:15Z) 43 · 12-19 (Sat 22:00Z + Sun 01:20Z) 20 + 56 · 12-20 60 + 56 · 12-21 (MNF) 43 · 12-25 60 + 56 · 12-26 25 + 53 · 12-27 60 + 56 · 12-28 43 · 01-03 60 + 56 · 01-10 43
(the 12-24 and 12-31 night games are single-game days, 43). **The most any UTC day needs is 60 of the 80 soft stop.** 01-10 lists 16 games at 18:00Z in the schedule today; if the league
flexes some to another window, re-run `budget` (the same arithmetic: 19 polls T5-only, 43 ARITH ON per 4.25 h window). The break case (W149.4 §2: windows covering more than 8 h inside one UTC day) occurs on no remaining day.

## Rows it would write (replay, ARITH ON; upper bound)
| Run | ARITH rows ML / spread / total / team total | by quarter Q1 / Q2 / Q3 / Q4 | T5 rows ML / spread / total / team total | Peak RSS (Mac) |
|---|---|---|---|---|
| Sun, 2.95 | 824 / 10,300 / 7,828 / 9,888 = **28,840** | 7,070 / 6,440 / 9,030 / 6,300 | 180 / 2,250 / 1,710 / 2,160 = 6,300 | 64.2 MB |
| Sun, 3.2 | 900 / 11,250 / 8,550 / 10,800 = **31,500** | 7,280 / 7,280 / 9,730 / 7,210 | 206 / 2,575 / 1,957 / 2,472 = 7,210 | 64.0 MB |
| Mon, 2.95 | 64 / 800 / 608 / 768 = **2,240** | 560 / 490 / 700 / 490 | 14 / 175 / 133 / 168 = 490 | 52.6 MB |
| Mon, 3.2 | 68 / 850 / 646 / 816 = **2,380** | 560 / 560 / 700 / 560 | 16 / 200 / 152 / 192 = 560 | 53.0 MB |
| Sun, 2.95, OFF (control) | 0 | - | 184 / 2,300 / 1,748 / 2,208 = 6,440 | 59.8 MB |
- **FLOW: 0 rows in every run** (the API-Sports path does not write it; EXP-003 and W156.3: identity copy, uncounted). B1H cannot move for those 4 cells from this switch.
- Q4 ARITH rows equal the T5 rows of the same poll (`q4_overlaps_t5` = true): T5's Q4 count (6,300) = ARITH's Q4 count (6,300). They are one population, never two.
- ON writes 140 fewer T5 rows than OFF (6,300 vs 6,440) only because the 6-minute grid lands on different game moments than T5's own cadence did; per-poll T5 rows are byte-identical (W149.4 test).
- Disk, from the files the replay wrote: Sunday ON = 49.7 MB (ARITH 37.4 + T5 7.7 + capture 0.12), 53.7 MB at 3.2; Monday 5.7 MB; control 9.4 MB. ~54 MB per full Sunday at the upper bound. The box's disk room is the open item (Wave 118).
- One ON pass writes at most 1,330 rows (Sunday) and makes 4 Kalshi market reads per live game; seconds, not measured on the box.

## The schema (keys only, from `nfl_spread_T4NFL-ARITH.jsonl` and `nfl_spread_T5.jsonl` of the 2.95 Sunday run)
- **T5 row: 47 keys. ARITH row: the same 47 + `experiment` (= EXP-NFLINPLAY-003), `quarter` (Q1..Q4), `q4_overlaps_t5`.** No key is in T5 and not in ARITH.
- Both contain every key of the ESPN-era row (`make_rows`: run_id, ts_utc, sport, market_type, band, mode, event_ticker, market_ticker, p_yes, yes_bid, yes_ask, mid, half_spread, espn_event_id,
  home, away, score_h, score_a, period, secs_left_reg, down, distance, yards_to_endzone, possession, last_play_id, pregame_margin, pregame_total, line_first_seen_utc, line_pre_kickoff, s2_margin_pm,
  s2_total_pm, play_wallclock_utc, state_fetched_at_utc, feed_lag_s, quote_fetched_at_utc, state_to_quote_s, code_sha) plus the API-Sports extras:
  `source` (= apisports), `line_source`, `api_game_id`, `api_status`, `api_timer_raw`, `timer_semantics`, `clock_resolution_s` (60), `drive_term` (off), `state_received_utc`, `scoreboard_update_utc` (null).
- `mode`: `arith_no_drive`; the team-total market keeps `team_total_ext_unvalidated_no_drive`. `down` = 0, `possession` = "", `yards_to_endzone` = null (no drive state on this source).
- **Pooling hazard:** the ARITH files also hold ESPN-era rows (11-26 .. 12-03, no `source` key). EXP-NFLINPLAY-003 forbids pooling: any scorer filters `source == "apisports"`.
  The readback below splits every count by that key.
- Files: `data/shadow/nfl_inplay/nfl_{moneyline,spread,game_total,team_total}_{T4NFL-ARITH,T5}.jsonl`; captures `apisports_capture.jsonl`; passes `pass_log.jsonl`; budget `data/raw/nfl_apisports/budget.json`.

## Not verified (a dry run cannot)
The timer's unit (the synthetic timer is whole minutes REMAINING and the replay declares `remaining`, so the decode is circular); API-Sports' lag and the real `live=all` body in play; the box's
RSS (these are the Mac's Python 3.9 numbers; the box's hourly MemAvailable minimum was 35-256 MB on 17-21Z, 252 MB at 12-09 04Z); real Q1-Q4 book depth; the nflverse schedule fetch on the box;
that the key is still valid and the plan still gives 100 / day; the 12-13 / 12-14 schedule times the box would see.
