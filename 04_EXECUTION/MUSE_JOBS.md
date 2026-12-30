# Muse job board

From Earl. This page is the one list of Muse's big jobs. 
Board version: 4 (2026-12-29)

## STANDING ORDERS (these replace anything earlier, also in chat)
A. STOP these daily jobs now, because the sites' terms forbid them (your job T): NBA lineups (RotoWire), NHL goalies (Daily Faceoff), NBA referees
   (WiseGuyTeam), NFL practice reports, NFL inactives and NFL starters resting (team sites), NHL injuries (CBS). Turn off their scheduled runs.
   Leave the old files where they are. Do not replace them with another page yourself. Write `DAILY JOBS STOPPED` in STATUS.md with the list.
B. With no daily jobs, your whole usage goes to this board. Job F comes first, because it decides which daily jobs can come back.
C. This page is where new orders appear. Read it at the start of every run and between jobs. Earl does not need to message you.
D. At the end of every run add one line to STATUS.md: `BOARD <version> | job | rows saved | pages read | next id`.

## How to use this page
1. Open it when a big job ends, and at every "job board" run. Work the FIRST job below that STATUS.md does not already show as finished.
2. Finish a job, write its result in STATUS.md as `BOARD JOB <letter> DONE` with its numbers, then come straight back here and start the next one.
   Do not wait for a message from Earl between jobs.
3. If you stop in the middle, write `BOARD JOB <letter> PAUSED at <last id>`. The next run continues from there. Never start a job over.
4. A job that fails its own check is written `BOARD JOB <letter> STOPPED: <reason>`. Go on to the next job.
5. Only open the files a job names. Do not browse the rest of this repo. Never write to it.
6. If every job is DONE or STOPPED, write `BOARD EMPTY` in STATUS.md and stop. Do not invent work.

## Rules for every job
- Source: Wikipedia only, unless the job names another. Do not open NHL.com, team sites, ESPN, CBS or any news site, also not through a link or a saved copy.
- Save each part as you finish it, one file per part. Never change an earlier file. Never fill in or guess a value: `null` and NOT_FOUND are good answers.
- One request at a time with a pause. A page that fails twice: mark its rows NOT_REACHED and go on.
- Save the page address and the time you read it on every row.
- THERE IS NO PAGE LIMIT AND NO STOP ON THURSDAY. This replaces every earlier limit. Earl wants your usage spent: work until the usage runs out.
  Never slow down, shorten a job or skip rows to save usage. When it runs out mid-job, the next run continues from the last saved row.
- Work in lanes. If you can run jobs side by side, run one job from each lane at once, in the order shown. If you cannot, take them in the order on this page.
  LANE 1 (hockey players): P, Q, N. LANE 2 (all sports): F, S, K. LANE 3 (hockey teams): R.
- Save at least every 25 rows, so that nothing is lost when the usage runs out.

## The questions used by jobs P, Q and N
Each row says a player did not play from `game_claimed_missed` on, and that his last game before it was `last_played`. Some rows are wrong on purpose:
he played that night. For every row: what is the EARLIEST day you can show the public knew he would be out?
1. Sort by player and open each player's page once. One page answers all his rows. If the name opens the wrong person, use the hockey player's page.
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

## JOB T: terms check (about 10 pages, do it first)
DONE 2026-12-29: five of five forbid it. Do not repeat it. Earl decides about the daily jobs.

## JOB F: find pages we are ALLOWED to read (lane 2, first)
We lost our daily hockey injury page because its terms forbid it. For each need below, check up to 8 free public pages that need no login. For each page read the
site's terms and its robots.txt, then look at the page once.
Needs: (1) NHL injuries, daily, all teams. (2) NHL line combinations and starting goalies. (3) NBA expected lineups and who is out. (4) NBA referees of the day.
(5) NFL practice reports and inactives. (6) MLB probable pitchers and starting lineups. (7) MLB home-plate umpire of the day. (8) MLB injured list.
(9) past NHL injury or line-up records, any season. (10) past NBA starting lineups with the time they were announced.
One row per page: need, site, page_url, terms_url, terms_say (ALLOWED, FORBIDDEN or NOT_STATED), terms_sentence (exact words), robots_say, login_needed,
updates_how_often, shows_time_posted (true or false), fields_shown, old_days_reachable (true or false), checked_at_utc.
File: sources/allowed-pages-2026-12.jsonl. Do not collect any data from these pages. Then write in STATUS.md, for each need, the best page whose terms do not forbid it.

## JOB P: hockey skaters out THIS season (87 rows, about 75 players)
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_nhl_184/MUSE_NHL_NOW_ROWS.csv
Folder: backfill/nhl/absences/. File: job-p-2026-27.jsonl.
Check after the first 20 ids: if fewer than 6 are CONFIRMED with a first_date, stop job P, say what was missing, and go to job Q.


## JOB Q: hockey GOALIES out, this season and the last four (454 rows, about 99 goalies)
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_nhl_184/MUSE_GOALIE_ROWS.csv
A goalie can be healthy and on the bench. Then the page usually says nothing: that is NOT_FOUND, not CLAIM_WRONG.
Folder: backfill/nhl/goalie-absences/. One file per season, newest first: job-q-2026-27.jsonl, job-q-2025-26.jsonl, job-q-2024-25.jsonl, job-q-2023-24.jsonl,
job-q-2022-23.jsonl.
Check after 2026-27 and 2025-26: if fewer than 25 percent of their rows are CONFIRMED, stop job Q and go to job N.

## JOB N: hockey skaters out, the last four seasons (576 rows)
Rows: https://raw.githubusercontent.com/eignacio1/prediction-market-bot/main/12_EXPLORATORY/muse_nhl_184/MUSE_NHL_ROWS.csv
Do the 20 rows with part = A first: part-a.jsonl. If 8 or more are CONFIRMED with a first_date, go on to part B. If fewer, stop job N and say what was missing.
Folder: backfill/nhl/absences/. Files, newest season first: part-b-2025-26.jsonl, part-b-2024-25.jsonl, part-b-2023-24.jsonl, part-b-2022-23.jsonl.
Reuse the pages you already read in job P.

## JOB K: every coach who changed during a season (about 60 pages)
For NFL, NBA, NHL and MLB, seasons 2016 to now: every head coach or manager who left while the season was being played.
Start from each season's own Wikipedia page (section "Coaching changes" or "Managerial changes"); use the coach's page only for a missing date.
One row each: sport, season, team, outgoing_coach, last_game_coached, announced_date, how (fired, resigned, health, other), incoming_coach, interim (true or
false), first_game_new_coach, quote (25 words at most), page_url, cite_title, cite_publisher, cite_date, fetched_at_utc.
Folder: backfill/all/coach-changes/. One file per sport: nfl.jsonl, nba.jsonl, nhl.jsonl, mlb.jsonl. No off-season changes. A season with none gets a line in
STATUS.md, not a row. Second read: every fifth row.

## JOB S: every suspension, all four sports, 2016 to now (lane 2)
Sources: Wikipedia's season pages for NHL suspensions and fines, and its lists of NFL, NBA and MLB suspensions, plus each season's own page.
One row per suspended player or coach: sport, season, player, team, incident_date, announced_date, first_game_missed, games, reason, appealed (true or false),
games_after_appeal, page_url, cite_title, cite_publisher, cite_date, fetched_at_utc. Fines alone get no row. No date on the page: null.
Folder: backfill/all/suspensions/. One file per sport and season, newest first. After each file: rows, rows with an announced_date. Second read: every eighth row.

## JOB R: every NHL trade and mid-season move, 2018-19 to now (lane 3)
Source: Wikipedia's page of NHL transactions for each season. One row per PLAYER who moved (not per trade): season, date, player, position if shown, from_team,
to_team, how (trade, waivers, signed, recalled, assigned, retired), page_url, cite_title, cite_publisher, cite_date, fetched_at_utc. Draft picks get no row.
Folder: backfill/nhl/moves/. One file per season, newest first. After each file: rows, rows with a date. Second read: every tenth row.
