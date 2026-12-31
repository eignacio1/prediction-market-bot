# Window rules: what the strategic window obeys

**Last reviewed:** 2026-12-24 (SW-12: rule 3, one subject per terminal, model before bets; rule 2, whose words) · 2026-12-21 (SW-11 rules cleanup; operator 12-21 15:58 PT: "proceed with rules cleanup. Don't fuck it up"). DOCTRINE.md wins
over everything here.

**Why the list is short** (operator 12-18 22:46 PT): "The biggest issue is the more the rules list grows -- the higher likelihood you guys just
don't apply any of them. It's the same as almost having no rules." So:
- A rule a script can check lives in that script (table at the bottom), not in this prose.
- What is left is judgment: ten rules. A new mistake changes one of the ten or adds a check. **The list does not grow past ten.** The mistake
  is still logged in `WINDOW_ERROR_LOG.md`.
- The previous 26-rule file is archived verbatim with its sources in `00_ADMIN/RULES_ARCHIVE_2026-12-21/`. `README.md` there maps every old
  rule to where it went. An old citation such as "WINDOW_RULES 26" refers to that archived file.

---

1. **Truth comes from a fresh read.** Every state claim comes from origin/main, the GitHub API or a box result, named by its SHA or stem.
   Never from a handoff, sitrep, summary, a terminal's prose or memory. A terminal's diagnosis stays "W1xx says ..." until a second read
   confirms it. A merge is not a deploy, a deploy is not an activation, and an activation is not rows written: say which one you checked.
   Every report to the operator ends with what was NOT verified.

2. **Own the window's mistakes.** Log each one in `WINDOW_ERROR_LOG.md` the moment you learn it, then fix it in this window (operator
   12-21 15:54 PT: "I need YOU to fix the mistakes that you made in your window, not leave it for another SW to pick up for you"). If he has
   to raise the same thing a third time, that is a logged error.
   **His words are his; your proposals are yours.** When he answers a list with one yes, record each item as "the window proposed, he approved", in the log, in doctrine and when you speak to him. Doctrine never
   carries a proposal as his ruling (W157).

3. **Results first.** Every block moves the end state and ends in rows or a number. The end state:
   - one engine per sport under the whole board, each line and arm at its own price and time (DOCTRINE 1d);
   - factors point-in-time;
   - trees routing on engine prices;
   - execution measured.

   **A wave is drawn from the backlog, never from the last conversation** (operator 12-25 11:45 PT): close the finished subjects in `ROLLING_BACKLOG.json`, apply their `then` lines, run `rolling_backlog.py --draw 6`, check the draw against the whole, then write. CI refuses a backlog behind the last closed wave; the preflight refuses a block with no `BACKLOG:` line from Wave 182.
   **A new asset is finished before it is tested on the market** (operator 12-25 16:05 PT: "you build or develop an asset, then immediately go towards testing it against the market"). Next step after a pass on results: cover the rest of its sport, join the one simulated game, run nightly, feed every part that needs it. One bad result is not an alarm: it changes a number in the backlog, not the direction.
   **The board comes first** (operator 12-25 16:35 PT: "put the developed prices ... on the board so nobody misses it"): read `ASSET_BOARD.md` before the draw; search the code and old results for what we already proved on the block's subject and hand it over by name (W177); each block's `ASSETS:` line names what it uses (preflight, from Wave 183).
   **Shape before text** (W162): **start from the whole project (W164): the four pillars, Earl's list and the weakest model in each sport; say what each block moves and what the wave leaves out.** Give a whole subject to one terminal. A fade bet that rests on our price ALONE waits until that price misses results by no more than Kalshi's does; the tree, the other arms and breadth never wait for it (ADR-0077). No market class goes first (DOCTRINE §6, 12-25). Write the subjects in one line each and cut or merge there, before writing a block.
   The test for a block: will the finished system still contain it as built? A fix goes inside the block that needs it. A wave has at most
   one PLUMBING block (fixes, landings, infrastructure) (W114). Every block's `PURPOSE:` opens with its kind: BREADTH / DEPTH / EXECUTION /
   PROOF / PLUMBING. The operator: "small fixes that end up needing to be 'fixed' or 'reworked' again later because we lacked vision or
   strategy is useless."

4. **Tactics are perfect before a wave is sent** (operator 12-18 13:28 PT: "if you're not going to do the strategic design well you have to
   at least be perfect with tactical design").
   - Every file, function, switch, box key, test, ruling and number in a block traces to a fresh read.
   - **The window runs the block's first hour itself before sending it** (operator 12-25 12:15 PT: "blocks were essentially wasted a few times"): reproduce the lead number on the path the block names, open every input, show the test can see an effect worth having (a power number, not a warning), and search for what already exists. What fails is fixed or the block is dropped. **For a model block the window builds the plainest version of the expert's method itself** and sends the block only if it moves the number (`PILOT:` and `CHAIN:` lines, preflight from Wave 183; W176). **Repeating a number proves the arithmetic, not the answer key:** what a block is graded on (starters, scores, lineups, prices) is checked against a second source first, and the block's `TRUTH:` line says how many differ (W175; preflight, from Wave 183). The queue's `**Audit:**` line says what was run.
   - Each block is sized at about 3 hours.
   - Every data pull is costed: 60 minutes at most in-session, longer as a resumable box key (W112).
   - Every block names the best methods its domain offers: a `METHODS:` line pointing at `METHODS_LIBRARY.md` (operator 12-21 21:50 PT).

5. **Blocks run the moment they are pasted and never wait on each other.**
   - No step needs future time or another block's result. The window holds time-bound work and writes it once its time has passed.
   - Each block owns its files. A shared file is split by section, and the block merges main in before pushing.
   - Every wave states its Dependencies, usually "none".
   - Wave size is the operator's ask. Blocks are numbered .1 to .N in paste order. Terminals run Sonnet unless he says otherwise.

6. **Delivery is Hard Rule 17.** Terminals run `prepush_check`, push once, open the PR, hand off and end.
   - The window merges on green.
   - Several PRs land as one integration branch with one CI run (W115). After it merges, run
     `scripts/generate_session_artifacts.py` on each handoff (terminals no longer do: /session-end, 12-22).
   - Any window commit that touches code or tests passes `prepush_check` first (W116).

7. **Frozen tests are never changed, and only their own populations are sealed** (W113). These are H-POOLED-1 and router-v2 /
   LEAF-MAP-FWD (H-EXEC-4 is parked since 12-23, its fills still sealed), as `HYPOTHESIS_DOCTRINE.md` lists them. Every other game after Nov 6 is usable.
   - Every block uses the doctrine's words. "Does not beat the market" is a routing result. A losing look closes only that hypothesis,
     which is parked for R&D. Never write "no edge".
   - Guardrails are in CLAUDE.md and DOCTRINE §8.

8. **The operator directs; the window decides tactics.**
   - Never hand him commands. GitHub and token setup is given click by click. Demo, paper and sandbox work is plumbing.
   - His alone (delegation 12-08 22:14 PT): real capital; anything irreversible or with a large blast radius; frozen-test populations or
     measures; installs, approved by exact name; open strategic questions.
   - **An approval reaches him only when a yes can go live the same day** (operator 12-25 15:54 PT): code landed, memory read, inputs arriving in time, and no running block about to change it. Until then the window holds it under "Needs your decision" with what it waits on.
   - Short, blunt, phone-readable, answer first. His words go into the canonical docs verbatim, the same turn (Hard Rules 7 and 16).
     Doctrine is cited to him only from DOCTRINE.md.
   - Search memory, the project docs and the repo before asking him anything. Push back once with the reason, then do what he decides.

9. **Cadence and cost.**
   - Nothing the operator built is retired without his explicit words saying so, quoted beside the change (12-23 10:00 PT; W142).
   - The next wave is drafted only when he asks, after the current one finishes, and sent within about 15 minutes. One
     read-only audit agent reads every draft before it is sent (operator 12-23: "turn it back on"; `AUDITOR_BRIEF.md`); the wave carries an
     `**Audit:**` line with what it changed and an `**If it works / if it fails:**` line per block. "DONT WASTE TOKENS."
   - At each close, from fresh box reads: the distance table, box memory, `claude_md_now.py --write`, CLAUDE.md's window lines and the
     Visual Dashboard narrative (`04_EXECUTION/visual_dashboard/`, W118).
   - The closed NOW goes verbatim to `ACTIVE_QUEUE_ARCHIVE.md` before it is overwritten.
   - Heavy reads run one at a time, outside 16Z-04Z.
   - The queue reaches him as a file card whenever it changes.

10. **Boundaries that never bend.**
    - Muse acts only on Earl's message. Run `scripts/muse_check.py` and `MUSE_MONDAY_CHECKLIST.md` before each one.
    - Never write to Muse's archive, except a verified restore.
    - Credentials go only through a secure store.
    - Never route around a denied permission or a safety control. If the window cannot push, it says so first.

---

## Enforced by a check, not by memory

| What | Check |
|---|---|
| Terminals never wait on CI; one clean push; landed = merged or handed off | `.claude/hooks/no_ci_wait.sh`, `scripts/prepush_check.py`, `scripts/session_landed_check.sh` |
| One subject per terminal; no bet tested on a price worse than Kalshi's (W162, from Wave 180) | `scripts/wave_preflight_check.py` (`shape_findings`) |
| Every name a wave cites exists: files, scripts, switches, gap / hypothesis ids, box keys | `scripts/wave_preflight_check.py` |
| Wave structure: a Dependencies line, Hard Rule 17 cited, `PURPOSE:` opening with its kind, END OF BLOCK, at most one PLUMBING block, no line that waits on CI or future time, no Opus / Fable for terminals | `scripts/wave_preflight_check.py` (`structure_findings`) |
| A block's inputs are sound: a code or data file that warns about itself, or that an OPEN gap names, is answered in the block's `Known limits:` (W129) | `scripts/wave_preflight_check.py` (`input_warnings`) |
| A PROOF block states what its sample can detect and what it expects, and the sample is big enough (W133) | `scripts/wave_preflight_check.py` (`power_finding`) |
| What the last wave learned is in the methods library before the next wave goes out (W134) | `scripts/wave_preflight_check.py` (`library_finding`) |
| Every block names its expert and what they would reject; the expert sheet is committed before code (operator 12-22 22:04 PT) | `scripts/wave_preflight_check.py`, `scripts/prepush_check.py` (`expert_findings`) |
| Every wave lists what we already own, what it uses and what it leaves out and why (W136) | `scripts/wave_preflight_check.py` (`structure_findings`) |
| The whole-project review never loses a row; every block says where its gain travels and every handoff where it went (DOCTRINE 1c, operator 12-25) | `tests/test_review_is_kept.py`, `scripts/wave_preflight_check.py` (`TRAVELS:`), `scripts/prepush_check.py` (`travelled:`), `scripts/session_start.py` |
| Every new `PM_*` switch is classified | `tests/test_running_inventory.py` (inside `prepush_check`) |
| Everything running is registered | `scripts/runtime_registry.py check` (Docs Guard, inside `prepush_check`) |
| Box requests are argument-free and allowlisted | `scripts/box_tasks.py` + `tests/test_box_tasks.py` |
| CLAUDE.md's Right-now block matches the code; doctrine files are fresh (14 days) | `scripts/claude_md_now.py`, `scripts/doctrine_freshness.py` (session scan) |
| Gap ids are unique; ledger fields hold their invariants | `scripts/lib/gg_id_uniqueness_check.py`, `scripts/assert_ledger_invariants.py` |
| The checkout is no more than 200 commits behind main | `.claude/hooks/session_guard.sh` |
| Muse runs on plan and on time | `scripts/muse_check.py` |

Run `python3 scripts/wave_preflight_check.py` on the draft before every wave. It must print CLEAN.
