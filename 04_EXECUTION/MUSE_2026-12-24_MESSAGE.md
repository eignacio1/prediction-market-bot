Muse, from Earl. New work for tonight through the Monday reset (Dec 28, 8:50 PM PT). The approved Dec 23-28 snapshot schedule stays, with the changes below. Snapshots always go first.

STOP THESE
1. Stop the nightly ticket runs. No more NBA rebounding splits or other QUEUE claims this week. Finish or release C-2545 first. The "never let the queue run dry" rule is off until I say so.
2. Cancel the three NHL lines jobs (Dec 26, 27, 28). Keep the NHL injuries jobs.

ADD THESE: NBA lineups, extra reads (9 runs)
Games start at different times on these days, so one read leaves the later games unconfirmed.
- Dec 25: 11:00 AM, 1:30 PM, 4:30 PM, 7:00 PM PT
- Dec 26: 2:30 PM, 4:30 PM PT
- Dec 27: 2:30 PM, 5:00 PM PT
- Dec 28: 5:30 PM PT
Same page and same row format as your lineups job. Write each read as the next version of that day's file (-v2, -v3 and so on). Only include games that have not started. Never change an earlier file.

JOB L: PAST BETTING LINES (start tonight, one run at a time, never within 45 minutes of a snapshot)
Goal: the closing spread and total for every regular-season game. NBA first: 2022-23, 2023-24, 2024-25, 2025-26. Then NHL, same four seasons (moneyline and total).

Step 1. Look for one free file.
Search Kaggle, GitHub and Hugging Face for an NBA file with the closing spread and total for any of those seasons. It must be free, need no login, and have a licence that allows reuse. If you find one, download it, save it under Step 4's folder with its source and licence, and do Step 3 on it. Spend at most 15 page reads here.

Step 2. If there is no file, use Covers team pages.
- First read Covers' terms of use and robots.txt. If either one forbids automated collection, stop Job L, write BLOCKED in STATUS with the sentence you found, and go to Job T. Do not work around it.
- Page: https://www.covers.com/sport/basketball/nba/teams/main/houston-rockets with the season picker set to the season.
- Copy the Regular Season table only: Date, VS, Score, ATS, O/U.

Step 3. Proof, before any bulk run.
- Copy Houston 2025-26. Then copy one opponent Houston played that season.
- For every game the two teams played each other, check three things: same date, same total, and the spread is the same number with the opposite sign.
- Count the Houston rows. A full season is 82.
- If any check fails, stop, write what failed in STATUS, and go to Job T. If all pass, continue without waiting for me.

Step 4. Bulk.
- 30 teams x 4 seasons. One run = one season. Newest season first.
- Path: backfill/nba/lines/lines-2025-26.jsonl, one file per season. For hockey: backfill/nhl/lines/.
- One row per team per game: season, date (YYYY-MM-DD), team, opponent, home_or_away, team_score, opp_score, spread, spread_result, total, total_result, source_url, fetched_at_utc.
- For hockey, the column headed ATS holds the moneyline. Save it as moneyline, and leave spread null.
- Copy what the page shows. If a cell is blank, write null. Never work one out or fill one in.
- The page does not say these are closing numbers. Put this in the source card: "label not stated on page".
- After each season, write one STATUS line: rows, teams done, games where the two teams' rows disagree, page reads.
- At most 140 page reads per season. Stop after NHL 2025-26 and tell me. The other hockey seasons wait for my Monday message.

JOB T: NBA TRANSACTIONS (after Job L is done or blocked)
- Source: https://www.nba.com/players/transactions. If it does not go back that far, stop at what it shows and say so.
- Trades, signings and waivers, July 1 2022 to today. One run per season.
- Path: backfill/nba/transactions/transactions-2025-26.jsonl.
- One row per player moved: date, player, from_team, to_team, type (as the page says it), text (copied), source_url, fetched_at_utc.

RULES
- Nothing from Job L or Job T goes in L3-snapshots. The bot treats that folder as written before the game.
- A page that blocks you or fails twice: stop that job, write BLOCKED, move on. No workarounds, no other site unless it is named here.
- New run cap: 60 for the week. If any snapshot is skipped for credit, stop Jobs L and T for the week.

Reply with: the updated job list with times, the new cap, and the result of Job L Step 1. Then start.
