# Common rules: every wave block (standing)

**Last reviewed:** 2026-12-21 (SW-11 rules cleanup). This file replaces the per-wave `COMMON_RULES_W<n>.md` copies. Those stay as history
and no new ones are written. A wave adds only its block-ownership table, in its own header in `ACTIVE_QUEUE.md`. CLAUDE.md's Hard Rules
apply as always. Anything a script enforces is not repeated here.

1. **Delivery is Hard Rule 17.** Run `python3 scripts/prepush_check.py` until it says CLEAN. A failure that also fails on origin/main shows
   as PRE-EXISTING. Then push ONCE, open the PR, write the handoff, and END. Never wait on CI. Close-out is `/session-end` (rewritten 12-22).
   **Run tests yourself, in the foreground** (window rule, SW-12 12-29): only the files you changed while building, prepush once at the end. Never a monitor or background shell for tests (a hook blocks it).
2. **Box runs are yours.**
   - Commit `04_EXECUTION/BOX_TASKS/requests/<stem>.toml` straight to main (docs-only), one per push, outside 16Z-04Z, and read `results/`.
   - A key you need that is not on main yet goes in your PR; list it as TO RUN.
   - If the time window closes, hand off as TO RUN.
3. **Admissibility.** Games after Nov 6 are usable. Only the frozen tests' own populations stay sealed until their looks:
   - H-POOLED-1: MODEL_FADE × NFL_SPREAD / NBA_SPREAD / NHL_PUCK_LINE from 12-14;
   - H-EXEC-4 (parked 12-23, still sealed): demo fills from 11-20;
   - router-v2 / LEAF-MAP-FWD: arms from 11-06.

   Verify these in `HYPOTHESIS_DOCTRINE.md`. A frozen test is never changed.
4. **Data pulls:** 60 minutes at most in-session. Anything longer runs as a resumable box key.
   Data git does not hold goes in the data folder, never only in your copy: `python3 scripts/data_store.py path <rel>` says where. A finished copy is
   removed 6 idle hours after its PR closes; what it still holds is saved to `PM-data/blocks/<copy>` first (`scripts/copies.py`).
5. **Files:** edit only the files your block owns (the wave header's table). On a shared file, keep the other blocks' parts. Merge main
   INTO your branch before the push. Never force-push, `git add -A` or `stash`.
6. **Unchanged:** challenger only; Kelly 0; no real capital; the window installs; a new `PM_*` switch is classified in
   `scripts/running_inventory.py` (prepush_check fails otherwise).
   **From Wave 183, finished means the bot decides differently** (operator 12-25): your handoff names the shadow or demo decisions that changed and one game that shows it. "Passed, off" is reported as not finished. Your block's `TRAVELS:` line says where else the gain goes; the handoff's `travelled:` line says where it went (DOCTRINE 1c).
7. **Methods.** Every block's `METHODS:` line names sections of `04_EXECUTION/WAVE_BLOCKS/METHODS_LIBRARY.md`. It is light: not a PDTP run.
   - **Load the expert first.** Commit a `## Expert sheet` (what goes in it: the library's "How a block uses it") before any code, pull or
     score. `prepush_check` refuses a handoff without one, or with one committed after the code.
   - **The expert builds, he does not patch** (182.2, 12-25). The sheet names the model this specialist would start from, and you build that. A straight line fitted to the leftover error of
     an older price is a patch: only as a comparator, never as the block.
   - **Work the chain in order: load, diagnose, build, calibrate, judge.** Diagnose where the misses are before choosing what to build. A version that fails on the fitting seasons sends you back to the
     diagnosis with a reason, not to the write-up. The judged seasons are opened once, at the end. One failed version in half an hour is not a finished block.
   - Search the web for current best practice on your specific question, 10 minutes at most.
   - Use the library's Toolbox before writing your own bootstrap, fee, shrinkage or replay code.
   - In the handoff, name the method you used, why, and which of the section's failure modes you checked.
     End with one line: `LIBRARY: <section> - <what the next terminal should know>`, or `LIBRARY: nothing new`.

**The board (operator 12-25).** `session_start.py` prints what we already built for your sport. Use it; do not rebuild it. If you build a price, model or tool, add its `[[built]]` row in `ASSET_REGISTRY.toml` (what it does, how much better, who should use it next), run `python3 scripts/asset_board.py --write`, and commit both. CI fails without it.

## Tested on the whole board (DOCTRINE 1d, operator 2026-12-30)
A test of an asset, arm or idea reports the tree, not only its average: root, then sport, bet type, band, side and price, then the situation the thing is about; at each leaf games, decisions changed, and the result after costs where results may be read.
One question at the root is judged, declared first. Leaves describe. Count games, not bets. Until the shared board test exists (next wave's first job), do it for your own sport's whole board and say which branches you could not reach.
