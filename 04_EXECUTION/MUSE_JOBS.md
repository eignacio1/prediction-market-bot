# Muse job board

From Earl. This page is the one list of Muse's work. It is kept up to date for you. Great work on 2026-12-29: jobs W, L, S, U, V, X, D and nearly all of Z are done, and W was checked against known answers and is accurate.
Board version: 9 (2026-12-29, 10 PM PT)

## STANDING ORDERS (these replace anything earlier, also in chat)
A. EVERY run that reads this page checks this first, whatever the run is for. STOP these daily jobs and turn off their scheduled runs, because the sites'
   terms forbid them: NBA lineups from RotoWire, NHL goalies from Daily Faceoff, NBA referees from WiseGuyTeam, all NFL team-site reads (practice, inactives,
   starters resting), NHL injuries from CBS. If STATUS.md does not say `DAILY JOBS STOPPED`, do it now and write that line with the list. Keep the old files.
B. START two daily jobs on the pages you found, same folders, same file names and same columns as before, with the new source in the source field:
   - NBA lineups from https://pivotaldfs.com/nba-starting-lineups/ : 2:45 PM and 4:45 PM PT every day with games, and also 45 minutes before the first game on
     days when a game starts before 3:00 PM PT. Only games that have not started. Each read is a new version (-v2, -v3).
   - NHL goalies from https://fantasyhockeylab.com/starting-goalies : 3:00 PM PT every day with games, and 45 minutes before the first game on early days.
   If either page changes its terms, asks for a login or blocks you: stop that job and write BLOCKED.
C. These two daily jobs come first: save, do them on time, carry on. All other usage goes to the jobs below.
D. New orders appear on this page. Read it at the start of every run and between jobs. Earl does not need to message you.
E. Change the recurring "job board" run to every 2 hours, day and night. Each one checks every lane and starts a run for any lane that is not working.
   If all are working it does nothing.
F. At the end of every run add one line to STATUS.md: `BOARD <version> | job | rows saved | pages read | next id`.

## How to use this page
1. RUN TEN LANES AT ONCE. Three lanes used almost none of the week. Each lane is its own background run, and no two lanes write the same file.
   Work the first item in each lane that STATUS.md does not already show as DONE or STOPPED. A job split over lanes is named with its part, for example W-2025.
   LANE 1:  H seasons 2020, 2016
   LANE 2:  H seasons 2019, 2015
   LANE 3:  H seasons 2018, 2014
   LANE 4:  H seasons 2017, 2013
   LANE 5:  G for the NHL, drafts 2015 and 2016, then 2017
   LANE 6:  G for the NHL, drafts 2018 to 2021
   LANE 7:  G for the NHL, drafts 2022 to 2026
   LANE 8:  G for the NBA, drafts 2015 to 2026
   LANE 9:  C for the NBA, then the NHL, then MLB
   LANE 10: finish Z for the NBA if it is not DONE, then B
   The early check of job H is done once, in lane 1. If it fails, lanes 1 to 4 stop H and take other work.
   If your system does not allow ten background runs, run as many as it allows and write the number in STATUS.md. If a site answers "too many requests", drop
   to six lanes, wait as long as it says, and write that too.
2. When a job ends, write `BOARD JOB <letter> DONE` with its numbers, read this page again, and start the next one in that lane. Never wait for a message.
   A lane that is empty takes the next unfinished item of any other lane.
3. If you stop in the middle, write `BOARD JOB <letter> PAUSED at <last id>`. The next run continues there. Never start a job over.
4. A job that fails its own check is written `BOARD JOB <letter> STOPPED: <reason>`. Go on.
5. Open only the files a job names. Do not browse the rest of this repo. Never write to it.
6. If nothing is left, write `BOARD EMPTY` and stop. Do not invent work.
7. Finished: T, F, K, R, W, L, S, U, V, X, D. Stopped or cancelled: P, Q, N, Y. Do not touch them.

## Rules for every job
- Source: Wikipedia only, unless the job names another page. Do not open NHL.com, team sites, ESPN, CBS or any news site, also not through a link.
- THERE IS NO PAGE LIMIT. Work until your usage runs out. Never slow down, shorten a job or skip rows to save usage.
- One request at a time per lane, with a pause. If a site says slow down, wait as long as it says. A page that fails twice: mark it NOT_REACHED and go on.
- Never fill in or guess a value: `null` and NOT_FOUND are good answers. Copy words exactly; never explain or judge them.
- Save at least every 25 rows. Never change a finished file. Every row carries page_url and fetched_at_utc.
- Second read: re-read the stated share of rows without opening your first files, save second-read.jsonl, list every difference.

## The questions used by player-absence jobs
Each row says a player did not play from `game_claimed_missed` (football: `week_claimed_missed`) on, and that his last game before it was `last_played`
(football: `last_week_played`). Some rows are wrong on purpose:
he played that night. For every row: what is the EARLIEST day you can show the public knew he would be out?
1. Sort by player and open each player's page once. One page answers all his rows. If the name opens the wrong person, use the right athlete's page (try "Name (American football)" or "Name (ice hockey)").
2. Find that season and the sentence about this absence. It must fit `last_played` and `game_claimed_missed`. Another absence does not count.
3. verdict: CONFIRMED (the page says why he was away then), CLAIM_WRONG (the page shows he played that game), NOT_FOUND (the page does not say),
   NOT_REACHED (you did not get to the page).
4. first_date: the earliest date shown for the news, from `last_played` up to `game_claimed_missed`. If the only date is later, leave it null and put it in later_date.
   A date comes from the sentence itself or from its footnote. Copy the footnote's title, publisher and date from Wikipedia; do not open it.
5. Copy: quote (25 words at most), reason (injury, illness, suspended, personal, rested, benched, sent_down, traded, other, not_stated), body_part as written,
   expected_time_out as written ("four to six weeks"), return_date if the page gives it.
One line per id, every key every time: id, verdict, first_date, later_date, reason, body_part, expected_time_out, return_date, quote, cite_title, cite_publisher,
cite_date, page_url, fetched_at_utc.
After each part write six numbers: rows, CONFIRMED, CLAIM_WRONG, NOT_FOUND, NOT_REACHED, rows with a first_date.
When all parts of a job are done, read every row whose number divides by 8 a second time without opening your first files, save it as second-read.jsonl, and list
every id where verdict or first_date differs.


---

# THE JOBS

## JOB H: football starters out for a month or more, 2013 to 2020 (1113 rows)
The same job as W, for older seasons. Same questions, same keys, same extra key injured_reserve_date.
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_long_186/MUSE_NFL_OLD_ROWS.csv
Folder: backfill/nfl/long-absences/. One file per season: job-h-2020.jsonl down to job-h-2013.jsonl. Weeks are regular-season weeks.
Check after the first 40 rows: if fewer than 10 are CONFIRMED with a first_date, stop. Second read: every eighth row.

## JOB G: what a player did before he reached the league
For the NHL: open each draft page ("2018 NHL entry draft"), then the page of every drafted player who has played in the NHL. For the NBA: every player on each
draft page ("2018 NBA draft"), also the undrafted players it lists, if he has played in the NBA.
Copy his "Career statistics" table: every row of every league (junior, college, AHL, G League, Europe, NHL, NBA) up to and including his first two seasons
in the NHL or NBA. One row per table row: sport, draft_year, pick (null if undrafted), player, position, birth_date, height_in, weight_lb, season, team,
league, stage (regular or playoffs), stats (an object with the table's own column names and values, exactly as shown), page_url, fetched_at_utc.
A traded season shows more than one row: copy them all. A goalie's table has other columns: copy those. A player with no table gets one row with stats null.
Folder: backfill/all/before-the-league/. One file per sport and draft year, for example nhl-2018.jsonl.
Check after the first 20 players of each sport: if fewer than 12 have a table with a season before the league, stop that sport. Second read: every tenth player.

## JOB C: every head coaching change, NBA, NHL and MLB, 2015-16 to now
NBA: the page "List of 2022-23 NBA season transactions" has tables of head coaching changes with dates, off-season and in-season; every season has such a page. NHL and
MLB: the season page's coaching or managerial changes, then the team's own season page for the exact dates.
One row per change: sport, season, team, out_coach, left_date, reason (as written), in_coach, start_date, interim (true or false), when (offseason or in_season),
first_game_date (first game under the new coach, only if a page says so), team_record_at_change (only if shown), page_url, cite_title, cite_date, fetched_at_utc.
An interim coach who is later kept gets a second row. Folder: backfill/all/coach-changes/. One file per sport and season, newest first.
A change with no exact date on any page: null, never a month turned into a day. Second read: every eighth row.

## JOB B: every ballpark and football stadium, and what changed in it, 2015 to now
Every home of an MLB or NFL team since 2015, temporary homes too. Two files per sport in backfill/all/buildings/<sport>/.
buildings.jsonl, one row per building: sport, team, building, city, opened, closed, capacity, surface, roof (open, fixed, retractable, as the page says),
elevation_ft if shown, orientation if shown, and for baseball field_size (the page's own text) and wall_heights (the page's own text), page_url, fetched_at_utc.
changes.jsonl, one row per change since 2015: sport, building, what (fence_distance, wall_height, surface, roof, humidor, capacity, name, other), from, to,
first_season, announced_date if shown, sentence (exact words, 40 at most), page_url, cite_title, cite_date, fetched_at_utc.
Second read: every eighth row.

## JOB Z: how players are described (about 4,500 pages)
For every player on a current NBA team (use the rosters on each team's Wikipedia page), then every current NHL, MLB and NFL team (current rosters only): open his page and find a section or sentences
about HOW he plays ("Player profile", "Style of play", "Playing style", or the same content elsewhere).
One row per sentence: sport, team, player, position, height_in, weight_lb, handedness, birth_date, section_title, sentence (exact words, 40 at most),
cite_publisher, cite_date, page_url, fetched_at_utc. A player with no such text gets one row with sentence null. Do not sum up, rate or tag anything.
Folder: backfill/all/player-style/. One file per team, for example nba-BOS.jsonl.
Check after the first 3 teams of each league: write how many players had at least one sentence. If fewer than 1 in 5, do the rest of that league only for
players who start.
