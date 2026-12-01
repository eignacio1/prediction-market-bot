# Muse — Monday 2026-12-07 message (send AFTER 20:52 PT, when the usage period resets)

**Why this exists (W78).** Two weeks running, Muse spent its whole weekly budget in about half a day and went dark for six days.

**Measured 12-01 from archive commits:** the period reset 11-30 20:52 PT, and Muse was out by 12-01 ~10:00 PT. In that window it ran
101 jobs: 83 queue, 9 snapshot, 9 ticket. **One week's budget ≈ 100 runs.** The schedule was ~200 runs/day.

**The plan: about 11 runs a day, ~80 a week, 20% kept in reserve.**

| What | Runs / week |
|---|---|
| Daily snapshots: 5 kept slots × 7 days | 35 |
| NFL inactives on game days only (Thu 15:45, Sun 08:30, Sun 11:30, Mon 15:45 PT) | 4–5 |
| Backfill (queue): 5 a day | 35 |
| Tickets | 0 (backlog empty) |
| **Total** | **~75–80** |

**The backstop.** Every queue run reads the period's run counter first and exits if 35 queue runs have already run this period. Snapshot
runs never check it, so backfill can't starve snapshots.

**Check Tuesday 12-08 9 AM PT** (window, scheduled): runs since the reset ≤ 14, the snapshots landed, and HEARTBEAT shows the counter.

## The message (paste as-is)

```
Muse - from Earl. You ran out of tokens two weeks in a row, about 13 hours into the period each time: 101 runs (83 queue, 9 snapshot,
9 ticket) used the whole week. From tonight the budget is about 80 runs a week. Do all of this now, before any other work, and confirm
each item in STATUS.md with your final job table:

1. JOBS. Disable every scheduled job, then enable exactly these:
   - snapshots, daily: NHL goalies 14:00 PT; NBA lineups 16:00 PT; NBA refs 10:00 PT; NHL refs 10:00 PT; KofSports NHL closes 09:00 PT.
   - NFL inactives, game days only: Thu 15:45, Sun 08:30, Sun 11:30, Mon 15:45 PT.
   - queue backfill: 5 jobs a day, spread out (e.g. 01:00, 06:00, 11:00, 17:00, 22:00 PT).
   - tickets: none (backlog is empty).
   Delete or disable everything else (the other ~150 queue jobs, extra snapshot slots, ticket jobs).
2. BACKSTOP. Keep a run counter for the current period in HEARTBEAT.md (period starts Monday 20:52 PT): one line per run with
   time, job, type. The first step of every queue job: if 35 or more queue runs are already counted this period, write one line and stop.
   Snapshot jobs never check the counter.
3. CHEAPER RUNS. Move every STATUS.md entry older than 7 days to STATUS_ARCHIVE_2026-12.md and keep it that way weekly; runs read only
   STATUS.md. The picker reads QUEUE.md and CLAIMS.md only for the family it claims from, not the whole file. Stop writing
   CLAIMS_live_verify files (7 MB each); record the count and the master SHA in one line instead.
4. LEFTOVERS. List any CLAIM with no DONE (runs cut off on Dec 1); they are reclaimable by the next queue run. Check C-5875: its CLAIM
   says LAL, QUEUE says MIA; fix whichever is wrong.
5. Claim order stays: snapshots first, then NBA team shot zones (C-5800..C-6129), then the rest. Standing rules from 11-23 and 11-30 stand.

Confirm with: the job table (name, time, type), the counter line, the STATUS size before and after, and the leftover list.
```

## If it says it can't do one of these

- **It can't disable jobs:** have it set each extra job to exit at step one (the counter check), and list them.
- **It can't keep a counter:** the job table alone has to hold the line. Check Tuesday.
