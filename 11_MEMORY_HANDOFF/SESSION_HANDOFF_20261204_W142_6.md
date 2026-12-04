# W142.6 — NFL in-play on API-Sports' live scoreboard (T5 cells), 2026-12-04

PILLAR: BREADTH B1 / B3 (NFL T5), data roots (GG-2037 option b). SURFACE DELTA: 0 new crons, 0 new components; the installed
`nfl_inplay` cron calls the new path only when `PM_NFL_INPLAY_SOURCE=apisports` (default `espn`, behaviour unchanged). CELLS: 4 NFL T5 cells
are code-ready and **still NOT_IMPLEMENTED in the registry on purpose** (they flip in the same change as the flags; see "To go live").

## State in one line
Fits for the last quarter, not for T4. Built behind a flag, pre-registered, tested with mocked HTTP. **Nothing is switched on, no row exists, and
two things are unverified until a live game (Sunday 12-06): the timer's unit and API-Sports' own lag.**

## Fit numbers (read from the box 12-04 17:08-17:10Z; 10 requests sent, the server counter read 96 of 100 left afterwards because error replies were not counted; the football counter is separate from the NBA one)
- Plan Free, `/status` 0 of 100 at start, 10 requests / minute. The NBA host had 49 used the same day: its own counter.
- `season=2026` is refused ("Free plans do not have access to this season, try from 2022 to 2024"); `date=` with a league / season is refused too
  ("try from 2026-12-03 to 2026-12-05" for 2024). **`/games?date=YYYY-MM-DD` with NO league / season parameter is served for the current season**
  (Thursday's Chiefs @ Rams came back under date 2026-12-04, UTC: kickoff 01:15Z). `/games?live=all` returned 200, no error, 0 results (Friday, nothing live).
- One game record: `game.status.short` (NS ... FT), `game.status.timer` (**null on the finished game; unit during play never seen**), `scores.{home,away}`
  `quarter_1..4`, `overtime`, `total`, `game.date.timestamp`. **No down, distance, yard line, possession, play clock or update time.**
  `/games/events` = scoring plays only (6 for that game: FG / TD, quarter, minute, score).
- So the state is score + quarter + a minute-resolution clock. Latency vs real time: **not measurable from a finished game; unmeasured.** Rows exist
  only at poll time, so a row's state is seconds old when quoted; the API's own delay behind the real game is read from `apisports_capture.jsonl`.
- Pre-game line: ESPN `summary` (pickcenter) is 403 on the box too (site.api 403, sports.core 200, not used per the 12-03 ruling). Lines now come from the
  nflverse schedule (`spread_line` > 0 = home favoured, `total_line`), cached before kickoff and stamped with our clock.

## Cadence chosen (cron ticks every 2 min, so real cadences are multiples of 2)
Late-game window (kickoff + 2h10 to + 3h25, or while the last poll saw Q4 / OT): one call per **6 minutes**. Otherwise inside a game window
(kickoff to + 4h15): one per **30 minutes**. Soft stop 80, hard stop 90 per UTC day (`data/raw/nfl_apisports/budget.json`, own file).
Simulated, 13-game Sunday (7 at 13:00 ET, 2 at 16:05, 3 at 16:25, 1 at 20:20): **56 calls (42 late-game, 14 coarse)**. Three-cluster Sunday: 54.
A game starting every 45 minutes (worst overlap): 72. My first design (4 min, 25 min) cost 79 and clipped under overlap, so it was dropped; the first
test also showed a "5 min" constant really fires every 6 on a 2-minute cron, so the constant now says 360 s.
- **T5 (Q4):** about 6-8 polls per game's fourth quarter, every live game covered by the same call. Enough to log; each poll is one state per game.
- **T4 (every minute matters): does not fit.** At 6 / 30 minutes a Q1-Q3 state is up to 30 minutes old; no T4 price is made. What would fit T4: a
  paid plan or an ESPN host the box may use (rate is a call a minute for 11 hours = 660 calls, 6.6x the free quota), and possession / down / distance
  would still be missing (the existing T4NFL-ARITH pricer needs them).

## What was built
- `c1_signal_ingestion/nfl_apisports.py`: football host, `NflBudget` (80 / 90), `parse_games` (NFL only, unmapped team reported, missing field raises),
  `secs_left_q4` (**returns nothing unless the timer unit is declared**), nflverse schedule parser, `poll_due` (pure), `simulate_day`.
- `nba_apisports.py`: `Budget.soft_cap` / `hard_cap` and `Client.HOST` became class attributes with the same defaults (NBA numbers pinned by test).
  Consumers: `grep` shows only `nba_apisports` and the new module use them.
- `run_nfl_inplay_shadow.py`: `PM_NFL_INPLAY_SOURCE` (unset / `espn` = untouched ESPN path; `apisports` = new path; anything else does nothing).
  `run_pass_apisports`: free pre-kickoff line caching on every tick; one API call only when due; capture file for every live game at every poll
  (`data/shadow/nfl_inplay/apisports_capture.jsonl`: raw status, raw timer, scores by quarter, our receipt time); T5 rows for the four families,
  `mode` `arith_no_drive` / `team_total_ext_unvalidated_no_drive`, `drive_term: off`, `timer_semantics`, `api_timer_raw`, `state_received_utc`,
  `scoreboard_update_utc: null` (the payload has none; **the block asked for the scoreboard's own update time and it does not exist**). Health reports
  `BLIND` with the reason when a Q4 game is seen and the timer unit is not declared. API / budget failure logs BLIND, never IDLE.
- `EXP-NFLINPLAY-002` pre-registration + sha256, `H-INPLAY-NFL-2` row, RUNTIME_REGISTRY text (RUNTIME_MAP regenerated), GG-2037 update.
- Tests: `tests/test_w142_6_nfl_apisports.py` (mocked HTTP, no key). Related suites (registry, doctrine, inplay, apisports, safety, shadow, runtime): 983 passed.
  `tests/test_silent_arms_coverage.py` does not collect on this Mac (Python 3.9, no `tomllib`); not run here.

## To go live (the window's change, in this order)
1. Box on the merged HEAD (deploy_truth). The default is still blind: nothing changes until step 2.
2. Sunday 12-06 before 13:00 ET: set `PM_NFL_INPLAY_SOURCE=apisports` on the `nfl_inplay` cron line (cron does not read `.env`; the module reads
   `API_SPORTS_KEY` from `.env` itself) and leave `PM_NFL_INPLAY_TIMER` UNSET. This is capture-only: it logs `apisports_capture.jsonl` and health says BLIND
   "clock unit unverified" by design.
3. Read the capture after the first Q4: within one quarter the raw `timer` must move one way and Q4 must end at 0 (remaining) or 15 (elapsed). Then set
   `PM_NFL_INPLAY_TIMER=remaining|elapsed` and, in the same change, promote the four T5 cells (the one-line loop is in `market_type_registry.py`).
   Rows logged before step 3 do not exist (no price without the unit), so none is void.
4. Read `live=all` from the first poll in play: is every NFL game in it, does `timer` appear, what does `HT` look like.

## What I did NOT verify
- The timer unit; `live=all` during play; API-Sports' lag behind the real game; the 10 / minute limit under one call per poll (single call, so unlikely).
- That the nflverse `spread_line` is populated and not yet amended before Sunday's kickoffs (the parser drops games without it, so such a game logs
  `no_pregame_line`). The box can reach `games.csv` (200, columns read), but I did not read this week's rows.
- Kalshi ticker shape for every game (`event_ticker` is built from ET date + away + home as in the ESPN path; Kalshi uses LV, LA, WAS, JAX which
  nflverse also uses; not run against live Kalshi markets).
- API-Sports' terms of use (not read, as in W141.7: the site 403s automated readers; the operator waived reading them 12-04).
- The effect of dropping the drive term on prices: s2 is inherited, so the price is too sharp near the end; declared in the pre-registration, not measured.
- The full test suite on a Linux / 3.11+ box; CI is the check.

## Measures moved
B1 / B3: 0 today (T5 cells stay NOT_IMPLEMENTED; no row can exist). When the flags flip: B1 +4 NFL T5 cells, B3 +1 band with a logging cell for NFL.
D6: unchanged. Code surface: +1 module, +1 path in a live script.

pattern_sweep: grep for other callers of `Budget` / `Client` / `SOFT_CAP` in src / scripts / tests / deploy / .claude: only `nba_apisports` consumers; ESPN
`scoreboard` consumers (GG-2037 items 1, 3; GG-2038, GG-2039) are untouched.

## For the window to put in CLAUDE.md
"NFL in-play: T4 cells still need a source with possession (none); T5 last-quarter cells are code-ready on API-Sports + nflverse, flag-gated, not logging
until the window declares the timer unit after 12-06."
