Muse, from Earl. Run three jobs by hand, right now, in this chat. Don't schedule anything. I'm measuring what a simple, a medium and a hard job each cost, so run ONE, stop, and wait for me to say "next". Your scheduled snapshots still run on time and come first. If one runs during a job, tell me.

JOB 1. SIMPLE: copy from one page type
- NHL goalie history from https://www.dailyfaceoff.com/starting-goalies/YYYY-MM-DD, for 15 dates: Nov 25 through Dec 9, 2026.
- Write backfill/nhl/goalies/goalies-YYYY-MM-DD.jsonl. Not L3-snapshots: these were not collected before the games.
- One row per game: game_id (HOME-AWAY-date, home team first, like NYR-NJD-2026-12-22), home_team, away_team, home_goalie, away_goalie, home_status, away_status, home_confirmed_at_utc, away_confirmed_at_utc, game_start_utc, source_url, fetched_at_utc.
- Copy each confirmed time exactly as shown, even if it is after the start. If none is shown, use null. Never guess.
- If the site blocks you or old pages have no times, stop and tell me. Don't work around a block.

JOB 2. MEDIUM: many pages, some judgment
- NFL roles for all 32 teams, for each team's next game. It replaces any roles runs still scheduled this week.
- Write L3-snapshots/nfl/roles-2026-12-23.jsonl in the format from my Dec 22 message. If that file already exists, write the full set as -v2.
- One row for every WR, TE and RB on the depth chart. role_change is one short factual line about a change in the last 14 days, from a source you opened, or null.

JOB 3. HARD: research, cross-checking and reasoning
- Question: whose touchdown role changed in the last 14 days, before the betting public noticed?
- Use the Job 2 file as your start. Pick the 25 players with the clearest change in goal-line carries, red-zone targets, snaps, or a teammate being hurt or returning.
- Each change needs two independent sources that you opened. If they disagree, say so and keep both.
- Write research/nfl/td-roles-2026-12-23.jsonl, one row per player: team, player, position, game_id, what_changed, first_reported_at_utc (null if not shown), source_1, source_2, numbers_before, numbers_after, sources_agree (true or false), confidence (high, medium or low), why.
- Facts only. No betting picks and no predictions. If you can only support 12 players, give me 12.

AFTER EACH JOB, reply in this chat with exactly this, then wait for "next":
- Job number, start time, finish time
- Pages opened, pages that failed
- Rows written, rows with a null
- The part you are least sure about
- Commit link

## What was actually sent and what it cost (12-23)
- Usage: 3% before; 5% after Jobs 1 and 2 (about 1% a job).
- **Job 1** goalie finals, 50 dates: 113 games, 226 goalies; two pages checked against the source, clean. **Job 2** NFL roles, 32 teams: 449 WR / TE / RB rows, contract clean (corrected 17:30 PT: this line had called it an NBA lineup rebuild).
- **Job 3** (rewritten before sending: six fixed layers, no interpretation, `diagnostics/nfl/week-2026-12-17/`): six layers in about 4 minutes, 0 failed pages, 16 games, 63 players labelled once, no duplicates. Box-score numbers NOT checked against the source. At least part of the injury list came from a third-party site.
- **Jobs 4-6 (one paste, back to back):** 4 = all goalie history, about 250 dates, `backfill/nhl/goalies/`; 5 = NFL injury and inactive history before 12-17, `backfill/nfl/availability/`; 6 = NBA injury history to 12-22, `backfill/nba/injuries/`. Estimated 35-45%. Job 4 running: eight batches committed by 22:04Z.
- **Next:** the usage reading after 4-6 sets the autos (`MUSE_PLAN.json`), at about 80% a week.


## Jobs 4-6 finished, graded by SW-12 (2026-12-23 17:20 PT)
- **Job 4, goalies** (277 files, 3,822 team rows): **2026-27 is good:** 12 dates by seed against the NHL's box scores, 159 of 159 confirmed starters right. **2025-26 must NOT be used:** 23 of 119 confirmed starters wrong on 12 dates.
  Cause is the source, not Muse: Daily Faceoff re-renders last season's pages with today's rosters (Merzlikins shown for Toronto in December 2025; Columbus started him). No repo code reads this backfill yet. The NHL's own box scores give 2025-26 starters, without the time they were announced.
- **Job 5, NFL availability** (14 weeks): four weeks opened, 1,082 rows, no duplicates or bad lines, every row from NFL.com, `report_source_type` official. Not checked against box scores.
- **Job 6, NBA injuries** (61 files, 10-20 to 12-22): four dates opened, 235 rows, all from the league's own report PDFs, no nulls. Not checked line by line.
- About 5 pm PT all six jobs were done. See the usage reading below.
- **For the next job:** a history page is checked against a second source BEFORE the bulk run (Job 1's two pages were both this season, so the fault did not show).

## Usage reading and the rest of the week (12-23 17:19 PT, Earl's screenshot)
- **33% used; resets Dec 29.** It was 5% at 13:30, so Jobs 3-6 plus two snapshots cost 28 points: about 380 files. Bulk history is affordable at one batch a week.
- A snapshot run costs about 1 to 1.4 points (18 runs were 26% last week). The roughly 20 runs left on the old schedule bring the week to about 53-61%; the eight added below to about 61-72%. The split is an estimate.
- **Not asked of Muse because the bot already gets it:** NFL man / zone, pressure and personnel (`scripts/source_capture_nfl.py`, weekly) and the live NBA injury report (`nba_ir_relay.yml`).
- **Added because nothing else fills it:** hockey injuries, and hockey line combinations with power-play units.

### Message for Earl to paste
Muse, from Earl. All six jobs are accepted. You're at 33% for the week, so I'm changing two jobs and adding two. Your other scheduled runs stay as they are. The weekly cap goes from 32 to 40. Formats from my Dec 22 message still apply.

1. MOVE: NFL PRACTICE REPORTS
- Run them at 5:30 PM PT, not 2:00 PM. Today's early run missed 15 of 30 teams.
- Tomorrow, include the Wednesday status for the 15 teams you missed, from the same team pages. Add one extra key to every row: report_date, the day that practice status is for.
- If a team plays that same day, read its page before kickoff instead.

2. MOVE: NFL INACTIVES
- Run each one 85 minutes before the first kickoff of its window. If a run is later than that now, move it.
- If a team hasn't posted, look again 45 minutes before kickoff and write the full file again as -v2. If nothing was missing, don't run again.

3. NEW: NHL INJURIES, Dec 26, 27 and 28
- Finish by these times PT, before that day's first game: Dec 26 at 1:30 PM, Dec 27 at 10:30 AM, Dec 28 at 9:30 AM.
- Use one source that lists every team. Tell me which one.
- Path: L3-snapshots/nhl/injuries-YYYY-MM-DD.jsonl. Only teams playing that day, one row per player.
- Keys: snapshot_at_utc, game_id (HOME-AWAY-date, like your goalie files), home_team, away_team, source_url, team, player, status, reason, report_at_utc (null if not shown).

4. NEW: NHL LINES AND POWER PLAY, Dec 26, 27 and 28, right after job 3
- Source: each playing team's line combinations page on dailyfaceoff.com.
- Path: L3-snapshots/nhl/lines-YYYY-MM-DD.jsonl. One row per skater.
- Keys: snapshot_at_utc, game_id, home_team, away_team, source_url, team, player, position, line (1 to 4, or the defense pair 1 to 3), pp_unit (1, 2 or null), page_updated_at_utc (null if not shown).
- On Dec 26, do one team first and check it against the page. If the page blocks you, stop and tell me. Don't work around it.

RULES
- Copy what the page shows. Null if it isn't there. No guesses and no opinions.
- No NHL games Dec 24 or 25, so skip goalies on those days.
- Snapshots come first. If any run is skipped for credit, drop job 4 and keep the rest.
- Never backfill last season from a page that shows today's rosters. Last season's goalie files have players on the wrong teams for that reason. Leave those files where they are and add a line to STATUS.md: "2025-26 goalie backfill: do not use."

Your app shows 237 scheduled tasks. Reply with how many of those will actually run before the Dec 29 reset, and list them with their times. Don't delete anything. Also tell me the injury source you picked and anything here that conflicts with a rule you already have.
