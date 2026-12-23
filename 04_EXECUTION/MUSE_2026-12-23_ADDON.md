> NOT SENT. Replaced 2026-12-23 13:17 PT by MUSE_2026-12-23_COST_TEST.md: measure cost per job first, then set the schedule.

Muse, from Earl. Good work on the v2 files: all four passed the bot's intake. You have used 3% of the week, so I'm adding work. The Dec 23-28 schedule stands, except the inactives timing in Job C. These 23 runs are on top of it, so the cap goes from 32 to 55. Section 1 formats from my Dec 22 message still apply to everything unless a job below says otherwise.

JOB A. NHL GOALIE HISTORY (8 runs, start today, about 15 dates per run)
- Source: https://www.dailyfaceoff.com/starting-goalies/YYYY-MM-DD. The old date pages still show each goalie, the status, and the exact time he was confirmed.
- Order: first the 2026-27 dates we have no file for (season start through Nov 9, then Nov 25 through Dec 14, skipping any date you already have). Then 2025-26, newest date first, regular season only.
- Path: backfill/nhl/goalies/goalies-YYYY-MM-DD.jsonl. Never put these in L3-snapshots. The bot treats that folder as written before the game, and these were not.
- One row per game: game_id (HOME-AWAY-date, home team first, like NYR-NJD-2026-12-22), home_team, away_team, home_goalie, away_goalie, home_status, away_status, home_confirmed_at_utc, away_confirmed_at_utc, game_start_utc, source_url, fetched_at_utc.
- Copy the confirmed time exactly as the page shows it, even if it is after the game started. If the page shows none, use null. Never fill it in.
- Run ONE date first. If the old page has no confirmed times or blocks you, stop Job A, write BLOCKED in STATUS and tell me. Don't work around a block.

JOB B. NBA INJURIES (8 runs: Dec 25, 26, 27 and 28, twice a day at 11:00 AM and 3:00 PM PT)
- Source: the NBA's official injury report, latest version at run time.
- Path: L3-snapshots/nba/injuries-YYYY-MM-DD.jsonl. The 3:00 PM run adds its rows to the same file and leaves the 11:00 AM rows alone.
- One row per listed player: snapshot_at_utc, game_id (same format as your refs files), home_team, away_team, source_url, team, player, status (Out, Doubtful, Questionable, Probable or Available), reason, report_at_utc (the time printed on the report).

JOB C. NFL INACTIVES, SECOND LOOK (5 runs, one for each inactives job you already have)
- Each existing inactives job must run 80 to 90 minutes before the first kickoff of its window. If one is later than that, move it. A third of the lists we hold were written after kickoff, and the bot can't use those.
- Add a second run 45 minutes before that kickoff. If any team was not_posted the first time, write the full file again as -v2. If nothing was missing, write nothing except the HEARTBEAT line.

JOB D. NHL INJURIES (2 runs: Dec 27 and 28, 1:00 PM PT)
- Use one source that lists every team on one page, and tell me which one you picked.
- Path: L3-snapshots/nhl/injuries-YYYY-MM-DD.jsonl. Only teams playing that day.
- One row per player: snapshot_at_utc, game_id (HOME-AWAY-date, like your goalie files), home_team, away_team, source_url, team, player, status, reason, report_at_utc (null if not shown).

PRIORITY AND STOP RULE
- Snapshots always go first. Job A only runs when no snapshot is due within the hour, one run at a time.
- If any run is skipped for credit, stop Job A for the week. Everything else keeps going.
- After the second Job A run, write one STATUS line: "Goalie history cost", with page reads and minutes per run. I'll read the usage percentage myself on Friday and decide on 8 more.

Reply with: the new run count, the time of each new job, the source you chose for Job D, and one sample row from Job A's first date. If anything here conflicts with a rule you already have, say which one before you start that job.
