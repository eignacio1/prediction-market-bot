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
| Tickets | 1 (item 6: the open-item fixes, one run) |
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
   - tickets: ONE run this week, Tuesday 03:00 PT, for item 6. No recurring ticket job.
   Delete or disable everything else (the other ~150 queue jobs, extra snapshot slots, ticket jobs).
2. BACKSTOP. Keep a run counter for the current period in HEARTBEAT.md (period starts Monday 20:52 PT): one line per run with
   time, job, type. The first step of every queue job: if 35 or more queue runs are already counted this period, write one line and stop.
   Snapshot jobs never check the counter.
3. CHEAPER RUNS. Move every STATUS.md entry older than 7 days to STATUS_ARCHIVE_2026-12.md and keep it that way weekly; runs read only
   STATUS.md. The picker reads QUEUE.md and CLAIMS.md only for the family it claims from, not the whole file. Stop writing
   CLAIMS_live_verify files (7 MB each); record the count and the master SHA in one line instead.
4. LEFTOVERS. List any CLAIM with no DONE (runs cut off on Dec 1); they are reclaimable by the next queue run.
5. Claim order stays: snapshots first, then NBA team shot zones (C-5800..C-6129), then the rest. Standing rules from 11-23 and 11-30 stand.
6. RULINGS on all 7 open items in "For Earl's Monday message" (do them in the one ticket run; values are never edited, only labels and
   ids, and every change gets a CLAIMS.md line):
   a. Wrong-team / collision rule (C-5875, C-1807/C-1808 BOS/BUF, C-1783/C-1784 DEN/DET): the chunk whose data matches its QUEUE team
      stands. The other is marked SUPERSEDED with a pointer and re-queued for its QUEUE team under a fresh id. If both files hold the
      same team, keep the one with more fields per game as that team's record (C-1808's 7 per game over C-1807's 3 for BOS).
   b. Id defects (C-1815, C-1816, C-5846, C-5882 slug): data is right, ids are wrong. Rewrite the ids in place to the chunk's own token
      and the family's slug (above-break-3). Ids only. Duplicate ids across files break the bot's intake, so this is not cosmetic.
   c. Shot-zones month-end tables: season totals first (the current order). Month-end tables are queued AFTER all season totals are
      DONE, current season and last season only. Do not start them this week.
   Move all 7 to the resolved record with today's ruling once done.

Confirm with: the job table (name, time, type), the counter line, the STATUS size before and after, the leftover list, and item 6
item by item.
```

## If it says it can't do one of these

- **It can't disable jobs:** have it set each extra job to exit at step one (the counter check), and list them.
- **It can't keep a counter:** the job table alone has to hold the line. Check Tuesday.

## Window notes (SW-10, 12-07 15:30 PT, checklist run)
- Checked: open items (7 in STATUS "For Earl's Monday message"; the first draft ruled only C-5875 -> fixed: item 6 rules all 7), supply
  (4,151 never-claimed, floor 500 met), STATUS.md size (1.32 MB: item 3 archives it), last commit 12-01 18:51Z (dark since, expected).
- After Muse confirms its new job table, update scripts/muse_check.py's snapshot slot times to the new schedule (NHL goalies 14:00,
  NBA lineups 16:00, refs 10:00, closes 09:00 PT); today's SNAPSHOT LATE alarms are the old slots plus the dark week.
- Not checked: this week's slate calendar per snapshot (NBA Cup knockout dates), page-read load per family, whether 16:00 PT NBA lineups
  lands after West Coast confirmed starters (late tips are missed; 7 PM ET games are covered).
