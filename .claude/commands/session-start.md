# /session-start: open a session

**Rewritten 2026-12-24** (SW-12; operator 17:09 PT: "its outdated, and just like our newly updated /session-end protocol, it needs to get caught up to the current state and scale of our project"). The July to December text is archived verbatim in `00_ADMIN/RULES_ARCHIVE_2026-12-21/session-start_until_2026-12-24.md`.

**What it is for.** Six terminals start at once from one wave. Each needs to know, in two minutes: am I on safe ground, what is my block, who else is running, where is the data. Everything else is the window's job.

**Budget:** 5 minutes and about 3% of context. The old start printed 140 KB of history first.

## A terminal with a block (the normal case)
```bash
scripts/new_session_worktree.sh "w178-1-team-form"     # block id first, then two words; cd into the path it prints
python3 scripts/session_start.py W178.1                # checks, one-page brief, claim
```
The branch name must start with the block id (`w178-1-...`): the close-out finds your branch by it.

**If it says STOP, stop.** It refuses only what loses work: the shared main folder, a base more than 200 commits old, a block that is not on main, or one another terminal has claimed or finished. `--again` is for a terminal that died, not for a warning you disagree with.

**Then read, in this order, and nothing else first:**
1. Your block and the wave header, at the line numbers the brief prints. The header holds the pass rule, the Seals, Dependencies and who owns which file.
2. `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` (one page) and the METHODS sections your block names.
3. The files under the block's `Inputs` and `READ FIRST`.

CLAUDE.md is already loaded. Do not read `DECISION_LOG.md`, `TODO_NEXT.md`, `MEMORY_BANK.md` or the full queue: search them for a name when you need one (Hard Rule 10 still holds: re-read a shared file fresh before you write to it).

**Before any code, two minutes of doubt:**
- Does every input exist and say what the block says it says? Open it. A block can be wrong; tell the window in your handoff and take the nearest honest path.
- Has this been done? `git grep` the idea in `12_EXPLORATORY/` and `HYPOTHESIS_DOCTRINE.md`. If yes, start from it.
- Can the live system feed what I am about to build? If the server never stores an input, say so now.

**Then** commit the Expert sheet, and build. One session, one deliverable (Hard Rule 11). A defect outside it gets a gap if it matters now, or a backlog line. If the block is bigger than one session, say so at the start and name the part you will finish. At the end, or at about 60% context: `/session-end`.

## A session without a block
```bash
python3 scripts/session_start.py task "<the one deliverable> FOR <measure, e.g. D4 or E1, or PLUMBING>"
```
No measure, no claim (Hard Rule 12).

## The strategic window
```bash
python3 scripts/session_start.py window
```
Prints what landed and was decided since the last landing, terminals running, open PRs and the window's last four mistakes. Then CLAUDE.md § "Window start".

## While you work
- Commit your own files by path, early. Never `git add -A`, `commit -a`, `stash`, `reset --hard`, `clean`, or a force-push.
- Downloads go in the main folder's `exp_output/`, which survives your worktree. Two waves lost raw files that lived in a deleted one.
- macOS has no `timeout`: use `gtimeout` or `subprocess.run(..., timeout=N)` (GG-352).
