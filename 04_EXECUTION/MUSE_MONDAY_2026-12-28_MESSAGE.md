Muse, from Earl. The plan for Tuesday Dec 29 through Monday Jan 4 (next reset 8:50 PM PT Jan 4). It replaces last week's schedule. Tonight's snapshots stay as they are. All times PT. Good work last week: every quarterback false start I planted was caught.

SNAPSHOTS COME FIRST. Same pages, same row formats, same folders as last week.

1. NHL injuries: daily, 8:45 AM.
2. NBA referees: daily, 9:30 AM.
3. NHL goalies: daily, 3:00 PM. On any day with a game before 3:30 PM, add a read at 10:00 AM (on Thu Dec 31 and Sat Jan 2, 8:15 AM if a game starts before 11:00 AM).
4. NBA lineups. Games start all day this week, so the times change by day:
- Tue Dec 29: 2:45 PM, 5:45 PM
- Wed Dec 30: 2:45 PM, 4:45 PM
- Thu Dec 31: 8:50 AM, 10:45 AM, 1:45 PM, 3:30 PM
- Fri Jan 1: 12:45 PM, 3:15 PM, 5:15 PM
- Sat Jan 2: 8:50 AM, 12:45 PM, 2:45 PM, 4:45 PM
- Sun Jan 3: 12:45 PM, 2:45 PM
- Mon Jan 4: 2:45 PM, 4:45 PM
Each read is the next version of that day's file (-v2, -v3). Only games that have not started. Never change an earlier file.
5. NFL practice and injury reports, 4:00 PM: Tue Dec 29 (Ravens and Bengals only), Wed Dec 30, Thu Dec 31, Fri Jan 1, Sat Jan 2 (Texans and Packers only). On Thu Dec 31 do it right after the inactives.
6. NFL inactives. A row written after kickoff is no use to me. Read at the first time, then read again 25 minutes later only for teams that had not posted:
- Thu Dec 31: 3:50 PM (Ravens at Bengals)
- Sun Jan 3: 8:35 AM (10:00 AM games), 11:40 AM (1:05 and 1:25 PM games), 3:55 PM (Eagles at 49ers)
- Mon Jan 4: 3:50 PM (Texans at Packers)
7. NFL starters resting: Wed Dec 30 and Sat Jan 2, 6:30 PM. Same rows as Dec 28. Quotes about Week 17 or Week 18 only, copied, never inferred.

STOP: NFL roles runs, NHL lines, and ticket or QUEUE claims. The queue stays off until I say so.

THE BIG JOBS. Start all of this TONIGHT. Do not wait for the reset, and carry straight on through it. Jobs C, G and H use different sites, so run them side by side.

JOB C: quarterback changes, seasons 2021 back to 2016, same rules as Part B. Then a second read of every Part C row whose id divides by 8, without opening your first files (second-read-c.jsonl). Then Part T: try 5 rows, and if the API works do them all.

JOB G: PAST STARTING GOALIES. You did 2025-26 (backfill/nhl/goalies/). Do the same for 2024-25, then 2023-24, then 2022-23. Same Daily Faceoff date pages, same row format, one file per date with games, regular season and playoffs.
- Proof first: 5 dates in November 2024. Every game that day must be there, with both goalies, the status word and the time it was posted. If the old pages show no status or no time, stop, tell me what they do show, and skip to Job H.
- About 200 dates a season. After each season: dates done, dates failed, games, share Confirmed, share with a posted time.

JOB H: PAST HOCKEY INJURY REPORTS. This is the big one. We have no record of who was listed out before any past game.
- Source: the Internet Archive's saved copies of the page you read every morning, https://www.cbssports.com/nhl/injuries/. Read the Archive's and CBS's terms first. If either forbids this, stop Job H and write the sentence you found.
- Step 1, the count: use the Archive's own list of saved copies. For each season 2025-26, 2024-25, 2023-24, 2022-23, tell me how many days from October 1 to June 30 have at least one copy. If every season is under 60 days, stop and tell me.
- Step 2, proof: 5 days in January 2026. Send me the row count for each.
- Step 3, bulk: newest season first. For each day use the last copy saved before 2:00 PM PT. No copy that day: skip it, never borrow another day's.
- Copy every player on the page. One row each: capture_utc (the Archive's own timestamp), page_date, team, player, position, updated (as shown), injury, status (exact words), archive_url, fetched_at_utc.
- Path: backfill/nhl/injuries/injuries-2025-26.jsonl, one file per season.
- One request at a time with a pause. If the Archive says slow down, wait as long as it says. Fails twice: skip that day and list it.
- After each season: days done, days with no copy, rows, players per day.

HOW FAR TO GO. Finish Job C first if you must choose, then H, then G. Read up to 900 pages for C, G and H together by Thursday Dec 31, 6:00 PM. Then send me your page count and stop those three until I answer with my usage number. I expect to say keep going.

RULES
- New run cap: 65 for the week. Jobs C, G and H do not count toward it.
- A snapshot always goes first: save, do it on time, then carry straight on. The 45-minute gap is gone. If a snapshot is skipped or late, stop the big jobs and tell me.
- None of C, G or H goes in L3-snapshots. Never fill in or guess a value.
- A page that blocks you or fails twice: write BLOCKED in STATUS.md and move on. No workarounds.
- If two jobs land at the same time, the one whose game starts first goes first.

Reply with the full job list and times, so I can see nothing is missing. Then start.
