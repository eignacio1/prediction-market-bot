# Muse — Monday 2026-12-07 message (send AFTER 20:52 PT, when the usage period resets)

**Why this exists (W78).** Two weeks running, Muse spent its whole weekly budget in about half a day and went dark for six days.

**Measured 12-01 from archive commits:** the period reset 11-30 20:52 PT, and Muse was out by 12-01 ~10:00 PT. In that window it ran
101 jobs: 83 queue, 9 snapshot, 9 ticket. **One week's budget ≈ 100 runs.** The schedule was ~200 runs/day.

**The plan (SW-11 revision): about 12 runs a day, ~83 a week, ~17% kept in reserve, and cheaper runs (no charter fetch, short STATUS entries, archived STATUS).**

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

## The message (paste as-is) — SW-11 revision, 2026-12-07 ~18:20 PT (supersedes SW-10's text; audited)

```
Muse - from Earl. Two weeks running you ran out of usage about 13 hours into the week: 101 runs used the whole budget, and every run read a 1.3 MB STATUS.md and fetched the charter first. This week has to last until next Monday 20:52 PT. Do items 1-6 tonight, in this one run, in order. Items 1-3 come before anything else; if you can only finish some, finish those. Item 7 waits for Tuesday's ticket run.

1. STOP FIRST. Disable every scheduled job you have, right now, before reading any other file.

2. JOBS. Enable exactly these and nothing else (about 83 runs a week):
   - Snapshots, daily: KofSports NHL closes 09:00 PT; NBA refs 10:00 PT; NHL refs 10:00 PT; NHL goalies 14:00 PT; NBA lineups 16:00 PT and
     again 18:45 PT (late tips).
   - NFL inactives, game days only: Thu 15:45, Sun 08:30, Sun 12:00, Sun 15:55, Mon 15:45 PT.
   - Queue backfill: 5 a day, spread out: 01:00, 06:00, 11:00, 17:00, 22:00 PT.
   - Tickets: ONE run this week, Tuesday 03:00 PT, for item 7. No recurring ticket job.
   Every other job (the ~150 queue jobs, extra snapshot slots, ticket jobs) stays disabled or is deleted.

3. LIMITS, checked as the FIRST step of every job. "Today" means the Pacific-time calendar date.
   - Keep a run log in HEARTBEAT.md for this week (the week starts Monday 20:52 PT): one short line per run with time, job and type.
     Start a fresh log each Monday and move the old one to HEARTBEAT_ARCHIVE.md.
   - A queue job stops (writes one line, does nothing else) if 5 queue runs are already logged today, or 35 this week.
   - Any job except a snapshot stops if 15 runs of any type are already logged today.
   - A snapshot job stops if its file for today's slot already exists (no duplicate snapshots). NFL inactives count as snapshots.
   - If you ever see a low-usage or out-of-usage notice: disable all queue jobs at once and keep only the snapshot jobs.

4. CHEAPER RUNS.
   - No job fetches a web page or file for instructions at its start (no charter fetch, no TO_MUSE.md). Your instructions are this message
     and the standing rules already in your repo. Only my messages direct the work.
   - Tonight, by script and verbatim: move every STATUS.md entry older than 7 days into STATUS_ARCHIVE_2026-12.md, EXCEPT the "For Earl's
     Monday message" section, which stays in STATUS.md. Do the same every Monday. Runs read only STATUS.md.
   - Each run writes at most 5 short lines to STATUS.md; details go in that run's provenance folder. Two exceptions: tonight's
     confirmation and Tuesday's ticket-run confirmation.
   - The picker reads only the QUEUE.md and CLAIMS.md rows for the family it claims from, not the whole files (use a script).
   - Stop writing CLAIMS_live_verify files (7 MB each); write the count and the master SHA in one line instead.

5. LEFTOVERS. By script, list any CLAIM with no DONE (runs cut off on Dec 1). The next queue run may reclaim them.

6. CLAIM ORDER. Snapshots always come first. Then NBA team shot zones, season totals only (C-5800..C-6129): 2024-25 first, then 2023-24,
   then the other seasons, until every team-season is DONE. Then the rest in queue order. The standing rules from 11-23 and 11-30 stand:
   unclaimed never under 500; never re-verify DONE chunks while unclaimed chunks exist; never stop on a ruling (file it and keep working).

7. RULINGS on every open item under "For Earl's Monday message", in the Tuesday 03:00 PT ticket run, not tonight. Values are never edited
   and logs are append-only. A fix always makes a new chunk id: copy the held file, correct it, write it under the fresh id, and append a
   line to CLAIMS.md marking the old chunk SUPERSEDED with a pointer. An id fix needs no web re-read.
   a. C-5875: the file holds MIA 2023-24 data, matching QUEUE; only the claim line's prose said LAL. C-5875 stands. Append a CORRECTION
      line to CLAIMS.md saying so. Change nothing else.
   b. C-1807 / C-1808 (both hold Boston; Buffalo has nothing): copy C-1808's records (7 fields per game) under a fresh id as BOS. Mark both
      C-1807 and C-1808 SUPERSEDED. Re-queue BUF under a fresh id.
   c. C-1783 / C-1784 (DEN and DET reuse the same id block, so 951 ids appear in both files): records are kept as recorded. C-1783 (DEN)
      keeps its ids. Re-emit C-1784's DET records under a fresh chunk id with a fresh, unused id block, then mark C-1784 SUPERSEDED. Then add
      a cross-file id-uniqueness check to your validator gate: today it checks within one file only, which is how this got through.
   d. C-1815 (DET), C-1816 (EDM), C-5846 (MIL): data right, but the ids carry another chunk's team token. Re-emit each under a fresh chunk id
      with its own token (det-, edm-, mil-), then mark the old chunk SUPERSEDED.
   e. C-5882 (PHI): ids use "above-the-break-3" where the family uses "above-break-3". Re-emit under a fresh id with the family slug, and
      mark C-5882 SUPERSEDED.
   f. Shot-zone month-end tables: season totals first. Month-end tables are queued only after every season total is DONE, for the current
      season and last season only, as separate chunks. Do not start them this week.
   Then move every item to the resolved record with today's ruling.

Confirm tonight, directly under the STATUS.md header: (1) "all jobs disabled" with the time, (2) your new job table (name, time, type),
(3) the HEARTBEAT log's first line, (4) STATUS.md size before and after, (5) the leftover list. After Tuesday's ticket run, confirm item 7
item by item (a-f) with the new chunk ids.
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

## SW-11 revision notes (2026-12-07 ~18:20 PT) — checklist run against live STATUS.md, independent audit applied
- **Why revised:** (1) "stop every job" is now step 1, before any read, so a run that dies early still saves the week; (2) daily caps (5 queue,
  15 total, snapshots exempt) plus per-slot snapshot de-duplication, so no single day can burn the week; (3) every run fetched the charter
  and TO_MUSE.md at its start and wrote multi-KB STATUS paragraphs: both stopped; (4) rulings moved to Tuesday's ticket run.
- **Rulings corrected against live STATUS.md:** C-5875 is verified MIA data (STATUS ~line 3906-3914), so it stands with an appended
  CORRECTION line; DEN/DET (C-1783/4) is a duplicate-id problem, not wrong-team, so it gets a re-emit plus a cross-file id check in the
  gate; C-1807/8 BOS moves to a fresh id (C-1808's QUEUE row says BUF); every id fix is a re-emit under a fresh id, consistent with
  Muse's append-only / never-rename rules; C-5882 (filed OPEN under "Resolved record") is ruled too. 8 items ruled in all.
- **Slots changed (audit):** NFL inactives Sun 11:30 -> 12:00 (13:05 / 13:25 PT kickoffs post at 11:35 / 11:55) and a Sun 15:55 slot for
  the night game; NBA lineups second slot 18:45 PT for late tips. Budget: 42 snapshots + 5 inactives + 35 queue + 1 ticket = 83 / week;
  busiest day Sunday 14 (6 + 3 + 5).
- **Claim order:** shot zones 2024-25 first: W151.4 needs 2024-25 profiles to score the split on 2025-26 priced games.
- **After Muse confirms its table:** update scripts/muse_check.py slot times (NHL closes 09:00, refs 10:00, goalies 14:00, NBA lineups 16:00
  and 18:45, NFL Thu 15:45 / Sun 08:30, 12:00, 15:55 / Mon 15:45 PT).
- **Checks scheduled (SW-11 session):** 21:40 PT tonight (did it stop the jobs? an emergency paste for Earl if not) and Tue 09:00 PT budget.
- **Checked:** open items (live), supply (4,151 never-claimed per muse_check; floor 500 met), STATUS.md 1,321,584 bytes, last commit
  12-01 18:51Z, archive repo 2.2 GB (< 4 GB). **Not checked:** this week's NBA Cup knockout dates and any Saturday NFL game (slots are
  day-of-week; NO SLATE rule covers dark days), HEARTBEAT.md size, Muse's scheduler time zone (the message says PT throughout).
