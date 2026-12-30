# Session Handoff — 2026-12-30T18:00Z — OFFLOAD

<!-- session-meta
task_id: OFFLOAD
tier: STANDARD
timestamp: 2026-12-30T18:00:00Z
commit: 738a8845
one_line_summary: OFFLOAD: Mac data and server records have a second copy in the private data repo, proven; held-back items listed there
gg_touched: GG-2197
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: PLUMBING
gap_delta: server records 0 second copies since 11-19 -> 1 proven (partial pull, see NOT COVERED)
pattern_sweep: n/a (no code change in this repo)
surface_delta: 0
-->

**Trigger:** block complete. Docs only.

## RESULT
- Private repo eignacio1/prediction-market-data: server records, price archive, 11-19 evidence, main-folder untracked files, other Mac folders, old-copy leftovers, git history, unpushed commits and uncommitted edits. Every uploaded release group was downloaded back and checked; the history bundle holds everything but one commit, held on purpose.
- Server records: 23,529 files in two packs (4 of them sealed), all matched by path, size and sha256. One file also restored with scripts/ledger_copy.py: match. No full restore of everything has been run.
- Old copies: 155 removed with approval (git worktree remove only); 67 left, 66 of them because a virtual machine process was inside. This count is this terminal's removals only.
- No original was changed. No further server pull was made after 9 AM Pacific.

## NOT COVERED
- No server pull has finished with every file: 5 files failed in the first, the second stopped partway, 3 half-downloaded files were not uploaded.
- Held back by the secret checks or the .env rule: 8 commits, 24 staged versions, a list of flagged leftover files and 1 server-record file. Names are in HELD_BACK.md in the private repo. Originals are on the Mac only. One held commit has no branch pointing at it, so a git gc in the main folder could delete it.

## FOR THE WINDOW
- Folders with "settled" or "sealed" in the name are sealed. Two open packs were made before that rule; the private README marks them "do not open".
- The first server pull's rerun read about 15 minutes past the 8 AM Pacific cutoff.
- launchd job com.predictionmarket.evidence-pull points into a removed copy and has not worked since 11-19. Left unchanged.

## TO RUN
Nothing.
