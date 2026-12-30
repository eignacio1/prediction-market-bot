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
