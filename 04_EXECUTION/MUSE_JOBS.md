# Muse job board

From Earl. This page is the one list of Muse's work. It is kept up to date for you. Good work on 2026-12-29: jobs F, K and R were done fast and clean.
Board version: 8 (2026-12-29)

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
   LANE 1:  W seasons 2026, 2023, then L
   LANE 2:  W seasons 2025, 2022
   LANE 3:  W seasons 2024, 2021
   LANE 4:  S, then U
   LANE 5:  X for the NBA, then X for the NFL
   LANE 6:  X for MLB, then V
   LANE 7:  Y, then D seasons 2026 to 2021
   LANE 8:  Z for the NBA, then D seasons 2020 to 2016
   LANE 9:  Z for the NHL, then Z for MLB
   LANE 10: Z for the NFL
   The early check of job W is done once, in lane 1. If it fails, lanes 1, 2 and 3 stop W and go on.
   If your system does not allow ten background runs, run as many as it allows and write the number in STATUS.md. If a site answers "too many requests", drop
   to six lanes, wait as long as it says, and write that too.
2. When a job ends, write `BOARD JOB <letter> DONE` with its numbers, read this page again, and start the next one in that lane. Never wait for a message.
   A lane that is empty takes the next unfinished item of any other lane.
3. If you stop in the middle, write `BOARD JOB <letter> PAUSED at <last id>`. The next run continues there. Never start a job over.
4. A job that fails its own check is written `BOARD JOB <letter> STOPPED: <reason>`. Go on.
5. Open only the files a job names. Do not browse the rest of this repo. Never write to it.
6. If nothing is left, write `BOARD EMPTY` and stop. Do not invent work.
7. Finished: T, F, K, R. Cancelled: P, Q, N. Do not touch them.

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

## JOB W: football starters out for a month or more, 2021 to now (988 rows, about 730 players)
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_long_185/MUSE_NFL_LONG_ROWS.csv
Folder: backfill/nfl/long-absences/. One file per season, newest first: job-w-2026.jsonl down to job-w-2021.jsonl. Weeks are regular-season weeks.
Most pages say "placed on injured reserve on <date>": that date is the first_date unless an earlier one is shown. Also add one key: injured_reserve_date.
Check after the first 40 rows: if fewer than 10 are CONFIRMED with a first_date, stop. Second read: every eighth row.

## JOB L: hockey players and goalies out for 15 games or more, 2022-23 to now (140 rows)
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_long_185/MUSE_NHL_LONG_ROWS.csv
Folder: backfill/nhl/long-absences/. One file per season, newest first. You may reuse pages and rows you saved for jobs N and P.
Check after the first 30 rows: if fewer than 8 are CONFIRMED, stop. A goalie can be healthy on the bench or in the minors: copy the reason the page gives.
Second read: every eighth row.

## JOB Z: how players are described (about 4,500 pages)
For every player on a current NBA team (use the rosters on each team's Wikipedia page), then every current NHL, MLB and NFL team (current rosters only): open his page and find a section or sentences
about HOW he plays ("Player profile", "Style of play", "Playing style", or the same content elsewhere).
One row per sentence: sport, team, player, position, height_in, weight_lb, handedness, birth_date, section_title, sentence (exact words, 40 at most),
cite_publisher, cite_date, page_url, fetched_at_utc. A player with no such text gets one row with sentence null. Do not sum up, rate or tag anything.
Folder: backfill/all/player-style/. One file per team, for example nba-BOS.jsonl.
Check after the first 3 teams of each league: write how many players had at least one sentence. If fewer than 1 in 5, do the rest of that league only for
players who start.

## JOB S: every suspension, all four sports, 2016 to now (lane 2)
Sources: Wikipedia's season pages for NHL suspensions and fines, and its lists of NFL, NBA and MLB suspensions, plus each season's own page.
One row per suspended player or coach: sport, season, player, team, incident_date, announced_date, first_game_missed, games, reason, appealed (true or false),
games_after_appeal, page_url, cite_title, cite_publisher, cite_date, fetched_at_utc. Fines alone get no row. No date on the page: null.
Folder: backfill/all/suspensions/. One file per sport and season, newest first. After each file: rows, rows with an announced_date. Second read: every eighth row.
We checked: each NHL season has its own page ("2023-24 NHL suspensions and fines") with a full table. For baseball start from "List of Major League Baseball
players suspended for performance-enhancing drugs". For the NFL and NBA there may be no single list: use each season's page, then the list or category it links to.
A sport whose pages give fewer than 5 dated rows a season: write that and move on to the next sport.

## JOB X: every trade and move, NBA, MLB and NFL, 2018-19 to now
The same job you did for hockey (job R), same columns. NBA first ("2023-24 NBA transactions"), then MLB, then the NFL (if there is no transactions page for a
season, use the "Trades" section of that season's page). One extra key: from_team_after_game_days, always null.
Leave out draft picks and players who never played in that league. Folders: backfill/nba/moves/, backfill/mlb/moves/, backfill/nfl/moves/. One file per season,
newest first. NBA 2026-27 already exists in backfill/nba/transactions: do it again here in the new columns. Second read: every tenth row.

## JOB D: who coached what in football, every team, 2016 to 2026 (352 pages)
Each team's season page ("2023 Denver Broncos season") lists its staff. One row per team and season: season, team, head_coach, offensive_coordinator,
defensive_coordinator, special_teams_coordinator, offensive_play_caller (only if the page says so), defensive_play_caller (only if the page says so),
changes_in_season (list of role, who left, who took over, date), page_url, cite_title, cite_date, fetched_at_utc.
Folder: backfill/nfl/staff/. One file per season, newest first. Second read: every tenth row.

## JOB Y: past NBA lineup pages, with the time they were posted
Source: https://pivotaldfs.com/nba-starting-lineups/ and its own pages for past days. You reported that old days can be reached and that its terms welcome quoting.
Step 1, count: how far back do the pages go, and on how many game days this season is there one?
Step 2, proof: 5 past days. The page must show THAT day's games and the lineup as it stood then, with a time. If it shows today's players or no time, stop.
Step 3, bulk: every past day you can reach, newest first. One row per player, same columns as the daily NBA lineups, plus posted_at (as shown).
Folder: backfill/nba/lineups-past/. One file per day. Never put these in L3-snapshots.

## JOB V: games that were not played at the home team's own building, 2016 to now
All four sports: games abroad, outdoor hockey games, neutral-site games, games moved by weather, fire or arena problems, and teams playing a season in a temporary
home. One row per game: sport, season, date, home_team, away_team, venue, city, country, why (international, outdoor, neutral, moved, temporary_home),
announced_date if shown, page_url, fetched_at_utc. A temporary home for a season is one row with games = the number.
Folder: backfill/all/special-venues/. One file per sport. Second read: every eighth row.

## JOB U: rule changes and moved games, season by season, 2016 to now
From each season's page, all four sports. Two files per sport.
rules.jsonl: sport, season, rule (exact words, 40 at most), takes_effect, page_url, fetched_at_utc.
moved.jsonl: every game postponed, moved to another day or cancelled: sport, season, home_team, away_team, first_date, new_date, reason, announced_date, page_url,
fetched_at_utc.
Folder: backfill/all/season-notes/<sport>/. Second read: every tenth row.
