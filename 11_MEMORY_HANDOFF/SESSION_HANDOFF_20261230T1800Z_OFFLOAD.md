# Session Handoff — 2026-12-30T18:00Z — OFFLOAD

<!-- session-meta
task_id: OFFLOAD
tier: STANDARD
timestamp: 2026-12-30T18:00:00Z
commit: 738a8845
one_line_summary: full record of the offload window: uploads with proof, removals with approvals, held items, restore commands
gg_touched: GG-2197
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: server records 0 second copies since 11-19 -> 1 proven (partial pull, see section 6)
pattern_sweep: n/a (no code change in this repo)
surface_delta: 0
-->

**Trigger:** block complete. Docs only. Full record, updated 12-30 about 12:45 PT.
**Private detail (full paths, manifests, held list):** `OFFLOAD_RECORD.md` in the private repo `eignacio1/prediction-market-data`.

## 1. Plain English

**Why.** The Mac was almost full, and a lot of the project existed only on that one machine: price history, research data, the 11-19 evidence backup, more than two thousand commits and some unsaved edits. Server records had no second copy since 11-19. Earl asked for a second home for all of it, proven, before anything was deleted.

**What I did.** Made a private GitHub store, uploaded the data in packs, and downloaded every pack back to check it matched. With Earl's two written approvals I removed 155 old copies of the project. I moved their loose files aside first. I copied the server records and past sessions' working files up too.

**What changed.** No original file in the main folder was changed or deleted. Nothing on the server was written or deleted. 155 old copies are gone from the Mac (their commits are still on GitHub or in the main folder). The cleanup window (AUDIT) later removed much more; that is its record, and section 4 says what I know of it.

**Where everything is now.** Private repo `eignacio1/prediction-market-data`, under Releases. The long list with full paths is `OFFLOAD_RECORD.md` there. A few things are on the Mac only: see sections 6 and 9.

**The honest limits.** The second server pull never finished. Five server files failed to copy. A full restore of everything has never been run, only examples. A handful of files were held back because a secret check flagged them.

## 2. Timeline (Pacific)

Earl's words are exact. Other lines come from this window's messages and tool log. SW-12 is the strategic window; AUDIT is the cleanup window.

| When | What happened |
|---|---|
| 12-29 18:07 | Earl: the OFFLOAD block, quoted below (Q1) |
| 18:08-18:30 | Private repo created; scan; git history mirrored |
| 18:59 | History secret scan flagged 24 items; price-archive upload started |
| 19:09 | Earl: "You've been running for 1 hour - please give me an update so I know what's going on". Reported 310 copies: 25 pass the removal checks (5.7 GB), 285 fail; the weekly evidence job on the Mac is broken (exit 127) |
| 19:11-19:42 | Price archive (5 parts) and mac-other uploaded and proven |
| 20:05 | First server pull started |
| 20:23 | Cleanup window: finish the step, delete nothing; six checks (evidence backup, price parts, coverage, a flagged script line, free space, restore test). GitHub request limit hit, reset 20:47 |
| 20:55 | Evidence uploaded; price parts proven |
| 21:04 | Stopped at the 3-hour limit with a report and three questions |
| 21:15 | Earl: answers (3-hour limit lifted, server records first until 8 AM) and approval Q2 |
| 21:16-21:39 | Removal round 1: 2 removed, 23 left because a process was inside them. Stopped once on the GitHub limit at 21:20 and rewritten |
| 21:18 | Earl away: "Take the safest option that deletes nothing" |
| 21:25 | Instructions on GitHub limits: one upload at a time, parts about 1.4 GB |
| 21:51 | Git history bundle uploaded |
| 22:01-23:01 | Paused: claude.ai usage limit, then resumed |
| 23:03-23:05 | Server check: ledger rows rotated, not lost |
| 12-30 00:21-00:41 | One flagged evidence file cleared and uploaded; leftover parts proven; 221 more copies pass, 64 fail |
| 01:38 | Earl: approval Q3 |
| 02:20-02:29 | Removal round 2: 153 removed, 67 left. A first dry run was too slow and I stopped my own task |
| 02:31-02:49 | Found 2,101 commits only on this Mac and edits in 13 copies; uploaded and proven |
| 03:49-06:35 | Server pull continued; Mac disk fell to about 14 GB |
| 08:14 | Earl: "How are we doing?" SW-12 8:30: pause packing, remove only proven temporary files, remove no more copies. Server read had run about 15 minutes past 8 AM |
| 08:48 | SW-12: upload the server records; no new server pull; hand off and stop |
| 09:24 | SW-12: settled/sealed files are sealed; compare by hash; mark the nine already in open packs |
| 09:47-10:04 | Server records uploaded, proven, one file restored; PR #983 opened |
| 10:19 | SW-12: "#983 is merged"; give past sessions' working files a second home |
| 11:10 | SW-12: wave 184-186 leftovers first |
| 11:32-11:35 | 184-186 proven; scratch parts matched; 10-line report; asked to delete my scan folder |
| 11:45-11:49 | SW-12 11:50 approved; scan folder deleted; checked 24 flagged git objects |
| 11:52 | (AUDIT) Earl approved AUDIT's final deletion list, 33.1 GB |
| 11:54 | Cleanup window: uploads checked; AUDIT deleting now; finish or stop |
| 12:08-12:12 | SW-12 "three yeses": pin refs, upload 8 NHL files, upload every unproven moved-aside file. Done and proven; three decision-log copies held |
| 12:09 | AUDIT: one w184 copy was removed before my hold message arrived; the 8 files also sit in the main folder |
| 12:16 | SW-12: "OFFLOAD is finished" with three more steps. Earl: "Oops stop". I moved and deleted nothing; AUDIT did those steps |
| 12:19 | AUDIT moved 19 files to the held folder, then removed PM-moved-aside |
| 12:18-13:00 | This record. Four restore examples run. At AUDIT's request (SW-12 12:35) compared 9 held sealed files by hash: all matched |

**Q1, 12-29 18:07:** "I approve creating the private GitHub repo eignacio1/prediction-market-data and uploading to it. I do NOT approve deleting anything yet. Part C waits for my words here."

**Q2, 12-29 21:15:** "I APPROVE removing the 25 PASS copies, except any with w78-4, w102-4, w128-3, w165-4, w800, w184, w185 or w186 in the name. Recheck each one right before removing it. Use `git worktree remove` only, never --force and never rm. If one fails the recheck or git refuses, leave it and list it. Nothing else is approved for deletion."

**Q3, 12-30 01:38:** "I APPROVE removing the 23 copies left from the 25, plus the 197 named in remove_row2.txt. Nothing else. I am asleep: do not stop to ask."

## 3. Uploads

Checked against GitHub at 12-30 12:39 PT: **84 assets, 8,730,996,279 bytes, 10 releases.** 36 file manifests (plus the one for the history bundle); mismatches in size, sha256 or missing proof: **0**.
Proof for each data pack: downloaded back and every file's sha256 matched its manifest (`PROOF.jsonl`; one git bundle is proven except one commit held on purpose). File counts in the proof can be lower than here where a pack holds links. Restore was tested by example (section 8), not in full.
Sealed packs: **7 packs, 132,144,541 bytes.** Not listed further.

| Release | Pack | Bytes | Files | Proof | Uploaded (PT) |
|---|---|---|---|---|---|
| mac-price-archive | mac-price-archive-part01.tar.gz | 190,917,493 | 440 | PROVEN | 12-29 19:00 |
| mac-price-archive | mac-price-archive-part02.tar.gz | 182,741,733 | 62 | PROVEN | 12-29 19:02 |
| mac-price-archive | mac-price-archive-part03.tar.gz | 185,328,929 | 28 | PROVEN | 12-29 19:05 |
| mac-price-archive | mac-price-archive-part04.tar.gz | 181,482,324 | 28 | PROVEN | 12-29 19:08 |
| mac-price-archive | mac-price-archive-part05.tar.gz | 114,887,840 | 14 | PROVEN | 12-29 19:10 |
| mac-other | mac-other-part01.tar.gz | 788,798,088 | 3152 | PROVEN | 12-29 19:38 |
| evidence-2026-11-19 | evidence-2026-11-19-part01.tar.gz | 188,561,601 | 86 | PROVEN | 12-29 20:49 |
| evidence-2026-11-19 | evidence-2026-11-19-part02.tar.gz | 502,475,655 | 5421 | PROVEN | 12-29 20:51 |
| evidence-2026-11-19 | evidence-2026-11-19-part03.tar.gz | 201,577,278 | 255 | PROVEN | 12-29 20:52 |
| evidence-2026-11-19 | evidence-2026-11-19-part04.tar.gz | 122,299,928 | 20 | PROVEN | 12-29 20:54 |
| evidence-2026-11-19 | evidence-2026-11-19-part05.tar.gz | 25,448,145 | 21 | PROVEN | 12-29 20:54 |
| git-everything | git-all.bundle | 164,520,778 | 9,979 commits, 1,085 refs | PROVEN except 5d0cb3e0b030, held back on purpose | 12-29 21:50 |
| mac-untracked | mac-untracked-part01.tar.gz | 269,466,541 | 3099 | PROVEN | 12-29 21:53 |
| mac-untracked | mac-untracked-part02.tar.gz | 568,122,585 | 24479 | PROVEN | 12-29 21:55 |
| copy-leftovers | copy-leftovers-part01.tar.gz | 527,816,226 | 72 | PROVEN | 12-29 22:00 |
| evidence-2026-11-19 | evidence-2026-11-19-part06.tar.gz | 41,226,934 | 1 | PROVEN | 12-30 00:21 |
| copy-leftovers | copy-leftovers-part02.tar.gz | 200,352,572 | 15722 | PROVEN | 12-30 00:28 |
| copy-leftovers | copy-leftovers-part03.tar.gz | 203,022,658 | 2076 | PROVEN | 12-30 00:29 |
| copy-leftovers | copy-leftovers-part04.tar.gz | 567,473,538 | 9696 | PROVEN | 12-30 00:31 |
| copy-leftovers | copy-leftovers-part05.tar.gz | 159,057,757 | 517 | PROVEN | 12-30 00:33 |
| git-everything | git-unsaved.bundle | 12,533,359 | 1,198 refs | PROVEN | 12-30 02:48 |
| git-everything | uncommitted-edits.tar.gz | 18,877,990 | 409 | PROVEN | 12-30 02:48 |
| server-records | server-records-part01.tar.gz | 1,376,835,453 | 23525 | PROVEN | 12-30 09:49 |
| leftovers-w184-186 | leftovers-w184-186-part01.tar.gz | 187,955,637 | 3786 | PROVEN | 12-30 11:15 |
| scratch-20261230 | scratch-20261230-part01.tar.gz | 234,305,986 | 2764 | PROVEN | 12-30 11:18 |
| scratch-20261230 | scratch-20261230-part02.tar.gz | 501,626,253 | 7282 | PROVEN | 12-30 11:21 |
| scratch-20261230 | scratch-20261230-part03.tar.gz | 131,898,727 | 1879 | PROVEN | 12-30 11:23 |
| scratch-20261230 | scratch-20261230-part04.tar.gz | 230,806,581 | 7764 | PROVEN | 12-30 11:24 |
| scratch-20261230 | scratch-20261230-part05.tar.gz | 214,298,026 | 1466 | PROVEN | 12-30 11:25 |
| scratch-20261230 | scratch-20261230-part06.tar.gz | 133,129,671 | 103 | PROVEN | 12-30 11:26 |
| scratch-20261230 | scratch-20261230-part07.tar.gz | 95,665,341 | 7139 | PROVEN | 12-30 11:26 |
| scratch-20261230 | scratch-git-objects.pack | 34,251,373 | 13,232 objects | PROVEN | 12-30 11:33 |
| moved-aside-20261230 | moved-aside-20261230-part01.tar.gz | 2,542,072 | 179 | PROVEN | 12-30 12:12 |

| Release | What is in it | Came from |
|---|---|---|
| mac-price-archive | price history files | main folder, exp_output/PRICE_ARCHIVE |
| mac-other | other research data that existed only on the Mac | PM-scratch and a few exp_output folders |
| evidence-2026-11-19 | the evidence backup last pulled 11-19 | ~/PredictionMarketEvidence |
| git-everything | the whole git history, the commits that were only on this Mac, and unsaved edits | main folder and 13 old copies |
| mac-untracked | data files in the main folder that git does not track | main folder, exp_output |
| copy-leftovers | loose files sitting in old copies | old copies of the project |
| server-records | copy of the server records | the server, pulled to ~/PMBackup |
| leftovers-w184-186 | loose files of the wave 184-186 copies | old copies of the project |
| scratch-20261230 | past sessions' working files | ~/.claude/tmp/claude-501 |
| moved-aside-20261230 | loose files I moved out of copies before removing them | ~/Documents/Claude/Projects/PM-moved-aside |

## 4. Every removal

Checked 12-30 12:39 PT: 155 copies listed as removed by this terminal, 155 of them absent from disk, 0 not on an approved list, 0 with a banned name. Round 2 approval covered 220 copies (23 + 197): 153 removed, 67 left. (The run log said 68 skipped; one row was a duplicate.)
Approvals: Q2 (round 1) and Q3 (round 2). "Where that commit is now" was checked against local refs.

| # | Copy | Last commit (date, id) | Where that commit is now | Round |
|---|---|---|---|---|
| 1 | tmp/claude-501/s/865551154586/scratchpad/fin | 2026-12-15 3e20c5c7208e | GitHub bot repo; local branch claim/w168-4 (+172) | round 1 |
| 2 | PM_w154_4_doc | 2026-12-09 417741aa7250 | GitHub bot repo; local branch claim/w168-4 (+203) | round 1 |
| 3 | PM-worktrees/20261016T053532Z-w78-3-nba-opening-night | 2026-10-15 3677ead1088f | GitHub bot repo; local branch w78-3-partb | round 2 |
| 4 | PM-worktrees/20261027T040207Z-w89-3-unpriced-screen | 2026-10-26 f9333d48f454 | GitHub bot repo; local branch session/20261027T040207Z-w89-3-unpriced-screen | round 2 |
| 5 | PM-worktrees/20261110T051528Z-w108-2-news-lag-prints | 2026-11-09 98eca18c6d17 | local branch session/20261110T051528Z-w108-2-news-lag-prints | round 2 |
| 6 | PM-worktrees/20261112T000259Z-w111-2-doctrine-conformance | 2026-11-11 a7cf44766654 | GitHub bot repo; local branch session/20261112T000259Z-w111-2-doctrine-conformance | round 2 |
| 7 | PM-worktrees/20261124T011321Z-w125-2-every-row-leaf | 2026-11-23 9447f8e9146b | GitHub bot repo; local branch session/20261124T011321Z-w125-2-every-row-leaf | round 2 |
| 8 | PM-worktrees/20261126T001200Z-w129-5-d6-one-source | 2026-11-25 ea391b294613 | GitHub bot repo; local branch session/20261126T001200Z-w129-5-d6-one-source | round 2 |
| 9 | PM-worktrees/20261205T163254Z-w146-4-plumbing | 2026-12-05 b8e94d1b3fde | GitHub bot repo; local branch claim/w168-4 (+275) | round 2 |
| 10 | PM-worktrees/20261205T213121Z-w147-3-archive-clv | 2026-12-05 c8f5f2c9dadd | GitHub bot repo; local branch claim/w168-4 (+264) | round 2 |
| 11 | PM-worktrees/20261205T213201Z-w147-1-claim | 2026-12-05 0dfcc5c1f3f0 | GitHub bot repo; local branch claim/w168-4 (+268) | round 2 |
| 12 | PM-worktrees/20261208T013305Z-w151-1-mem-peaks | 2026-12-07 7281022bca86 | GitHub bot repo; local branch session/20261208T013305Z-w151-1-mem-peaks | round 2 |
| 13 | PM-worktrees/20261209-w156-3-close | 2026-12-09 f97157bc470f | GitHub bot repo; local branch claim/w168-4 (+182) | round 2 |
| 14 | PM-worktrees/20261217T010638Z-w160-1-n-field-fix | 2026-12-16 edadef593382 | GitHub bot repo; local branch session/20261217T010638Z-w160-1-n-field-fix | round 2 |
| 15 | PM-worktrees/_close_w148_2 | 2026-12-06 7314e0f2b94e | GitHub bot repo; local branch claim/w168-4 (+256) | round 2 |
| 16 | PM-worktrees/req-main | 2026-12-19 94c210c52359 | GitHub bot repo; local branch claim/w168-4 (+136) | round 2 |
| 17 | PM-worktrees/w154-3-handoff | 2026-12-09 a04c126f76e4 | GitHub bot repo; local branch claim/w168-4 (+198) | round 2 |
| 18 | PM-worktrees/w168-4-claim | 2026-12-21 24336f13e8e2 | GitHub bot repo; local branch claim/w168-4 (+121) | round 2 |
| 19 | PM-worktrees/w91-3-pr347 | 2026-10-27 61f6167def5b | GitHub bot repo; local branch w91-3-pr347 | round 2 |
| 20 | PM-worktrees/20260904T000252Z-gg242-filename-sweep | 2026-09-03 070326e39d8f | GitHub bot repo; local branch session/20260904T000252Z-gg242-filename-sweep | round 2 |
| 21 | PM-worktrees/20260905T162347Z-hyp011-moneyline-lr-run | 2026-09-05 fbf05bf1c43a | GitHub bot repo; local branch session/20260905T162347Z-hyp011-moneyline-lr-run | round 2 |
| 22 | PM-worktrees/20260905T221723Z-t500-nfl-price-capture | 2026-09-05 6f3c60736be5 | GitHub bot repo; local branch session/20260905T221723Z-t500-nfl-price-capture | round 2 |
| 23 | PM-worktrees/20260905T221746Z-t4-nfl-nhl-scaffolding | 2026-09-05 eb75a0e693dd | GitHub bot repo; local branch session/20260905T221746Z-t4-nfl-nhl-scaffolding | round 2 |
| 24 | PM-worktrees/20260915T003401Z-nfl-capture-gap-0912 | 2026-09-14 49852909b2f9 | GitHub bot repo; local branch session/20260915T003401Z-nfl-capture-gap-0912 | round 2 |
| 25 | PM-worktrees/20260918T142928Z-gg291-threshold-backfill | 2026-09-21 bde36e8585a6 | GitHub bot repo; local branch session/20260918T142928Z-gg291-threshold-backfill | round 2 |
| 26 | PM-worktrees/20260922T235038Z-calibration-model-vs-market | 2026-09-22 f29d5dd8a522 | GitHub bot repo; local branch backup-w105-4 (+673) | round 2 |
| 27 | PM-worktrees/20260923T234404Z-ledger-integrity-audit | 2026-09-23 b25fcb61309f | GitHub bot repo; local branch backup-w105-4 (+672) | round 2 |
| 28 | PM-worktrees/20260924T045227Z-resolved-filter | 2026-09-24 649440aa45bf | GitHub bot repo; local branch session/20260924T045227Z-resolved-filter | round 2 |
| 29 | PM-worktrees/20260930T001343Z-t4-ledger-durability | 2026-09-29 447c5df190c0 | GitHub bot repo; local branch session/20260930T001343Z-t4-ledger-durability | round 2 |
| 30 | PM-worktrees/20260930T001400Z-gap-ledger-triage | 2026-09-29 f57bfc606023 | GitHub bot repo; local branch session/20260930T001400Z-gap-ledger-triage | round 2 |
| 31 | PM-worktrees/20261002T192711Z-kalshi-nonsports-control | 2026-10-02 869737457993 | GitHub bot repo; local branch session/20261002T192711Z-kalshi-nonsports-control | round 2 |
| 32 | PM-worktrees/20261002T222218Z-fly-nfl-pregame | 2026-10-02 be65872feaab | GitHub bot repo; local branch session/20261002T222218Z-fly-nfl-pregame | round 2 |
| 33 | PM-worktrees/20261011T061249Z-w66-2-demo-404 | 2026-10-11 b316f627420e | GitHub bot repo; local branch backup-w105-4 (+628) | round 2 |
| 34 | PM-worktrees/20261012T235158Z-w69-1-forward-readback | 2026-10-12 0936a593193b | GitHub bot repo; local branch session/w69-1-close | round 2 |
| 35 | PM-worktrees/20261013T010705Z-w70-3-main-green | 2026-10-12 c79996e2d330 | GitHub bot repo; local branch w70-3-partb | round 2 |
| 36 | PM-worktrees/20261015T234908Z-w76-1-killswitch-drill | 2026-10-15 1b44a6860c7d | GitHub bot repo; local branch session/20261015T234908Z-w76-1-killswitch-drill (+1) | round 2 |
| 37 | PM-worktrees/20261015T234931Z-w76-4-runtime-map-live | 2026-10-15 a30625f79257 | GitHub bot repo; local branch pr266 (+2) | round 2 |
| 38 | PM-worktrees/20261016T053512Z-w78-1-runtime-map-gap-agent | 2026-10-15 15ec6bb38e95 | GitHub bot repo; local branch session/w78-1-gap-agent-visible | round 2 |
| 39 | PM-worktrees/20261020T045158Z-w81-1-forward-test | 2026-10-20 fc22f7b26dd1 | GitHub bot repo; local branch session/20261020T045158Z-w81-1-forward-test | round 2 |
| 40 | PM-worktrees/20261027T040153Z-w89-2-longshot-bias | 2026-10-26 2bdd9b2c93df | GitHub bot repo; local branch backup-w105-4 (+549) | round 2 |
| 41 | PM-worktrees/20261027T040608Z-w89-5-nba-pam-price | 2026-10-26 5efdf913b1a4 | GitHub bot repo; local branch backup-w105-4 (+546) | round 2 |
| 42 | PM-worktrees/20261028T003020Z-w91-2-ride-tree | 2026-10-27 e98ca71f3d5c | GitHub bot repo; local branch backup-w105-4 (+540) | round 2 |
| 43 | PM-worktrees/20261029T000923Z-w94q-fee-calendar | 2026-10-28 8f1f92394c7d | GitHub bot repo; local branch backup-w105-4 (+524) | round 2 |
| 44 | PM-worktrees/20261104T015821Z-w99-1-archive-officials | 2026-11-03 5904980fbdee | GitHub bot repo; local branch session/20261104T015821Z-w99-1-archive-officials | round 2 |
| 45 | PM-worktrees/20261105T022016Z-w101-1-nba-coverage-nhl-totals | 2026-11-04 5c0a5c293f49 | GitHub bot repo; local branch session/20261105T022016Z-w101-1-nba-coverage-nhl-totals | round 2 |
| 46 | PM-worktrees/20261105T022132Z-w101-3-flex | 2026-11-04 90c7971776d6 | local branch w101-3-gg1690-dedupe | round 2 |
| 47 | PM-worktrees/20261106T052413Z-w105-5-ride-board | 2026-11-05 2c5910b773ba | GitHub bot repo; local branch session/20261106T052413Z-w105-5-ride-board | round 2 |
| 48 | PM-worktrees/20261106T054706Z-w105-6-pot-of-gold | 2026-11-05 3f8043ff1a17 | GitHub bot repo; local branch pr447 (+2) | round 2 |
| 49 | PM-worktrees/20261110T051533Z-w108-4-weather-scope | 2026-11-09 722303cc9596 | GitHub bot repo; local branch backup/local-main-20261222 (+469) | round 2 |
| 50 | PM-worktrees/20261110T054159Z-w108-5-dashboard-stale | 2026-11-09 18ba46651781 | GitHub bot repo; local branch session/20261110T054159Z-w108-5-dashboard-stale (+1) | round 2 |
| 51 | PM-worktrees/20261111T003845Z-w109-1-nba-arch | 2026-11-10 78c04ac91daa | GitHub bot repo; local branch session/20261111T003845Z-w109-1-nba-arch | round 2 |
| 52 | PM-worktrees/20261111T052932Z-w110-2-nba-applied | 2026-11-10 8bd7bbf15d2b | GitHub bot repo; local branch session/20261111T052932Z-w110-2-nba-applied | round 2 |
| 53 | PM-worktrees/20261112T230401Z-w113-1-d6-wired | 2026-11-12 a59775583b8c | GitHub bot repo; local branch session/20261112T230401Z-w113-1-d6-wired | round 2 |
| 54 | PM-worktrees/20261112T230415Z-w113-4-archive-intake | 2026-11-12 dfe831e1be81 | GitHub bot repo; local branch session/20261112T230415Z-w113-4-archive-intake | round 2 |
| 55 | PM-worktrees/20261117T010343Z-w115-1-evidence | 2026-11-17 29dd6b6c9e04 | GitHub bot repo; local branch pr506 (+1) | round 2 |
| 56 | PM-worktrees/20261118T023547Z-w117-4-hygiene | 2026-11-17 7fb8ff262d0d | GitHub bot repo; local branch w117-4-session-end | round 2 |
| 57 | PM-worktrees/20261124T002053Z-w124-4-dense-capture | 2026-11-23 891bf4cfedd7 | local branch session/20261124T002053Z-w124-4-dense-capture | round 2 |
| 58 | PM-worktrees/20261124T002142Z-w124-5-pam3 | 2026-11-23 d3dd1abb93b7 | local branch session/20261124T002142Z-w124-5-pam3 | round 2 |
| 59 | PM-worktrees/20261125T002628Z-w126-3-mlb-engine | 2026-11-24 774a06fca9bd | local branch session/20261125T002628Z-w126-3-mlb-engine | round 2 |
| 60 | PM-worktrees/20261129T011935Z-w133-4-nfl-combo-shadow | 2026-11-28 010c144c109f | GitHub bot repo; local branch session/20261129T011935Z-w133-4-nfl-combo-shadow | round 2 |
| 61 | PM-worktrees/20261129T061938Z-w134-1-box-red | 2026-11-28 0c1d9dc24a22 | GitHub bot repo; local branch session/20261129T061938Z-w134-1-box-red | round 2 |
| 62 | PM-worktrees/20261201T055518Z-w136-3-nfl-v3 | 2026-11-30 dde6f2bbf474 | GitHub bot repo; local branch session/20261201T055518Z-w136-3-nfl-v3 | round 2 |
| 63 | PM-worktrees/20261204T024859Z-w140-3-leaf-map-export | 2026-12-03 6852e6107b97 | GitHub bot repo; local branch claim/w168-4 (+303) | round 2 |
| 64 | PM-worktrees/20261204T190627Z-w143-2-nba-combo-bands | 2026-12-04 22f9d93e71ea | GitHub bot repo; local branch session/20261204T190627Z-w143-2-nba-combo-bands | round 2 |
| 65 | PM-worktrees/20261205T213106Z-w1475-gap-burn | 2026-12-05 5a7c061d2416 | GitHub bot repo; local branch session/20261205T213106Z-w1475-gap-burn | round 2 |
| 66 | PM-worktrees/20261205T213112Z-w147-4-props-size-for | 2026-12-05 0e3b6acd6b98 | local branch session/20261205T213112Z-w147-4-props-size-for | round 2 |
| 67 | PM-worktrees/20261205T223329Z-w148-2-mem-peaks | 2026-12-06 df80d00d4f52 | GitHub bot repo; local branch session/20261205T223329Z-w148-2-mem-peaks | round 2 |
| 68 | PM-worktrees/20261205T223332Z-w148-5-b1h-nfl-t5 | 2026-12-06 9189fe6511cd | GitHub bot repo; local branch claim/w168-4 (+260) | round 2 |
| 69 | PM-worktrees/20261206T213220Z-w149-4-arith-apisports | 2026-12-06 f27fb39fe561 | GitHub bot repo; local branch claim/w168-4 (+247) | round 2 |
| 70 | PM-worktrees/20261206T213220Z-w1495-gap-burn | 2026-12-06 bfeac1ab55c5 | GitHub bot repo; local branch claim/w168-4 (+253) | round 2 |
| 71 | PM-worktrees/20261206T223749Z-w1502-gap-evidence | 2026-12-07 7590297add24 | GitHub bot repo; local branch claim/w168-4 (+242) | round 2 |
| 72 | PM-worktrees/20261206T223751Z-w150-1-stepback | 2026-12-07 69da969e1582 | GitHub bot repo; local branch claim/w168-4 (+241) | round 2 |
| 73 | PM-worktrees/20261208-w153-3-running | 2026-12-08 483b8d9df6ca | GitHub bot repo; local branch claim/w168-4 (+223) | round 2 |
| 74 | PM-worktrees/20261208T013330Z-w151-4-nba-archive-split | 2026-12-07 c58ef664b3d3 | GitHub bot repo; local branch claim/w168-4 (+234) | round 2 |
| 75 | PM-worktrees/20261208T013345Z-w151-3-power-note | 2026-12-07 0fcc94e5ed83 | GitHub bot repo; local branch claim/w168-4 (+232) | round 2 |
| 76 | PM-worktrees/20261208T052445Z-w152-3-nhl-xg | 2026-12-08 732bbaf7f1fe | GitHub bot repo; local branch session/20261208T052445Z-w152-3-nhl-xg | round 2 |
| 77 | PM-worktrees/20261208T052632Z-w152-2-leaf-replication | 2026-12-08 bbad9f9001b0 | GitHub bot repo; local branch claim/w168-4 (+229) | round 2 |
| 78 | PM-worktrees/20261209-w156-3-nfl-inplay | 2026-12-09 7da33885abe1 | GitHub bot repo; local branch w156-3-nfl-inplay-source | round 2 |
| 79 | PM-worktrees/20261209T034535Z-w153-4-pam-nfl-spreads | 2026-12-08 98eb8ea08394 | GitHub bot repo; local branch claim/w168-4 (+217) | round 2 |
| 80 | PM-worktrees/20261209T034758Z-w153-6-muse-split-rescore | 2026-12-08 dc15249185d0 | GitHub bot repo; local branch claim/w168-4 (+212) | round 2 |
| 81 | PM-worktrees/20261209T155059Z-w154-1-fill-stall | 2026-12-09 7c08010601b7 | GitHub bot repo; local branch claim/w168-4 (+202) | round 2 |
| 82 | PM-worktrees/20261209T155116Z-w154-2-running-readbacks | 2026-12-09 20a82ca2525d | GitHub bot repo; local branch claim/w168-4 (+200) | round 2 |
| 83 | PM-worktrees/20261209T171347Z-w155-4-muse-split | 2026-12-09 ac122427e7ec | GitHub bot repo; local branch claim/w168-4 (+191) | round 2 |
| 84 | PM-worktrees/20261209T171356Z-w155-5-t4-mlb-pause | 2026-12-09 95c76b114ee5 | GitHub bot repo; local branch session/20261209T171356Z-w155-5-t4-mlb-pause | round 2 |
| 85 | PM-worktrees/20261209T171403Z-w155-2-prod-counterfactual | 2026-12-09 30c802e9f9c3 | GitHub bot repo; local branch claim/w168-4 (+188) | round 2 |
| 86 | PM-worktrees/20261209T213207Z-w156-4-nfl-nhl-multigame | 2026-12-15 487f40fa63d4 | GitHub bot repo; local branch session/20261209T213207Z-w156-4-nfl-nhl-multigame | round 2 |
| 87 | PM-worktrees/20261210-w157-3-e1-restate | 2026-12-15 0aa59ac3b837 | GitHub bot repo; local branch w157-3-e1-restate | round 2 |
| 88 | PM-worktrees/20261210T015108Z-w157-4-memory-cuts | 2026-12-15 c5c7ae2e17b8 | GitHub bot repo; local branch session/20261210T015108Z-w157-4-memory-cuts | round 2 |
| 89 | PM-worktrees/20261210T015122Z-w157-1-leafmap-proof | 2026-12-09 076cd6577cfc | GitHub bot repo; local branch claim/w168-4 (+181) | round 2 |
| 90 | PM-worktrees/20261216T005531Z-w159-3-muse-families | 2026-12-15 eeef3a0d38b1 | GitHub bot repo; local branch claim/w168-4 (+179) | round 2 |
| 91 | PM-worktrees/20261216T005535Z-w159-4-nfl-pot-of-gold-switch | 2026-12-15 b15bad0ba10d | GitHub bot repo; local branch session/20261216T005535Z-w159-4-nfl-pot-of-gold-switch | round 2 |
| 92 | PM-worktrees/20261216T032019Z-w160-5-nfl-player-v3 | 2026-12-16 34a71b2adf8b | GitHub bot repo; local branch claim/w168-4 (+166) | round 2 |
| 93 | PM-worktrees/20261216T032137Z-w160-3-mlb-board-draws | 2026-12-16 af7505871fce | GitHub bot repo; local branch session/20261216T032137Z-w160-3-mlb-board-draws (+1) | round 2 |
| 94 | PM-worktrees/20261216T032611Z-w160-6-muse-live-feed | 2026-12-16 77d3fb0cb90f | GitHub bot repo; local branch session/20261216T032611Z-w160-6-muse-live-feed | round 2 |
| 95 | PM-worktrees/20261216T033147Z-w160-2a-nba-board-draws | 2026-12-16 063066b632e7 | GitHub bot repo; local branch session/20261216T033147Z-w160-2a-nba-board-draws | round 2 |
| 96 | PM-worktrees/20261217T013314Z-w161-3-board-producer | 2026-12-18 f3f5d04e4706 | GitHub bot repo; local branch session/20261217T013314Z-w161-3-board-producer | round 2 |
| 97 | PM-worktrees/20261217T013331Z-w161-4-joint-structure | 2026-12-18 561d83ddcbdc | GitHub bot repo; local branch claim/w168-4 (+155) | round 2 |
| 98 | PM-worktrees/20261217T013425Z-w161-2-anchor | 2026-12-18 dfd8b040c7ad | GitHub bot repo; local branch claim/w168-4 (+153) | round 2 |
| 99 | PM-worktrees/20261218T153921Z-w162-2-props-parlays | 2026-12-18 3be25bfa0108 | GitHub bot repo; local branch session/20261218T153921Z-w162-2-props-parlays | round 2 |
| 100 | PM-worktrees/20261219-w165-1-land | 2026-12-18 132e09467f13 | GitHub bot repo; local branch session/20261219-w165-1-land | round 2 |
| 101 | PM-worktrees/20261219T045248Z-w165-3-box-keys | 2026-12-18 218c74fe0105 | GitHub bot repo; local branch session/20261219T045248Z-w165-3-box-keys | round 2 |
| 102 | PM-worktrees/20261219T064144Z-w166-2-nfl-rfq | 2026-12-19 fbfc6d3b947f | GitHub bot repo; local branch session/20261219T064144Z-w166-2-nfl-rfq (+1) | round 2 |
| 103 | PM-worktrees/20261219T064230Z-w166-4-nba-props-shape | 2026-12-19 a1464732979f | GitHub bot repo; local branch session/20261219T064230Z-w166-4-nba-props-shape (+1) | round 2 |
| 104 | PM-worktrees/20261222T004351Z-w167-2-props-shape-orders | 2026-12-21 419866520a31 | GitHub bot repo; local branch session/20261222T004351Z-w167-2-props-shape-orders (+6) | round 2 |
| 105 | PM-worktrees/20261222T004355Z-w167-1-engine-orders | 2026-12-21 a3d0de0ba649 | GitHub bot repo; local branch session/20261222T004355Z-w167-1-engine-orders (+6) | round 2 |
| 106 | PM-worktrees/20261222T011049Z-w1676-desk-replay | 2026-12-21 efad032c6bb2 | GitHub bot repo; local branch session/20261222T011049Z-w1676-desk-replay (+6) | round 2 |
| 107 | PM-worktrees/20261222T023719Z-w168-1-board-engines | 2026-12-21 356a3f490232 | GitHub bot repo; local branch session/20261222T023719Z-w168-1-board-engines (+2) | round 2 |
| 108 | PM-worktrees/20261222T023723Z-w168-2-ledger-settle | 2026-12-21 05f60221c228 | GitHub bot repo; local branch session/20261222T023723Z-w168-2-ledger-settle (+2) | round 2 |
| 109 | PM-worktrees/20261222T023741Z-w168-3-desk-rounds | 2026-12-21 cb88e128c1ca | GitHub bot repo; local branch session/20261222T023741Z-w168-3-desk-rounds (+2) | round 2 |
| 110 | PM-worktrees/20261222T023746Z-w168-4-availability | 2026-12-21 9ec5d0f3a0e8 | GitHub bot repo; local branch session/20261222T023746Z-w168-4-availability (+2) | round 2 |
| 111 | PM-worktrees/20261222T051143Z-w169-1-combo-settle | 2026-12-22 9d8008443d2a | GitHub bot repo; local branch session/20261222T051143Z-w169-1-combo-settle | round 2 |
| 112 | PM-worktrees/20261222T051147Z-w169-2-desk-confirm | 2026-12-21 7d5dff86570b | GitHub bot repo; local branch session/20261222T051147Z-w169-2-desk-confirm | round 2 |
| 113 | PM-worktrees/20261222T051153Z-w169-3-nba-producer | 2026-12-21 54e9d3c5bb8f | GitHub bot repo; local branch session/20261222T051153Z-w169-3-nba-producer | round 2 |
| 114 | PM-worktrees/20261222T051205Z-w169-4-engine-splits | 2026-12-22 149ffee56930 | GitHub bot repo; local branch session/20261222T051205Z-w169-4-engine-splits | round 2 |
| 115 | PM-worktrees/20261222T052925Z-w169-6-high-gaps | 2026-12-22 0d13562faaeb | GitHub bot repo; local branch session/20261222T052925Z-w169-6-high-gaps | round 2 |
| 116 | PM-worktrees/20261222T053010Z-w169-7-gap-sweep | 2026-12-22 d016028e6303 | GitHub bot repo; local branch session/20261222T053010Z-w169-7-gap-sweep | round 2 |
| 117 | PM-worktrees/20261222T184856Z-w170-2-structural-consistency | 2026-12-22 41038d7aec85 | GitHub bot repo; local branch session/20261222T184856Z-w170-2-structural-consistency | round 2 |
| 118 | PM-worktrees/20261222T184903Z-w170-4-desk-move | 2026-12-22 3b5c5c4bb9ad | GitHub bot repo; local branch session/20261222T184903Z-w170-4-desk-move | round 2 |
| 119 | PM-worktrees/20261222T184904Z-w170-3-info-arrival | 2026-12-22 c790a8868ceb | GitHub bot repo; local branch session/20261222T184904Z-w170-3-info-arrival | round 2 |
| 120 | PM-worktrees/20261222T184910Z-w170-5-pdtp-edge | 2026-12-22 48dbc0af45ac | GitHub bot repo; local branch session/20261222T184910Z-w170-5-pdtp-edge | round 2 |
| 121 | PM-worktrees/20261222T194222Z-w170-7-running-r1 | 2026-12-22 113430243540 | GitHub bot repo; local branch session/20261222T194222Z-w170-7-running-r1 | round 2 |
| 122 | PM-worktrees/20261222T194324Z-w170-6-land-wave | 2026-12-22 16af223e6aa9 | GitHub bot repo; local branch session/20261222T194324Z-w170-6-land-wave | round 2 |
| 123 | PM-worktrees/20261222T224117Z-w171-2-combo-sell | 2026-12-22 42b3ad633229 | GitHub bot repo; local branch main (+98) | round 2 |
| 124 | PM-worktrees/20261222T224118Z-w171-1-forward-look-ledger | 2026-12-22 8bc8443f0d54 | GitHub bot repo; local branch main (+98) | round 2 |
| 125 | PM-worktrees/20261222T224124Z-w171-3-box-memory-disk | 2026-12-22 f925509b0106 | GitHub bot repo; local branch main (+98) | round 2 |
| 126 | PM-worktrees/20261222T224132Z-w171-4-thin-fair | 2026-12-22 619c34c0f8bc | GitHub bot repo; local branch main (+98) | round 2 |
| 127 | PM-worktrees/20261223T021645Z-w172-1-who-pays | 2026-12-22 eca424f69d0a | GitHub bot repo; local branch main (+90) | round 2 |
| 128 | PM-worktrees/20261223T021651Z-w172-3-inplay-overshoot | 2026-12-22 470181291dee | GitHub bot repo; local branch main (+90) | round 2 |
| 129 | PM-worktrees/20261223T021705Z-w172-4-evidence-budget | 2026-12-22 beb91fa5b639 | GitHub bot repo; local branch main (+90) | round 2 |
| 130 | PM-worktrees/20261223T024037Z-w172-7-box-clean | 2026-12-22 b336b58a281f | GitHub bot repo; local branch main (+90) | round 2 |
| 131 | PM-worktrees/20261223T030639Z-w172-8-hygiene | 2026-12-22 82fa7e345da4 | GitHub bot repo; local branch main (+90) | round 2 |
| 132 | PM-worktrees/20261223T052240Z-w173-1-nba-state-tree | 2026-12-23 abc0e858ea9c | GitHub bot repo; local branch main (+83) | round 2 |
| 133 | PM-worktrees/20261223T052242Z-w173-3-mlb-engine-vs-kalshi | 2026-12-23 dd49b534f1e2 | GitHub bot repo; local branch main (+83) | round 2 |
| 134 | PM-worktrees/20261223T052251Z-w173-4-entry-schedule | 2026-12-22 62013307cb60 | GitHub bot repo; local branch main (+89) | round 2 |
| 135 | PM-worktrees/20261223T151156Z-w173-6-nfl-map-2025 | 2026-12-23 e727ac0455da | GitHub bot repo; local branch main (+83) | round 2 |
| 136 | PM-worktrees/20261223T151249Z-w173-7-luck-test | 2026-12-23 49ee395a0f3f | GitHub bot repo; local branch main (+83) | round 2 |
| 137 | PM-worktrees/20261223T170220Z-w174-1-pooled-gate | 2026-12-23 fec1a40cba8d | GitHub bot repo; local branch main (+78) | round 2 |
| 138 | PM-worktrees/20261223T170225Z-w174-2-scorer-props | 2026-12-23 f74adc29a635 | GitHub bot repo; local branch main (+77) | round 2 |
| 139 | PM-worktrees/20261223T170255Z-w174-6-hygiene | 2026-12-23 2bd5c86c93b8 | GitHub bot repo; local branch main (+78) | round 2 |
| 140 | PM-worktrees/20261223T190540Z-w175-1-nfl-props | 2026-12-23 09898ca639c9 | GitHub bot repo; local branch main (+72) | round 2 |
| 141 | PM-worktrees/20261223T190558Z-w175-4-scorer-rest | 2026-12-23 f6e0942f7b06 | GitHub bot repo; local branch main (+72) | round 2 |
| 142 | PM-worktrees/20261223T222103Z-w176-1-kalshi-live | 2026-12-23 f397d17b4926 | GitHub bot repo; local branch main (+66) | round 2 |
| 143 | PM-worktrees/20261223T222111Z-w176-2-nba-rest | 2026-12-23 3ac2bbd4b54f | GitHub bot repo; local branch main (+66) | round 2 |
| 144 | PM-worktrees/20261223T222132Z-w176-6-order-permit | 2026-12-23 224554e0fc54 | GitHub bot repo; local branch main (+66) | round 2 |
| 145 | PM-worktrees/20261223T222143Z-w176-5-scorer-pull | 2026-12-23 32f9577b2639 | GitHub bot repo; local branch main (+66) | round 2 |
| 146 | PM-worktrees/20261224T150305Z-w177-3-exit | 2026-12-24 1deaf8f00386 | GitHub bot repo; local branch main (+60) | round 2 |
| 147 | PM-worktrees/20261224T150308Z-w177-4-paper-stake | 2026-12-24 9b6c4acb3cce | GitHub bot repo; local branch main (+60) | round 2 |
| 148 | PM-worktrees/20261224T150317Z-w177-5-nba-inplay | 2026-12-24 1f9c10c194a5 | GitHub bot repo; local branch main (+60) | round 2 |
| 149 | PM-worktrees/20261225T001635Z-w178-1-team-form | 2026-12-24 061bae91bd02 | GitHub bot repo; local branch main (+54) | round 2 |
| 150 | PM-worktrees/20261225T001637Z-w178-2-season-stakes | 2026-12-24 5748bbe548e1 | GitHub bot repo; local branch main (+54) | round 2 |
| 151 | PM-worktrees/20261225T001651Z-w178-3-player-value | 2026-12-24 c60d39b18df2 | GitHub bot repo; local branch main (+54) | round 2 |
| 152 | PM-worktrees/20261225T001704Z-w178-4-nba-shifts | 2026-12-24 4679d3691c9b | GitHub bot repo; local branch main (+54) | round 2 |
| 153 | PM-worktrees/20261225T001715Z-w178-5-nhl-who-plays | 2026-12-24 9e3fdf51aebb | GitHub bot repo; local branch main (+54) | round 2 |
| 154 | PM-worktrees/20261016T004631Z-w77-1-fillfix-503-cash | 2026-10-15 5bb031d57e8e | GitHub bot repo; local branch session/20261016T004631Z-w77-1-fillfix-503-cash | round 2 (first proof run) |
| 155 | PM-worktrees/20260904T000244Z-rerecord-adr-signoffs | 2026-09-03 82eafc6e95a9 | GitHub bot repo; local branch session/20260904T000244Z-rerecord-adr-signoffs | round 2 (first proof run) |

**Checks before each removal (round 2).** Name not banned; a listed copy, not locked, no copy nested inside; no process inside; no file changed in 24 hours; no unfinished merge; no tracked edit; no hidden files; last commit on GitHub or a main-folder branch; no job or script pointing at it. Untracked and ignored files other than plain caches were moved to PM-moved-aside with count and size checked, then `git worktree remove` without --force. Branches were kept. Round 1 also required no loose files at all. 153 copies gave 7,361 files, 1,902,059,108 bytes, to PM-moved-aside. Skipped: 66 had a virtual-machine process inside, 1 had a cache folder git would not ignore.

**My own temporary files** (I made every one):

| When | What | Proof or approval before |
|---|---|---|
| through the night | each pack's temporary tarball and staging folder, after upload | pack downloaded back and matched (original rule: the one place I may delete) |
| 12-29 21:51 | the two local copies of the git history bundle | upload matched |
| 12-30 08:15 | the second save folder `save2` (792 MB), a `git` proof folder, empty unpack folders | unsaved commits proven on GitHub; SW-12 8:30 |
| 08:48 | a small secret-scanner test folder | my own test |
| 09:56 | restore-test folder for one server file | test recorded |
| 11:34-11:35 | a verify download and three temporary git packs | uploaded and matched |
| 11:46 | `gitcheck/scan` (1.2 GB) | SW-12 11:50 approval |
| 08:1x, 12:25 | a test clone, empty test folders, two small throwaway folders inside the restore test | my own, nothing else in them |

I also removed one duplicate row from `removed2.csv` (a list, not a data file). The copy it named was removed.

**Removals by AUDIT, not by me** (from its messages; I did not re-verify its proof): 521 scratch paths (17,910,604,303 bytes) and one scratch clone's git folder (2.7 GB); 26 copies from the final list; 21 held copies, PM-scratch and 271 price files earlier in the day; then PM-moved-aside (~12:19, about 7.8 GB, links not followed) after moving 19 files out. AUDIT quoted the approvals as: list item "5. PM-moved-aside, 7.8 GB, LAST, after every copy above is gone."; SW-12 12:10 "5. PM-moved-aside last, only after OFFLOAD says every file in it is proven."; SW-12 12:20 "Do not delete or upload those three. Move them to ~/PMOffloadTmp/held/, check their hashes there, then remove the rest of PM-moved-aside as planned, last of all." AUDIT reported removing, without an own upload or GitHub copy: virtual environments and caches, .DS_Store files, links, two decision-log copies in saved-state folders, and one commit that survives only on a local branch.

## 5. What I moved or added

- `PM-moved-aside/<copy>/` under the Projects folder: loose files moved out of copies before removal. Uploaded where not already proven elsewhere (147 files and 32 links in `moved-aside-20261230`). The folder is now removed (AUDIT). A file-by-file "where did it go" index is in the private repo.
- 27 local-only refs under `refs/moved-aside/` in the main folder: 1 made for a removed copy, `merged2` and `held-0e1be34c7d33` (commits held back by the secret rules), and 24 under `scratch-clone/` (objects from a scratch clone that were flagged and not uploaded: 3 commits, 21 files). **Never clean or push them:** for some this is the only thing stopping git from dropping them. Full names in the private record.
- Local branches of removed copies: kept.
- New private repo, its README, `manifests/`, `OFFLOAD_RECORD.md`; on the Mac `~/PMOffloadTmp/` and `~/PMBackup/`.

## 6. Held back or never saved

| Item | Count | Where | Why | Risk if lost | Who decides |
|---|---|---|---|---|---|
| Commits not uploaded | 8 | main folder refs (6 on one session branch, 2 under refs/moved-aside) | secret check | that work is gone | Earl |
| Staged or unstaged files left out of the save | 24 | changes are in the uploaded edit patches; 11 non-conflicted ones were rebuilt and matched; 1 conflicted one can be re-made from git objects but byte identity is **not proven** | secret check | low | Earl |
| Old-copy loose files | 35 | the copies that still exist, or `~/PMOffloadTmp/held/`, or re-made from patches | secret check | small research files | Earl |
| Main-folder files | 12 named; 8 of them were later uploaded | main folder | secret check or name | low to medium | Earl |
| Other files moved to the held folder | 19 in all | `~/PMOffloadTmp/held/` | 3 secret check; 9 sealed (their bytes are also in a sealed pack, matched by hash); the rest saved state of removed copies | edits re-makeable; rest low | Earl |
| Server files that failed to copy | 5 | on the server only | copy failed | **not proven** they are unchanged or backed up elsewhere | SW-12 |
| Half-downloaded server files | 3 | `~/PMBackup/` | partial | re-pull from server | SW-12 |
| Flagged server file | 1 | `~/PMBackup/` and server | secret scan | low | Earl |
| Second server pull | unfinished | server | stopped at 8 AM rule | newer rows exist only on the server (or its nightly backup: not proven) | SW-12 |
| Git objects from the scratch clone not reachable on GitHub | 7,409 (AUDIT's count) | main folder object store | never referenced | lost if main folder is pruned | SW-12 |

Item-by-item paths: private record. On 12-30 about 12:20 every held item listed there was checked and found, except the 5 server files (server not read then).

## 7. Mistakes and corrections

| Mistake | What it meant | Fixed? |
|---|---|---|
| A server read ran about 15 minutes past 8 AM (a rerun started 6:49, stopped about 8:15) | broke the server-hours rule | stopped; no later pull |
| Said "24 flagged git objects not uploaded" | it was 43 (24 flagged, 8 commits, 11 files); only 20 had no ref at first count, 24 needed one | corrected, refs made |
| A list column `folder_clear` in the scratch table said "yes" for 12 parent folders that hold held items | deleting by that column would take held files | warned; AUDIT's file says not to use it |
| Put settled files into open packs before the sealed rule (two groups, 9 and 42 files) | those packs are not sealed; do not open those files | marked in the private README; packs not replaced |
| Removal round 1 skipped 23 copies and round 2 skipped 66: a virtual machine process was inside | looked like "in use"; space not freed by me | listed; AUDIT handled later |
| Round 1 hit GitHub's request limit | stalled | rewrote to one fetch |
| Round 2 first dry run far too slow | lost minutes | stopped my own task, sped up |
| A duplicate row in the round-2 log made the skip count 68 | real number 67 | corrected |
| A script reused a stale asset list and failed; a helper crashed on a missing field | rerun needed | fixed; no data effect |
| My "hold" message to AUDIT arrived after it had removed one copy | none found: the files are in the main folder | recorded |
| "About 13.5 GB free before" in a morning report | an estimate, not measured | recorded here |
| The public handoff first said "67 left" were left "because a process was inside" for 66 | one was the cache folder | this record |

## 8. How to get things back

All four examples were run on 12-30 from these exact lines into a new folder, and worked: the file's hash matched; the copy came back with its 10 loose files; the commit fetched; the rebuilt edit's git id matched. The `find` step was first run before the newest manifests were pushed; after they were pushed (private repo commit 896a750) it was run again into a new folder and printed the expected pack and hash.

```bash
# Run these two lines first; every block below uses them.
R=eignacio1/prediction-market-data; MAIN="$HOME/Documents/Claude/Projects/Prediction Markets"
T=$(mktemp -d "$HOME/PMOffloadTmp/restore-check.XXXXXX"); mkdir "$T/dl"

# Find which pack holds a file (search the manifests by any part of its path)
git clone -q "https://github.com/$R.git" "$T/record"
python3 -I - "$T/record/manifests" "rerecord-adr-signoffs/.DS_Store" <<'PY'
import json,sys,glob
for m in glob.glob(sys.argv[1]+'/*.manifest.json'):
    d=json.load(open(m))
    for f in d.get('files',[]):
        if sys.argv[2] in f['path'] and 'SEALED' not in m: print(d['release'],d['asset'],f['path'],f.get('sha256',f.get('link')))
PY
# Download that pack, take out the one file, compare its hash with the line above
gh release download moved-aside-20261230 -R $R -p moved-aside-20261230-part01.tar.gz -D "$T/dl"
mkdir "$T/file"; tar -xzf "$T/dl/moved-aside-20261230-part01.tar.gz" -C "$T/file" "PM-moved-aside/20260904T000244Z-rerecord-adr-signoffs/.DS_Store"
shasum -a 256 "$T/file/PM-moved-aside/20260904T000244Z-rerecord-adr-signoffs/.DS_Store"

# Put one removed copy back: its commit first, then its loose files (moved-aside pack + older leftovers pack)
N=20260904T000244Z-rerecord-adr-signoffs
git clone -q --shared --no-checkout "$MAIN" "$T/oldcopy"; git -C "$T/oldcopy" checkout -q --detach 82eafc6e95a9
mkdir "$T/aside" "$T/left"
tar -xzf "$T/dl/moved-aside-20261230-part01.tar.gz" -C "$T/aside" "PM-moved-aside/$N"
cp -Rn "$T/aside/PM-moved-aside/$N/" "$T/oldcopy/"
gh release download copy-leftovers -R $R -p copy-leftovers-part02.tar.gz -D "$T/dl"
tar -xzf "$T/dl/copy-leftovers-part02.tar.gz" -C "$T/left" "$N/logs/ledger_invariant_report.jsonl" "$N/logs/session_end_timer_state"
cp -Rn "$T/left/$N/" "$T/oldcopy/"
git -C "$T/oldcopy" status --short --ignored | head

# Get back one commit that was only on this Mac
gh release download git-everything -R $R -p git-unsaved.bundle -p git-unsaved.commits.txt -D "$T/dl"
git clone -q --shared --no-checkout "$HOME/PMOffloadTmp/public.git" "$T/commit"   # any clone of the bot repo works
git -C "$T/commit" bundle verify "$T/dl/git-unsaved.bundle" 2>&1 | tail -1
git -C "$T/commit" fetch -q "$T/dl/git-unsaved.bundle" "refs/save/000afdf800798f626f1a60c5142b0269d9a396dc:refs/heads/restored"
git -C "$T/commit" log -1 --format='%H %cs' restored

# Rebuild one uncommitted edit from a removed copy (example: the 20261003 eyes-and-nhl copy)
N=20261003T000917Z-eyes-and-nhl; F=03_DECISIONS/DECISION_LOG/DECISION_LOG.md
gh release download git-everything -R $R -p uncommitted-edits.tar.gz -D "$T/dl"
mkdir "$T/ue" "$T/w"; tar -xzf "$T/dl/uncommitted-edits.tar.gz" -C "$T/ue" "uncommitted/$N"
P="$T/ue/uncommitted/$N/staged.patch"
IX=$(awk -v f="$F" '/^diff --git /{on=index($0,f)>0} on && /^index /{print $2; exit}' "$P")
mkdir -p "$T/w/$(dirname $F)"; git -C "$MAIN" cat-file blob ${IX%..*} > "$T/w/$F"
awk -v f="$F" '/^diff --git /{on=index($0,f)>0} on' "$P" > "$T/one.patch"
(cd "$T/w" && GIT_CEILING_DIRECTORIES="$T" git apply --whitespace=nowarn "$T/one.patch")
echo "want ${IX#*..}"; git hash-object "$T/w/$F"
```

To find anything else: search `manifests/*.manifest.json` in the private repo for part of the path, then download that pack.

## 9. Rules for whoever comes next

1. Never run `git gc`, `git prune`, `git repack` or turn on auto-maintenance in the main folder. Objects that exist nowhere else would be dropped (AUDIT counted 7,409 not on GitHub and not reachable from any ref or reflog).
2. Never delete or push `refs/moved-aside/*`.
3. Never open a pack with SEALED in its name, or any file with "settled" or "sealed" in its path. Hash only.
4. Never delete, replace, rename or `--clobber` a release or an asset. For many files they are the only copy now.
5. Check the repo prints PRIVATE before any upload: `gh repo view eignacio1/prediction-market-data --json visibility -q .visibility`.
6. Keep on the Mac: the main folder (refs and objects above), `~/PMOffloadTmp/held/`, `~/PMOffloadTmp/manifests/`, `~/PMBackup/`, the main folder's `.env`.
7. Still only on the Mac: `.env`; files held by the secret rules (section 6); `~/PMOffloadTmp/held/`; the flagged server file and three half-downloaded files in `~/PMBackup`; git objects not reachable on GitHub. Anything made or changed after the upload times in section 3 is not covered.

## 10. Open items

| Item | Owner | Next step |
|---|---|---|
| 5 server files that failed to copy, and the second server pull that did not finish | SW-12 | check the nightly server backup (another terminal) holds them: not proven |
| Files held back by the secret rules (section 6) | Earl | keep on the Mac, or say they may be dropped; until then keep |
| 3 decision-log copies and other held files in `~/PMOffloadTmp/held/` | Earl | same |
| Old weekly evidence job on the Mac, broken since 11-19 | Earl | replace it or switch it off; unchanged |
| A full restore has never been run | SW-12 | schedule one into an empty folder, outside server hours |
| Mac still RED on storage (42 GB free at last check) | Earl, AUDIT | tell Earl before the next wave |
| `~/PMOffloadTmp` (mirrors, test folders), `~/Documents/Claude/Projects/PM-data` | Earl | nothing deleted; decide later |
| Accept this record | SW-12 | read it cold and say accepted |

## FOR THE WINDOW

The launchd job `com.predictionmarket.evidence-pull` points into a removed copy and has not worked since 11-19; left unchanged. Two open packs made before the sealed rule hold settled files.

## TO RUN

Nothing.
