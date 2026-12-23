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
- **Job 1** goalie finals, 50 dates: 113 games, 226 goalies; two pages checked against the source, clean. **Job 2** NBA lineup file rebuild: 449 rows, contract clean.
- **Job 3** (rewritten before sending: six fixed layers, no interpretation, `diagnostics/nfl/week-2026-12-17/`): six layers in about 4 minutes, 0 failed pages, 16 games, 63 players labelled once, no duplicates. Box-score numbers NOT checked against the source. At least part of the injury list came from a third-party site.
- **Jobs 4-6 (one paste, back to back):** 4 = all goalie history, about 250 dates, `backfill/nhl/goalies/`; 5 = NFL injury and inactive history before 12-17, `backfill/nfl/availability/`; 6 = NBA injury history to 12-22, `backfill/nba/injuries/`. Estimated 35-45%. Job 4 running: eight batches committed by 22:04Z.
- **Next:** the usage reading after 4-6 sets the autos (`MUSE_PLAN.json`), at about 80% a week.

