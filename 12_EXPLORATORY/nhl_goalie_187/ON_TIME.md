# News on time, the last ten evenings (W187.3 step 1)

Game counted when the file was on the server 20 minutes before its start. Server = repo landing + 5 min (deploy pull, `deploy/cron.conf`). Poller = Muse's write + 10 + 5 min, its slowest. Muse commit times are from the archive; landing times are git commit times on main. 12-19 to 12-21 landed together when the copy was first run by hand, so read 12-22 on as the timer's own record.

## NHL goalies

| Evening | Games | First start | Muse read | Muse wrote | Landed here | On time today | With poller |
|---|---|---|---|---|---|---|---|
| 2026-12-19 | 9 | 12-19 17:00Z | 12-19 21:57Z | 12-19 21:59Z | 12-21 23:41Z | 0 | 6 |
| 2026-12-20 | 9 | 12-20 13:00Z | 12-20 21:58Z | 12-20 22:00Z | 12-21 23:41Z | 0 | 5 |
| 2026-12-21 | 5 | 12-21 19:00Z | 12-21 21:59Z | 12-21 22:00Z | 12-21 23:41Z | 2 | 4 |
| 2026-12-22 | 11 | 12-23 00:00Z | 12-22 22:01Z | 12-22 22:02Z | 12-23 11:48Z | 0 | 11 |
| 2026-12-26 | 11 | 12-26 23:00Z | 12-26 21:59Z | 12-26 22:02Z | 12-27 02:54Z | 0 | 11 |
| 2026-12-27 | 7 | 12-27 20:00Z | 12-27 18:58Z | 12-27 18:59Z | 12-28 03:25Z | 0 | 7 |
| 2026-12-28 | 7 | 12-28 19:00Z | 12-28 17:59Z | 12-28 17:59Z | 12-29 04:59Z | 0 | 7 |
| 2026-12-29 | 11 | 12-30 00:00Z | 12-29 23:00Z | 12-29 23:03Z | never | 0 | 11 |

**NHL: today 2 of 70 games (3%), with the poller 62 of 70 (89%), ceiling at Muse's write 62 of 70.**

## NBA lineups

| Evening | Games | First start | Muse read | Muse wrote | Landed here | On time today | With poller |
|---|---|---|---|---|---|---|---|
| 2026-12-19 | 4 | 12-19 23:00Z | 12-19 23:27Z | 12-19 23:30Z | 12-23 21:01Z | 0 | 2 |
| 2026-12-20 | 10 | 12-20 20:00Z | no file | no file | never | 0 | 0 |
| 2026-12-21 | 10 | 12-22 00:00Z | 12-21 23:29Z | 12-21 23:30Z | 12-23 21:01Z | 0 | 7 |
| 2026-12-22 | 3 | 12-23 00:00Z | no file | no file | never | 0 | 0 |
| 2026-12-23 | 15 | 12-24 00:00Z | 12-23 23:26Z | 12-23 23:29Z | 12-24 03:44Z | 0 | 12 |
| 2026-12-25 | 5 | 12-25 17:00Z | 12-25 16:30Z | 12-25 16:32Z | 12-25 19:15Z | 3 | 4 |
| 2026-12-26 | 8 | 12-26 18:00Z | 12-26 17:31Z | 12-26 17:33Z | 12-27 02:54Z | 1 | 7 |
| 2026-12-27 | 12 | 12-27 20:30Z | 12-27 20:01Z | 12-27 20:06Z | 12-28 03:25Z | 0 | 11 |
| 2026-12-28 | 4 | 12-29 00:30Z | 12-28 23:28Z | 12-28 23:30Z | 12-29 04:59Z | 0 | 4 |
| 2026-12-29 | 9 | 12-30 00:00Z | 12-29 22:43Z | 12-29 22:45Z | 12-30 03:47Z | 0 | 9 |

**NBA: today 4 of 80 games (5%), with the poller 56 of 80 (70%), ceiling at Muse's write 66 of 80.**
