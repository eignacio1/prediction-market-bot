# Muse job board

From Earl. This page is the one list of Muse's work. It is kept up to date for you. Great work overnight: board 9 is done and its football rows were checked against known answers. This board is much bigger on purpose.
Board version: 13 (2026-12-30, 8:30 AM PT). Version 12 is finished: well done. Your source list showed that almost no site lets us collect past announcement times, so we record them ourselves
from today: job T. Job S repeats on its own schedule. Nothing else is open, and that is fine: do not fill the time.
Earlier note: Version 11 only ADDS jobs J, M, O and N2 at the end. Everything in version 10 stays as it was.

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
   LANE 1:  I for the NBA, current players, then former players
   LANE 2:  I for MLB, current players, teams A to M
   LANE 3:  I for MLB, current players, teams N to Z
   LANE 4:  I for the NFL, current players, first 16 teams
   LANE 5:  I for the NFL, current players, last 16 teams
   LANE 6:  I for the NHL, current players, then former players
   LANE 7:  K, NFL drafts 2026 to 2021
   LANE 8:  K, NFL drafts 2020 to 2015
   LANE 9:  E for the NBA, then the NHL
   LANE 10: E for MLB, then the NFL
   When lanes 2 to 5 finish they take I for former players of the same sport, split by first letter of the last name so that no two lanes share a player.
   A lane with nothing left of its own takes, in this order: M, J for the NHL, J for the NBA, O, N2. One lane per job and sport; split J by first letter if two
   lanes share it.
   THIS BOARD IS MEANT TO LAST DAYS. Never shorten it. More work will be added before it ends.
   If your system does not allow ten background runs, run as many as it allows and write the number in STATUS.md. If a site answers "too many requests", drop
   to six lanes, wait as long as it says, and write that too.
2. When a job ends, write `BOARD JOB <letter> DONE` with its numbers, read this page again, and start the next one in that lane. Never wait for a message.
   A lane that is empty takes the next unfinished item of any other lane.
3. If you stop in the middle, write `BOARD JOB <letter> PAUSED at <last id>`. The next run continues there. Never start a job over.
4. A job that fails its own check is written `BOARD JOB <letter> STOPPED: <reason>`. Go on.
5. Open only the files a job names. Do not browse the rest of this repo. Never write to it.
6. If nothing is left, write `BOARD EMPTY` and stop. Do not invent work.
7. Finished: T, F, R, W, L, S, U, V, X, D, Z, H, G, C, B, and the old job K. Job K below is a NEW job with the same letter: do it. Stopped or cancelled: P, Q, N, Y. Do not touch them.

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

## JOB I: every dated injury, surgery, illness and absence on every player's page (about 9,000 pages)
Not a check of our rows this time: collect everything the page says. Current players: the players and page addresses in your own files backfill/all/player-style/.
Former players: every player in backfill/nba/moves/, backfill/mlb/moves/, backfill/nfl/moves/ and backfill/nhl/moves/ who is not a current player.
Read the whole career part of the page. One row for every sentence, from 2015 on, that says he was hurt, ill, operated on, suspended, away for a personal reason, put on
or taken off an injured list, ruled out, shut down, or came back:
sport, team_then, player, position, event (injury, surgery, illness, listed_out, injured_list_on, injured_list_60, injured_list_off, returned, season_ended, suspended,
personal, other), date (exact day only, else null), date_text (as written: "in late March"), body_part (as written), what (as written: "torn left quadriceps tendon"),
expected_time_out (as written), games_missed (only if written), sentence (exact words, 40 at most), cite_title, cite_publisher, cite_date, page_url, fetched_at_utc.
A year may come from the section heading ("2023-24 season"): then also set year_from_heading true. Never work out a day that is not written.
A player with nothing gets one row with event null, so we know the page was read.
Folder: backfill/all/injury-history/. One file per sport and team for current players (nba-BOS.jsonl), and per sport and first letter for former players
(nba-former-A.jsonl). Check after the first 20 players of each sport: if fewer than 8 have a row with an exact date, stop that sport's former players and do its
current players only. Second read: every twentieth player.

## JOB K: what every football draft pick did in college, drafts 2015 to 2026 (about 3,100 pages)
Open each draft page ("2022 NFL draft"), then every drafted player's page, and the notable undrafted players the page lists.
Two files per draft in backfill/nfl/college/.
college-<year>.jsonl: one row per row of his "College statistics" table: draft_year, round, pick (null if undrafted), player, position, college, season, team, stats (an object
with the table's own column names and values, exactly as shown), page_url, fetched_at_utc. No table: one row with stats null.
measurables-<year>.jsonl: one row per player from the "Pre-draft measurables" table: draft_year, pick, player, position, birth_date, and every value as shown (height, weight, arm length, hand
span, 40-yard dash, 10-yard split, 20-yard split, shuttle, cone, vertical, broad, bench, Wonderlic), and where they are from (combine or pro day) if shown.
Check after the first 30 players: if fewer than 10 have either table, stop. Second read: every twentieth player.

## JOB E: what each team's season page says happened, NBA, NHL, MLB and NFL, 2015 to now (about 1,450 pages)
Each team's own season page ("2022-23 Brooklyn Nets season"). Read the text parts (off-season, regular season, month by month), not the game table.
One row for every sentence with a date about: a starter or lineup change, a goalie or quarterback change, a player losing or winning a role, an injury to a player, a player
resting, a coach's decision about playing time, a winning or losing streak, a clinched or lost playoff place, or a game moved.
sport, season, team, kind (lineup, goalie, quarterback, role, injury, rest, coach, streak, playoff, moved, other), date, player (null if none), sentence (exact words, 40 at
most), cite_title, cite_publisher, cite_date, page_url, fetched_at_utc.
Folder: backfill/all/team-seasons/. One file per sport and season, newest first. A page with no such sentence gets one row with kind null.
Check after the first 15 pages of each sport: if fewer than 5 have a dated row, stop that sport. Second read: every tenth page.

## JOB M: college tables of the NFL players nobody drafted (about 900 pages)
The same job as K, same columns and folder, for every NFL player in backfill/all/player-style/nfl-*.jsonl and backfill/nfl/moves/ who is in no K file.
Files: backfill/nfl/college/college-undrafted.jsonl and measurables-undrafted.jsonl, draft_year = his first NFL season, pick null. You may reuse pages you saved for job I.
Second read: every twentieth player.

## JOB J: career tables of the players job G did not reach (about 2,500 pages)
Job G took players from the draft pages of 2015 on. Now every other NHL and NBA player in your player-style and moves files: older drafts and undrafted men.
Copy the whole "Career statistics" table, every row of every league and season, in job G's columns (draft_year and pick as his page says, else null).
Folder: backfill/all/career-tables/. One file per sport and first letter of the last name, for example nhl-A.jsonl. NHL first. Second read: every twentieth player.

## JOB O: coaches and coordinators, what their own pages say (about 700 pages)
Every head coach in backfill/all/coach-changes/ and every head coach, coordinator and play caller in backfill/nfl/staff/.
jobs.jsonl: one row per job he held: sport, coach, team, role, from, to (as written), page_url, fetched_at_utc.
record.jsonl: one row per row of his "Head coaching record" table, columns and values exactly as shown.
style.jsonl: every sentence about HOW he coaches: pace, rotation, who calls plays, fourth downs, bullpen or goalie use, resting players (exact words, 40 at most) with
section_title, cite_title, cite_publisher, cite_date, page_url, fetched_at_utc. Do not sum up or rate.
Folder: backfill/all/coaches/<sport>/. Second read: every fifteenth coach.

## JOB N2: arenas and officials (about 500 pages)
arenas.jsonl: every NBA and NHL home building since 2015 in job B's columns, and its changes in changes.jsonl. Folder backfill/all/buildings/nba/ and nhl/.
officials.jsonl: every referee, umpire or official of the four leagues since 2015 who has a page or a row in a league's list: sport, name, number, role, first_season,
last_season, finals_or_playoff_games as written, page_url, fetched_at_utc. Folder: backfill/all/officials/. Second read: every tenth row.

## JOB R: find permitted places that say WHEN news was announced (research, about 400 pages; lanes 1 to 5, one gap each)
Our models know who missed a game. They do not know what time the public knew. For each gap below find up to eight candidate sources, free, no login.
1. NHL starting goalies, past seasons, with the time of the announcement. 2. NFL inactives and injury reports, past seasons, with times.
3. NBA injury reports and late scratches, past seasons, with times. 4. MLB lineups and starting pitchers, past seasons, with the time posted.
5. NBA and NHL referee assignments, and MLB home plate umpires, posted before the game.
For each candidate, BEFORE taking any data: open its terms page and its robots.txt. One row in backfill/all/sources/candidates.jsonl: gap, site, url, terms_url,
what the terms say about automated reading and reuse (exact words, 25 at most), robots_allows (yes, no, no file), has_times (yes, no), first_season, login_needed, fetched_at_utc.
Only where terms and robots both allow it, save 20 sample rows in backfill/all/sources/sample-<site>.jsonl. Where they forbid it or are unclear: no sample, write why.
Do not try to get past any block. No bulk collection: we choose from your list.

## JOB S: what changed on current players' pages since you read them (about 4,000 pages a week; lanes 6 to 10)
Job I read every current player once. Read again, and save ONLY rows that are new or changed, in job I's columns plus "previous" (the old text, or null).
Order: 1. the NFL teams still able to reach the playoffs. 2. all NBA. 3. all NHL. Skip MLB until February. Compare the page's last-changed date first and skip pages that did not change.
Files: backfill/all/injury-history/changes-<sport>-<date>.jsonl. NBA and NFL again every three days; NHL weekly. Second read: every twentieth changed page.

## JOB T: record WHEN lineups and goalies become public (daily, both pages already in standing order B; replaces the two read times there)
On every day with games read each page every 30 minutes from 2:30 PM to 6:30 PM PT, and on days with an earlier first game also every 30 minutes for the two hours before it.
Nine reads a page a day at most. One lane for each page. Same folders, file names and columns as standing order B. Save a new version (-v2, -v3) ONLY when a row changed.
The first read (2:30 PM) is always saved. Write every read, also an unchanged one, as one line in backfill/all/sources/read-log-<date>.jsonl: page, read_at_utc, changed (yes, no), games_listed.
Only games that have not started. If a page asks you to slow down, blocks you or changes its terms: stop that page and write BLOCKED.
