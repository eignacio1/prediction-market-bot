# Muse — Monday 2026-11-30 message (FINAL, SW-10, 2026-11-30 17:20 PT)

Checked live before writing (scripts/muse_check.py + MUSE_MONDAY_CHECKLIST, archive read through the gh API):
- origin master = db67d497 (11-25 06:43Z), a descendant of the restore ab9951c3. 0 commits since (Muse out of usage, then git transport broken).
- 3,913 unclaimed vs the 500 floor. 4 OPEN items under "For Earl's Monday message".
- Capacity: 28,298 files, 184 over 50 MB, 157 over 90 MB, largest 99.2 MB (GitHub rejects >100 MB). 178 of them are NHL splits (MoneyPuck family); 6 are NBA (3 defense-dashboard seasons, 3 splits).
- STATUS.md is 9.4 MB (23,462 lines).
- data_offload_install NOT installed (registry paused; box not GREEN), so the retire list stays out. MoneyPuck is paused instead (capacity).
Not checked: whether Earl added the GitHub token; Muse's local repo state; snapshot timing (no snapshot since 11-25); source failures; usage %.

---

Muse — from Earl. One message for the week. Do these in order.

1. GITHUB ACCESS (first, before any other job). I added a fine-grained token (eignacio1/sports-intel-archive only, Contents read/write) to your Secure Vault. Switch the remote to https://github.com/eignacio1/sports-intel-archive.git using that token. Do not touch the SSH setting or the wrapper. Then: git fetch, confirm origin master is db67d497 or a descendant, DROP your local repair commit 804e69e3 (the restore ab9951c3 is already on origin), rebase any other unpushed local work onto origin master and push it. Reply in STATUS with: fetch OK, push OK, master HEAD SHA, and how many local commits you pushed. If fetch or push fails, stop every job except snapshots, write BLOCKED: git transport in STATUS, and do not keep retrying.

2. MASS-DELETE GUARD (every job, permanent). Before any commit, count files the staged tree deletes. More than 5 deleted files = refuse to commit, write BLOCKED: mass delete in STATUS. Never force-push.

3. USAGE. Last week's allowance lasted about 24 hours. This week: at most 15 queue jobs running at once. Snapshots always run first. No mass rewrites of job files mid-week. Every HEARTBEAT line gets your usage % if you can see it. If usage passes 70% before Friday, run snapshots only until the reset.

4. FILE SIZE (GitHub rejects files over 100 MB; 157 archive files are already over 90 MB, largest 99.2 MB). Rules from now on: no file you write may exceed 45 MB; split bigger outputs into numbered parts (C-XXXX.part1.claims.jsonl, part2, ...). Never append to or rewrite any existing file over 45 MB. PAUSE the MoneyPuck family (C-922..C-1101, C-1378..C-1751, C-2138, C-3516..C-4347): claim no more of it; the bot will take it over with its own scraper. Mark unclaimed rows PAUSED (bot scraper) in QUEUE.md, don't delete them.

5. STATUS.md is 9.4 MB. Move every section older than 7 days into STATUS_ARCHIVE_2026-11.md (verbatim, same repo), keep STATUS.md to the last 7 days plus "For Earl's Monday message". From now on roll it weekly, every Tuesday.

6. RULINGS on the 4 open items:
   a. BOS/BUF (C-1807 / C-1808): C-1808 (7 columns per game, the family's standard shape) stands as BOS. Mark C-1807 SUPERSEDED by C-1808. Re-record BUF under a fresh chunk id.
   b. DEN/DET id collision (C-1783 / C-1784): DEN stands. Rebuild DET from its saved transcription under a fresh chunk id with new ids; mark C-1784 SUPERSEDED. Fix the cause: every record id carries its chunk token (e.g. -c1784-), so parallel runs can never take the same numbers, and extend tools/validate_claims.py to check id uniqueness across the whole corpus, not just one file.
   c. C-1815 and C-1816 (ids say col- but the data is DET / EDM and correct): leave both standing with a note in CLAIMS.md. Fix the builder so the token comes from the QUEUE row, never from a copied builder.
   d. Collisions in general: before writing, check that the team / subject you recorded matches the QUEUE row. A mismatch = BLOCKED, not DONE.

7. LINEUPS + REFS (C-2042..C-2131): resume, at most 2 of those runs at a time (they are per-game browser pages and jammed the browser last week).

8. NEW FAMILY, first in claim order after snapshots: NBA team shot zones, point in time. For each NBA season 2015-16 through 2025-26, per team: shot attempts and FG% by zone (restricted area, paint non-RA, mid-range, left/right corner 3, above-break 3), both for the team's own shots and for opponents' shots (defense), from NBA.com stats (free). Season totals plus the same table as of each month end. One chunk per team-season. This feeds the bot's NBA matchup engine, which has no zone data today. Files stay under 45 MB.

9. SNAPSHOTS. Every snapshot job checks that day's schedule first and writes NO SLATE on a dark day instead of nothing. Last snapshot of the day must land after the last game's lineups / goalies are confirmed.

10. Reply in STATUS by Tuesday 12:00 PT: steps 1-5 done (with the master SHA and the number of files over 45 MB you touched: should be 0), the 4 rulings applied, and the shot-zone family placed with its chunk range.
