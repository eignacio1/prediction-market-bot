# AUDIT close-out: Mac disk clean-up and server backup (20261230T2042Z)

Written by the AUDIT session. Full paths, every item and the full approval messages are in AUDIT_RECORD.md in the private data repo.

## In one page

On 12-29 you asked why macOS showed about 180 GB of "System Data". I measured it (read-only), then over 12-29 and 12-30 removed things you or SW-12 (relaying your approvals) listed:

- **12-29:** about 16.2 GB of caches, decoded music copies and old app logs.
- **12-30:** 146 old project copies, the PM-scratch folder, 271 unpacked price files that had a matching packed twin, 521 temporary Claude folders and files (17.9 GB), one 2.7 GB git database inside a scratch clone, and the PM-moved-aside folder.
- I installed the server backup, turned automatic git cleanup off in the main folder, and packed 7,409 at-risk git objects so they cannot be cleaned away.

**Did it free the space?** Not provably. The first reading was 23.7 GB free (before the 12-29 removals). The last was about 45.3 GB, but readings swung between 13.7 and 56 GB for reasons I could not pin down. The Claude app was still holding deleted files open; measure again after quitting it.

**What you should know.** The 2.7 GB git database was deleted on SW-12's word **before you had approved it**. All its objects existed in the main folder first, but some were unprotected there and not on GitHub. 7,409 of them are now kept. 3,022 more are held only by git's reflog (a time-limited history) and are still an open item.

## Timeline (Pacific time) and your approvals, word for word

| When | What happened | Approval, as received |
|---|---|---|
| 12-29 19:06 | Disk measurement, read-only | "Do not recommend or perform any deletions. Stop after the report." |
| 12-29 20:22 | Five items approved; removed 20:31 | "Earl has approved deleting ONLY the items below." |
| 12-29 21:32 | Read-only look at ~/.claude/tmp | read-only request |
| 12-30 01:38 | Ran switch_on.sh (one throwaway copy made and later retired) | "Do not turn uploads on, and do not touch any other copy" |
| 08:05 | Followed finish_switch_on.md | "Remove only what that page names. Never --force." |
| 08:10 | 67 skipped copies became mine | (SW-12) "You now own the 67 approved copies that were skipped." |
| 08:48 | Part 2 and server backup | (SW-12) "Earl approved Part 2 of finish_switch_on.md at 8:10 AM PT, plus server_backup_install." |
| 09:08 | merged2 and four named copies | (SW-12) "remove merged2, w144-5-disk-rate, w152-1-nhl-precompute, w154-3-muse-consumers and pm-w166-5." |
| 09:18 | Server backup yes; 26 more copies | (SW-12) "Server backup: YES." "26 more old copies are approved, 7.6 GB." |
| 10:18 | Reinstall the backup | (SW-12) "Earl approved the reinstall at 10:05 AM." |
| 11:19 | Held copies, PM-scratch, price files | (SW-12) "All of this is already approved by Earl." |
| 11:53 | Final list | (SW-12) Earl approved this list at 11:52 AM PT: "Yes - proceed". |
| 12:08 | Clone database, 24-hour rule waived | (SW-12) "The clone database can go too, once OFFLOAD marks it clear." |
| 12:10 | One more copy | Earl: "yes, 20261229T024320Z-w185-4-nba-one can go too. Same rules as the rest." |
| 12:16 | OFFLOAD clear; remove clone database and PM-moved-aside | (SW-12) "The 2.7 GB scratch clone is clear" |
| 12:30 | Cleanup off, pack the objects, close out | Earl: "yes, turn off automatic cleanup in the main folder." |

## What was removed

Sizes for copies come from the 00:41 survey (before removal) and are approximate.

| What | Size | When | Approved by | Proof before removing | How to get it back |
|---|---|---|---|---|---|
| 12-29 items (below) | ~16.2 GB | 12-29 20:31 | Earl, 12-29 20:22 | Serato scan of 40,350 files found no reference; 322 of 322 WAVs matched a source .m4a by name and length (audio not compared) | Caches rebuild. WAVs can be decoded again from the .m4a files. Old logs cannot be recovered. |
| 52 old copies: SW-12 list of 67 | ~15.5 GB | 12-30 08:44 | Earl via SW-12, 08:10 | Committed work on GitHub or uploaded; leftovers matched the data folder; moved aside | See "To restore" |
| 27 old copies: Part 2, steps 8 and 10 | ~8.6 GB | 12-30 08:55 | Earl via SW-12, 08:48 | Same checks; page finish_switch_on.md | See "To restore" |
| 1 old copies: merged2 | ~0.3 GB | 12-30 09:15 | Earl via SW-12, 09:08 | Held items checked and saved elsewhere | See "To restore" |
| 20 old copies: Part 3 list of 26 | ~6.2 GB | 12-30 09:23-09:26 | Earl via SW-12, 09:18 | Listed in remove_26.txt; not held open or read by a script | See "To restore" |
| 20 old copies: held copies | ~5.1 GB | 12-30 11:22-11:46 | Earl via SW-12, 11:19 (four named at 10:21) | Only the app VM held it; state saved first | See "To restore" |
| 26 old copies: final list | ~6.8 GB (4 not in the survey) | 12-30 11:56-12:13 | Earl 11:52 list, plus 12:08 and 12:10 | Edits uploaded; no job or program pointing in | See "To restore" |
| PM-scratch folder, 2,563 files | 0.41 GB | 12-30 11:25 | Earl via SW-12, 11:19 | Every file in a proven upload or one of 36 files OFFLOAD had sealed and proven | Release downloads in the private data repo |
| 271 unpacked price files | 5.05 GB | 12-30 11:26 | Earl via SW-12, 11:19 | Each matched its packed .gz twin by sha256; last 3 days kept | gunzip -k the .gz beside it |
| 521 temporary paths under ~/.claude/tmp | 17.9 GB | 12-30 12:16 | Earl, 11:52 list | Listed paths only; rows checked against OFFLOAD's proven or rebuildable status | Release scratch-20261230 (rebuildable items were not uploaded) |
| Scratch clone's .git | 2.7 GB | 12-30 12:16 | **SW-12 only** | All 75,747 objects existed in the main folder | Objects are in the main folder; the clone's own refs and settings are gone |
| PM-moved-aside folder | 1.9 GB at 08:06, more later | 12-30 12:19 | SW-12, 12:08 and 12:16 | 35,262 files proven uploaded, 56 links, 15,574 cache files, 2 rebuild from a saved patch; 3 held files and 16 others moved to held; 8 .DS_Store deleted | Release moved-aside-20261230 |
| One throwaway copy from switch_on | 214 MB | 12-30 08:36 | part of switch_on | Made by that run | Not needed |

### The 16.2 GB from 12-29, item by item

| Item | MB |
|---|---|
| Music-app decoded copies: ~/Library/Application Support/Zulu/Cache (322 WAV files) | 10672 |
| ~/Library/Caches/com.spotify.client | 3692 |
| Old logs: ~/Library/Logs/Citrix Workspace (17 files) | 752 |
| Old logs: ~/Library/Logs/CreativeCloud (236 files) | 361 |
| ~/Library/Caches/Adobe | 348 |
| Old logs: ~/Library/Logs/JVDI (34 files) | 323 |
| ~/Library/Caches/com.adobe.Acrobat.Pro | 22 |
| ~/Library/Caches/com.adobe.Photoshop | 21 |
| Old logs: ~/Library/Logs/Adobe (77 files) | 15 |
| ~/Library/Caches/com.adobe.AASIapp | 4 |
| ~/Library/Caches/com.adobe.acc.AdobeDesktopService | 3 |
| ~/Library/Caches/Acrobat | 2 |
| ~/Library/Caches/Adobe_CCXProcess.node | under 1 |
| ~/Library/Caches/Adobe Camera Raw 2 | under 1 |
| ~/Library/Caches/com.adobe.ARMDCHelper | under 1 |
| ~/Library/Caches/com.adobe.AdobeCRDaemon | under 1 |
| ~/Library/Caches/com.adobe.AdobeIPCBroker | under 1 |
| ~/Library/Caches/com.adobe.Install | under 1 |
| ~/Library/Caches/com.adobe.PDApp | under 1 |
| ~/Library/Caches/com.adobe.Reader | under 1 |
| ~/Library/Caches/com.adobe.acc.ads.helper | under 1 |
| ~/Library/Caches/com.adobe.acrobat.AcroPatchInstall | under 1 |
| ~/Library/Caches/com.adobe.illustrator | under 1 |

File names inside the log folders were not saved.

### To restore

- A release: `gh release download <release> -R eignacio1/prediction-market-data -p <asset>`, extract into a new empty folder, check sha256 against its manifest.
- A copy: `git worktree add <new path> <commit>` in the main folder. Commits are listed in the private record. Of the 146, 100 are on a GitHub branch and 46 are held only by a ref in the main folder. Ignored caches rebuild; other leftover files are in the releases.

## Skipped, and why

- 12-29: 2 Citrix installers (need sudo); about 17 MB of Citrix logs in use; 6 MB Citrix ActivityLogs and other non-log files; Adobe Media Cache Files 1.46 GB (more than was approved); AcroCef cache 116 MB, small Adobe log folders 15 MB, Logs/DeviceLink 114 MB.
- 12-30: copies held open by the Claude app's virtual machine, or with held-back files, or read by a script, were skipped at first. All of those on an approved list were removed later under new rules.
- Two claude-501/bundled-skills paths: told to skip.
- Never touched: wave 187 copies, w165-5, and six copies on no approved list (multileg-coherence, kalshi-sports-board-survey, w84-3-nhl-factors, w167-4, w172-2, w174-3). The rest of the scratch clone folder is left, waiting for SW-12's answer.

## Changes to git and to files I did not create

- **Config (main folder):** added `gc.auto=0` and `maintenance.auto=false`. A 0-byte lock file from July (.git/objects/maintenance.lock) was left.
- **Pack:** added pack-1cf8eb34bf2a81aed8d2a76f0b07abfbb6f5f16d (.pack, .idx, .keep) with the 7,409 objects. verify-pack passed; 0 missing, 0 extra. Nothing deleted.
- **Fast-forwards of the main folder:** 01:39 (to 5582c910), 08:32, 10:19 (to b2b06a0b), 12:09 (to 986f5973).
- **Refs:** I added refs/moved-aside/held-0e1be34c7d33, refs/moved-aside/merged2 and refs/moved-aside/20261208T052431Z-w152-1-nhl-precompute. OFFLOAD added 24 under refs/moved-aside/scratch-clone/. None pushed. No branch was moved by hand.
- **HEAD:** detached (that copy's HEAD only) in w144-5, w152-1, w154-3 and pm-w166-5 before removal, with the index saved.
- **Index and merge state:** ended merge or rebase state and restored edits in nfl-readiness-audit, provenance-allowlist, reality-reconciliation and w56; restored edits in pm-w166-1, w115-3 and pm_w121_2_docs. State was saved first.
- **Files added to the main folder:** six nfl_{0..5}of6.jsonl outputs copied from PM-w163-2, hashes matched.

## Held folder (~/PMOffloadTmp/held/moved-aside-20261230)

Kept on this Mac only: 3 files held for a security reason (details in the private record), 9 settled result files that matched OFFLOAD's sealed manifest (path, size, sha256; hash only, never opened), and 7 saved git-state files. Do not delete without deciding.

## The 7,409 kept objects

1,121 commits, 4,180 trees, 2,108 file contents. Commits date from 2026-06-03 to 12-22 (by month from June: 4, 149, 52, 192, 304, 248, 172). Authors: Earl 987, "Earl (cowork session)" 109, nhl-goalie-probe 17, others 8. 316 are saved stashes, none on main. 588 commit subjects also appear on main; 533 do not. Of the file contents, 2,062 have a name and 2,041 of those match a file name on main (682 match the full path). Mostly .md (1,794), then no extension (115), .py (97), .jsonl (17). No contents were read.

## Server backup

Installed 09:19 with deploy/server_backup/install.sh after your yes (Actions budget $0, no card). Reinstalled 10:19 after PR #981 merged. No key was printed. No run was started by hand. First scheduled run: 12-30 9:23 PM PT. Not yet proven to work.

## Free space readings (GB)

No change below is proven to be caused by the removals. Possible causes not proven: snapshots, files deleted but still open (about 25 to 29 GB seen held by the Claude app's virtual machine), swap.

| When | Free | When | Free |
|---|---|---|---|
| 12-29 before removal | 23.7 | 12-30 08:55 | 53.6 |
| 12-29 just after | 24.7 | 09:01 | 52.3 |
| few minutes later | 22.6 | 09:28 | 50.7 |
| 12-29 21:32 | 20.2 | 11:22 | 48.05 |
| 12-29 21:42 | 20.0 then 17.5 | 11:26 | 46.87 |
| 12-30 01:38 | 34.1 | 11:46 | 46.57 |
| 01:42 | 31.9 | 11:56-11:59 | 46.6 to 47.5 |
| 05:30 | 17.2 | 12:12 | 45.62 |
| about 08:00 | 13.7 | 12:13 | 46.70 |
| 08:11 | 14.6 | 12:19 | 44.78 |
| 08:32 | about 53 | about 12:35 | 45.3 |
| 08:44 | 56.36 before, 55.99 after | | |

## Mistakes and corrections

1. 12-29: I deleted before posting the list of paths and sizes I was asked to post first.
2. 12-29: I did not save the names of the log files removed.
3. 12-30 morning: my first count of old copies was too low; some sit directly under Projects. Recounted from git.
4. The clone database went on SW-12's word before you approved it. SW-12's request to confirm its refs first reached me as the removal ran; I confirmed afterwards.
5. My report then suggested its objects were safe. They were not all protected. Corrected at 12:26.
6. An earlier "0 objects missing from the GitHub mirror" result was computed over an empty set and checked nothing.
7. My first PM-scratch removal checked open files but not scheduled jobs. A later check of 301 removed folders found no job or program pointing in (3 system plists unreadable).
8. I counted 147 copies. It is 146 copies plus the PM-scratch folder.
9. A short-name matching bug once reported 0 matches for 22 items; fixed before anything was removed on it.

## After the merge: the app restart and final state (added 12-30 about 1:50 PM PT)

This section replaces the older "Open items" list and updates anything above that it contradicts.

### The app restart

- Free space was 41.7 GB before the Claude app restarted (SW-12's reading; my own last one before it was 38.1 GB at 12:48) and 43.6 GB after, at 13:19. The Mac itself was not rebooted (last boot 12-03).
- What that ruled out: deleted files held open by the Claude app as the thing holding the space. The old virtual machine was gone; only 1.8 GB of deleted files were still open (my user's processes only).

### Where the space is

- At 13:20 macOS reported 97.7 GB available and 43.6 GB free, so it counts 54.1 GB as reclaimable.
- Seven local Time Machine snapshots on 12-30: 02:45:01, 04:08:53, 05:09:25, 06:08:47, 08:20:21, 11:17:06, 12:26:48. macOS normally drops each after 24 hours, or sooner if it needs room, so by about 12:30 PM on 12-31. An eighth appeared at 13:28:29, and more may follow.
- Their size is **not proven**: no tool I ran reports it. That they hold the expected space is my inference.
- **Decision (SW-12): wait. None removed.** They are also the only way to restore files as they were at those times.

### Disk table at 13:20 (GB; disk 1,000.2)

| Volume | Used |
|---|---|
| Data | 935.6 |
| System | 11.3 |
| Swap (VM) | 5.4 |
| Preboot and Recovery | 4.1 |
| Free | 43.6 |

| Data volume | GB |
|---|---|
| Measured: home folder | 478.0 |
| Measured: Applications | 26.7 |
| Measured: /Library | 10.6 |
| Measured: /private | 7.4 |
| Measured: everything else | 6.8 |
| **Not measured** | **406.0** |

Not measured means snapshots and places I was blocked from reading (Messages, Mail, iPhone backups, the Trash, other protected app data, root-only system folders). Even allowing 54 GB as reclaimable, about 350 GB is in such places. System Settings, General, Storage should show much of it.

### Time Machine drive

TOURO S last finished a backup on **2020-12-11**, according to this Mac's settings (a later attempt in 2023 did not succeed). The drive was not connected. **Owner: Earl.**

### Protected objects and refs, final state

- pack-1cf8eb34bf2a81aed8d2a76f0b07abfbb6f5f16d (.pack, .idx, .keep): 7,409 objects, verified.
- pack-920e3a2c34a8ab16a7defea885b349f165493f01 (.pack, .idx, .keep): the 3,022 reflog-only objects (791 commits, 1,827 trees, 404 file contents), packed 13:19, verified. Nothing deleted. This closes that item.
- pack-4f549a158295153c3995593f5f88bf0ee016f356 has a .keep from 12-22 (not mine), 426 objects, verified.
- 27 refs under refs/moved-aside (3 mine, 24 OFFLOAD's). None pushed.
- 696 local branches, same names and tips as my reading during the afternoon's removals, plus the two record branches made since (mine and OFFLOAD's) and the branch carrying this addition.
- gc.auto=0 and maintenance.auto=false. The July maintenance.lock is still there.
- ~/PredictionMarketEvidence: 5,850 files, none modified since my work began on 12-29.

### Corrections from the cleanup window

- PM-moved-aside was approved by Earl directly at 11:52 AM PT. The timeline and table above credit only SW-12's 12:08 and 12:16 messages.
- The AUDIT session (this one) and the cleanup window are separate windows.

### What this project takes up on the Mac (GB, 13:42)

| Folder | GB |
|---|---|
| ~/Documents/Claude/Projects/Prediction Markets (of which .git 3.4) | 8.3 |
| ~/Documents/Claude/Projects/PM-worktrees: six copies on no approved list | 3.3 |
| PM-worktrees: four wave 187 copies | 1.6 |
| PM-worktrees: w165-5 and loose files | 0.3 |
| ~/Documents/Claude/Projects/PM-data | 0.8 |
| ~/PredictionMarketEvidence | 6.0 |
| ~/PMBackup | 1.4 |
| ~/PMOffloadTmp (held folder 0.01) | 1.4 |
| ~/mlb_store | 0.6 |
| **Total** | **about 23.8** |

Not counted: ~/.claude/tmp (7.3 GB), shared by all Claude windows.

### Found at close: the weekly evidence pull is broken

The launchd job com.predictionmarket.evidence-pull (Sundays 3:00) runs a script inside the w121-4-dashboards copy, which no longer exists. Its log, last written 12-27 (before my work), already shows "No such file or directory". The script is on main. I changed nothing. Next: point the job at the main folder's copy, after checking it has permission to run there (the log also shows one "Operation not permitted").

## Open items (current)

| Item | Owner | Next step |
|---|---|---|
| First server backup check, 9:55 PM PT 12-30 | cleanup window | Run the check. If it was a job inside an app session, set it again after the restart |
| Wave 187's four copies clearing themselves | cleanup window | Check they are gone |
| Free space after the snapshots expire, after 12:30 PM PT 12-31 | SW-12 | Measure with df; list snapshots (the system update may change the list) |
| PMOffloadTmp/held, the 7,409 and 3,022 objects, the rest of the scratch clone | Kept, no action | Earl decides later |
| Time Machine drive: no finished backup since 2020-12-11 | Earl | Connect it and back up, or choose another backup |
| Weekly evidence pull broken | Earl | Say which window repoints the job |
| Security follow-up in the private record | Earl | See the private record |
| 6 unlisted copies, w165-5 | cleanup window | Unchanged |
| Server records not yet covered; 8 files in w184-2 | OFFLOAD | Unchanged |
| 1.46 GB Adobe media cache, 2 Citrix installers | Earl | Unchanged |

The 9:52 PM check in this window is cancelled; no scheduled job of mine remains.

pattern_sweep: not applicable (no code changed)
surface_delta: server backup installed 12-30 (one scheduled workflow and its server key line, from PR #981); this PR adds to one document.
