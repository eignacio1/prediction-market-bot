# W181.7 SPEC: the news, from announced to priced

Claimed 2026-12-25. Written before any code.

## Expert sheet

- Discipline: sports news operations (a bookmaker's injury desk) plus data pipeline monitoring. Terms: announced, at source, in repo, on server, priced; freshness (age of newest item) and latency (announced to priced), measured apart.
- Method: follow one item end to end on time stamps and commit times; alarm on the newest NEWS ITEM's age against the first start, per sport and day.
- Rejected: alarm on a file, manifest or heartbeat existing. It reads "live" when the copy ran and carried nothing new (hockey injuries have never had a file).
- Evidence: stamps in the rows, git commit times, the private archive's commit times (read by commit date only), box readbacks. A replayed day proves the path, not that the box ran it.
- Reference class: scheduled-job pipelines on a free tier; GitHub documents that scheduled runs are delayed or dropped under load.
- Failures most likely here: the copy lands after the tip; a feed called live because a file exists; look-ahead (scratches read from a finished game have no publication time).
- Have: Muse NBA lineups, NFL inactives and practice, NHL goalies. Lack: NBA and NHL injury files. Proxy: NHL right-rail scratches, publication time unknown.
- Searched (10 min): vendor guidance only, no standard. [SportsData.io](https://sportsdata.io/help/refresh-rates-feeds-and-timing) suggests polling injuries every few minutes; [GitHub community](https://github.com/orgs/community/discussions/201738) reports delayed and dropped schedules, with `workflow_dispatch` as the workaround.

## What gets built

1. `CHAIN.md`: one row per sport and kind of news; first broken link marked. Window: 2026-12-11 to 12-25.
2. NHL scratches reader in `who_plays_nhl.py` behind `PM_NHL_SCRATCHES`, default OFF, OFF byte-identical (the file is live through team form). Rows carry `publication_time: unknown`, so they never pass an as-of filter by a guessed stamp.
3. NFL replay of two game days with `PM_NFL_AVAILABILITY` on, matched and unmatched names.
4. Copy job: the choice is made on measured lateness and cost; the new schedule ships commented out.
5. Alarm in `scripts/muse_freshness.py`: per sport and day, newest news item, age against first start, prices that used it. RED on a game day with no news two hours before the first start. Empty folder goes RED in a test.

No score, outcome or price of any game is used to choose or judge anything here. No install, no switch turned on.
