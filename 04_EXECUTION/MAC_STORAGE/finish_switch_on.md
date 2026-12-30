# Finish the Mac storage switch-on (2026-12-30, SW-12). For the AUDIT terminal. Report in ten lines of plain English.
Removes only: the two throwaway `-storage-proof` copies, and the approved copies still left (`remove_row2.txt` and what is left of the 25). Nothing else.
1. **Space first.** Free space fell from 28.6 GB (2:36 AM) to 17.2 GB (5:30 AM) while nothing should have been growing. Find what wrote it: `du -sk` on ~/PMOffloadTmp, ~/PMBackup,
   PM-moved-aside, PM-data, PM-worktrees, ~/.claude, ~/.claude/tmp; files over 100 MB changed since 2:30 AM; `tmutil listlocalsnapshots /`; `sysctl vm.swapusage`. Names and sizes only; remove nothing.
   If OFFLOAD is still writing test unpacks, tell Earl. Under 13 GB free: stop here and report.
2. `bash 04_EXECUTION/MAC_STORAGE/switch_on.sh` from the main folder. It updates the folder (the git fix in `scripts/copies.py` arrives with that), makes and removes a new throwaway, and counts the scratch.
3. `python3 scripts/copies.py retire <path of 20261230T094207Z-storage-proof>`. If it refuses, report the reason; never --force.
4. `python3 -m pytest -q tests/test_copies.py`: expect 29 passed. Report the number.
5. The approved copies that were skipped as "a process is inside": for each print the process (`lsof -a -d cwd -Fpcn`). Do not stop any process. Where nobody is inside, remove as before: leftovers
   moved aside, last commit checked against GitHub or a saved branch, then plain `git worktree remove`. Skip anything in doubt.
6. Report: free space before and after, what grew, how many copies are left, what fills the scratch, what was skipped and why.

# Part 2: approved by Earl 2026-12-30 08:10 PT ("Yes I approve"). Only after steps 1 to 6. For the AUDIT terminal.
Names and proof: `claude/MAC_STORAGE_STATUS_2026-12-29.md` in Earl's project (the cleanup window's page) and `04_EXECUTION/MAC_STORAGE/` here. Cannot see the exact names? Stop and ask; never guess.
Before each one: nobody inside, nothing changed in the last 24 h, proof still true. Copies: leftovers moved aside, then plain `git worktree remove`. Never --force. Skip anything in doubt.
7. `merged2` (scratch) and `PM-scratch`. 0.7 GB.
8. The 6 copies whose data is in the data folder: compare each file's sha256 with the data folder once more, and grep main for any script that still reads the copy. 2.7 GB.
9. The unpacked price files that have a .gz twin: unpack the twin to a stream, match sha256, then remove that one unpacked file. Keep every .gz, every file without a twin, and the last 3 days. 5.0 GB.
10. The 27 row 3 copies, ONLY after OFFLOAD has reported its last upload as proven. 8.3 GB.
11. Report: removed, skipped and why, free space before and after.

# Part 3: approved by Earl 2026-12-30 09:12 PT. For the AUDIT terminal.
12. The 26 copies in `04_EXECUTION/MAC_STORAGE/remove_26.txt` (7.6 GB; short names, each must match exactly ONE registered copy, else skip it). Their unsaved commits and edits are uploaded and
    proven (cleanup window). Before each: not held open, unchanged for 24 h, no script on main reads it (`git grep`). Leftovers moved aside, plain `git worktree remove`, never --force.
