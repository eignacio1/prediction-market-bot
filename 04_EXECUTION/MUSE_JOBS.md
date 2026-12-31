# Muse job board

From Earl. This page is the one list of Muse's work. It is kept up to date for you. Great work overnight: board 9 is done and its football rows were checked against known answers. This board is much bigger on purpose.
Board version: 17 (2026-12-30, 7:15 PM PT): one small job added, QB, for the first free lane; do it before anything else. Version 16: baseball goes LAST, it is not dropped. Do the NBA, NFL and NHL parts of every job first; then the MLB parts, from your own files, Wikipedia and Wikidata only; then W6. The rest is as in version 14.
Version 14 (3:40 PM PT): Version 13 told you not to fill the time. That was our mistake: there is a lot to do and it matters.
You have collected more than we can use, because most of your files cannot be joined to our own data yet. This board joins them: ids, dates and one plain sheet for every file.
Jobs T and S keep running on their own times and come first. Everything else goes to jobs W1 to W9, ten lanes at once.
Finished job texts (I, K, E, M, J, O, N2, R) were moved off this page; their files stay as they are.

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
   LANE 1:  W1 for the NBA, then W1 for the NHL
   LANE 2:  W1 for the NFL
   LANE 3:  W7 for the NBA, then the NFL and NHL
   LANE 4:  W2, first half of the folders by name
   LANE 5:  W2, second half of the folders by name
   LANE 6:  W3 for the NBA, then the NHL
   LANE 7:  W3 for the NFL
   LANE 8:  W4 for the NFL and NBA
   LANE 9:  W4 for the NHL
   LANE 10: W5 (NHL first, MLB last)
   When every NBA, NFL and NHL part is taken: the MLB parts of W1, W3, W4 and W7, then W6.
   A lane with nothing left takes the next free one of: W7 (one sport a lane), W8, W9 (one sport a lane).
   W3, W4, W7 use ids from W1. If W1 for that sport is not done, leave the id null, go on, and fill it in a new file at the end.
   If your system does not allow ten background runs, run as many as it allows and write the number in STATUS.md. If a site answers "too many requests", drop
   to six lanes, wait as long as it says, and write that too.
2. When a job ends, write `BOARD JOB <letter> DONE` with its numbers, read this page again, and start the next one in that lane. Never wait for a message.
   A lane that is empty takes the next unfinished item of any other lane.
3. If you stop in the middle, write `BOARD JOB <letter> PAUSED at <last id>`. The next run continues there. Never start a job over.
4. A job that fails its own check is written `BOARD JOB <letter> STOPPED: <reason>`. Go on.
5. Open only the files a job names. Do not browse the rest of this repo. Never write to it.
6. If nothing is left, write `BOARD EMPTY <time>` and check this page again at your next two-hour run. More work is added here within the day.
7. Every job with a letter that is not on this page (all but S and T) is finished or cancelled. Do not touch them.

## Rules for every job
- Source: your own files, Wikipedia, and any other page a job names (Wikidata in W1, the two pages of job T). Nothing else. Do not open NHL.com, team sites, ESPN, CBS or any news site, also not through a link.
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

## JOB QB: when did the public know who starts? (8 rows, about 12 pages; first free lane; again every Tuesday and Friday through February 14 with the rows then listed here)
Each row says a team changed its quarterback. Open both players' Wikipedia pages and the team's 2026 season page. Find the EARLIEST exact date shown for the news that the new man starts
(or that the old one is out). Do not open the footnotes; copy their date. No date shown: first_date null. Never guess a day.
- id N2026-17-NO, season 2026, week 17, game_date 2027-01-03, kickoff_et 13:00, team NO, opponent ATL, qb_before Spencer Rattler, qb_claimed Tyler Shough
- id N2026-17-NE, season 2026, week 17, game_date 2027-01-03, kickoff_et 20:20, team NE, opponent DEN, qb_before Tommy DeVito, qb_claimed Drake Maye
- id N2026-17-PIT, season 2026, week 17, game_date 2027-01-03, kickoff_et 13:00, team PIT, opponent TEN, qb_before Will Howard, qb_claimed Drew Allar
- id N2026-17-PHI, season 2026, week 17, game_date 2027-01-03, kickoff_et 16:25, team PHI, opponent SF, qb_before Joe Milton III, qb_claimed Tanner McKee
- id N2026-18-PIT, season 2026, week 18, game_date 2027-01-10, kickoff_et 13:00, team PIT, opponent BAL, qb_before Will Howard, qb_claimed Drew Allar
- id N2026-18-NE, season 2026, week 18, game_date 2027-01-10, kickoff_et 13:00, team NE, opponent MIA, qb_before Tommy DeVito, qb_claimed Drake Maye
- id N2026-18-NO, season 2026, week 18, game_date 2027-01-10, kickoff_et 13:00, team NO, opponent TB, qb_before Spencer Rattler, qb_claimed Tyler Shough
- id N2026-18-PHI, season 2026, week 18, game_date 2027-01-10, kickoff_et 13:00, team PHI, opponent NYG, qb_before Joe Milton III, qb_claimed Tanner McKee
Save in backfill/nfl/qb-changes/2026-w17-w18.jsonl, one line a row, with these keys: id, verdict (CONFIRMED, CLAIM_WRONG, NOT_FOUND, NOT_REACHED), who_started, first_date, later_date, same_day, reason, quote,
cite_title, cite_publisher, cite_date, page_url, fetched_at_utc.

## JOB W1: one id card for every player, coach and team (about 15,000 people)
Everyone named in your own files: player-style, injury-history, moves, career-tables, before-the-league, college, qb-changes, long-absences, goalies, lineups, coaches.
For each Wikipedia page you already saved, ask Wikidata (www.wikidata.org, free and open, CC0) for the ids on that person's item. Use its query service or its
API, many people a request, one request at a time a lane, with a clear User-Agent. If it answers "too many requests", wait as long as it says.
players-<sport>.jsonl: sport, name, other_spellings (every way your own files write him), page_url, wikidata_id, birth_date, position, nba_id, nhl_id, mlb_id, nfl_gsis_id, espn_id,
reference_site_id (the sports-reference id), fetched_at_utc. An id that is not there is null. Never work out an id from a name.
clashes.jsonl: every name shared by two people in one sport, with both rows, and every person whose birth date differs between Wikipedia and Wikidata.
teams.jsonl: every team since 2015: sport, name as each of your files writes it, abbreviation, city, first_season, last_season, wikidata_id.
Folder: backfill/all/id-cards/. Check after the first 100 players of each sport: write how many have that league's id. Under 40: go on, and say so in STATUS.md.
Second read: every fiftieth player.

## JOB W2: one sheet for every group of files you ever made (about 6,000 files, no web)
A "group" is every file with the same columns and the same subject. Leave out provenance/ and picker-provenance/. One row a group in backfill/all/file-sheets/sheets.jsonl:
folder, file pattern, number of files, rows in all, sport, seasons covered, columns (exact names), one_row_is (a player, a team, a game, a player in a game, an official, a sentence),
key columns, time_column (the column that says WHEN the fact was public, or null), kind (KNOWN_BEFORE_GAME, KNOWN_AFTER_GAME, SEASON_TOTAL, DEFINITION, SOURCE_CARD),
season_total_covers (if a season total: from and to), share_empty for each column, source sites, first and last fetched_at_utc, one example row copied exactly without any quote.
problems.jsonl: files that do not open, have different columns from the rest of their group, repeat rows, or have a date outside their season.
Be strict with kind: a table made at the end of a season is SEASON_TOTAL even if it has a date. Second read: every tenth group, by another lane.

## JOB W3: who was out, from when, and when it was known (from your own files, no web)
Turn the sentences of injury-history, changes, long-absences, suspensions, qb-changes and availability into one line for every absence, newest season first.
backfill/all/absence-spells/<sport>-<season>.jsonl: person page_url and id (W1), team, reason, body_part, out_from, known_on (the earliest exact day any row shows), returned_on,
season_ended (yes, no, null), expected_time_out (as first written), source_rows (file name and row number of every row used), rows_disagree (yes, no) and what they disagree on.
Exact days only; a month or "early in the season" goes to out_from_text and the date stays null. Two rows are the same absence only if player, body part and season agree and the
dates fit; if unsure keep two lines and set maybe_same true. Never pick a date to settle a disagreement: keep both. Second read: every twentieth line.

## JOB W4: which team he was on, and who coached, on any day since 2015 (from your own files, no web)
backfill/all/rosters-by-date/<sport>.jsonl: person id and page_url, team, from, to, how (drafted, traded, signed, waived, claimed, sent_down, called_up, retired), source_rows.
backfill/all/coaches-by-date/<sport>.jsonl: team, role (head coach, manager, coordinator, play caller), person, from, to, interim (yes, no), source_rows.
A gap or an overlap is not repaired: write it in gaps.jsonl. Check: pick 50 rows of your NBA lineup files and 50 of your quarterback files and see if the team agrees; write the number.
Second read: every twentieth person.

## JOB W5: what a team was playing for, day by day, 2015 to now, all four leagues
From your team-seasons rows and each season's own pages on Wikipedia ("2023-24 NHL season", "2023 Major League Baseball season", and the conference or division pages they link to).
backfill/all/stakes/<sport>.jsonl: season, team, event (clinched_playoffs, clinched_division, clinched_first_place, eliminated, draft_order_locked), date, sentence, page_url, fetched_at_utc.
NHL and MLB first: our models have this for the NBA and NFL and lack it for those two. One row a team and season with event null if no page says. Second read: every tenth row.

## JOB W6 (last): baseball 2027, what is new (about 250 pages; repeat every ten days until March 20)
For all 30 teams: manager and coaches, players in and out since the 2026 season ended with exact dates, home park for 2027 and any change to its walls, surface, roof or location, spring
home, players expected to miss Opening Day as written, and rule changes for 2027. One file a subject in backfill/mlb/season-2027/. Keep what changed since the last run in changes.jsonl.

## JOB W7: how he plays, as tags (from your own player-style files, no web)
backfill/all/style-tags/<sport>.jsonl: one row for each tag: person id, page_url, tag, the exact words that carry it (12 at most), source_row, cite_date.
A tag is given only when the words are in the sentence. NBA: rim protector, three-point shooter, ball handler, screener, post scorer, isolation scorer, switch defender, rebounder, passer,
sixth man. NFL: deep threat, slot, possession receiver, blocking, receiving back, power back, scrambler, pocket passer, pass rusher, run stopper, press corner, zone corner. NHL: power forward,
playmaker, sniper, two-way, shutdown, offensive defenceman, enforcer, puck-moving, butterfly goalie. MLB: power hitter, contact hitter, base stealer, groundball, flyball, strikeout pitcher, command,
closer, defensive specialist, platoon. If a sentence says he is NOT that, no tag. Players with nothing get one row with tag null. Second read: every twentieth player.

## JOB W8: check of W1 by another route
Every person in W1 without his league's id: look at his Wikipedia page's "External links" for the link to his league page and copy the id from the address, without opening it.
Save in backfill/all/id-cards/from-links-<sport>.jsonl. Then compare with every id W1 found on 500 random people a sport and write how many differ.

## JOB W9: who plays like whom by coach (from your own files, no web)
For every row of coaches/<sport>/style.jsonl: add team, season and the coach's days on that team from W4. backfill/all/coach-style-by-date/<sport>.jsonl. Rows that fit no team or season: null.

## JOB S: what changed on current players' pages since you read them (about 4,000 pages a week; lanes 6 to 10)
Job I read every current player once. Read again, and save ONLY rows that are new or changed, in job I's columns plus "previous" (the old text, or null).
Order: 1. the NFL teams still able to reach the playoffs. 2. all NBA. 3. all NHL. Skip MLB until February. Compare the page's last-changed date first and skip pages that did not change.
Files: backfill/all/injury-history/changes-<sport>-<date>.jsonl. NBA and NFL again every three days; NHL weekly. Second read: every twentieth changed page.

## JOB T: record WHEN lineups and goalies become public (daily, both pages already in standing order B; replaces the two read times there)
On every day with games read each page every 30 minutes from 2:30 PM to 6:30 PM PT, and on days with an earlier first game also every 30 minutes for the two hours before it.
Nine reads a page a day at most. One lane for each page. Same folders, file names and columns as standing order B. Save a new version (-v2, -v3) ONLY when a row changed.
The first read (2:30 PM) is always saved. Write every read, also an unchanged one, as one line in backfill/all/sources/read-log-<date>.jsonl: page, read_at_utc, changed (yes, no), games_listed.
Only games that have not started. If a page asks you to slow down, blocks you or changes its terms: stop that page and write BLOCKED.
