# /session-end: close out a terminal session

**Rewritten 2026-12-22** (SW-11; operator 12-21 22:04 PT: "it's outdated and isn't optimized for the scale or quality of this project
anymore"). The 2026-07..12 text is archived verbatim in `00_ADMIN/RULES_ARCHIVE_2026-12-21/session-end_until_2026-12-22.md`.

**What close-out is for:** the window lands your PR and plans the next wave from your handoff. So close-out has two jobs:
- your work sits in an open PR that passes;
- the handoff tells the window, in numbers with sources, what your block found and what is left.

Everything else is generated or done by the window.

**Budget:** 10 minutes, about 10% of context. Start with `scripts/session_end_timer.sh start`. Run `scripts/session_end_timer.sh check`
before steps 3 and 5. If you hit the budget, commit what's done, write a three-line handoff (task, one-line result, "TRUNCATED AT
BUDGET"), push, and stop.

**When:** at the end of the block, or at ~60% context (Hard Rule 8), whichever comes first.

---

## 1. Decisions (append only)
Append the operator's words, verbatim, to `03_DECISIONS/DECISION_LOG/DECISION_LOG.md` if he ruled on anything in your session. Add your
own judgment calls (a threshold, a scope change, a method choice that changes a result). Use a heredoc append; never `Edit` that file.
150 words at most per row:
```bash
cat <<'EOF' | tee -a 03_DECISIONS/DECISION_LOG/DECISION_LOG.md | scripts/session_end_timer.sh wordcheck DECISION_LOG 150
| YYYY-MM-DD | W1xx.n | One-sentence decision; the operator's words in quotes. |
EOF
```
None? Write nothing.

## 2. Gaps (only what is consequential now)
Register a gap only for a concrete defect on main that affects something live or a test the project runs (DOCTRINE §7, operator 12-21).
An idea or a note goes to `04_EXECUTION/ROLLING_BACKLOG.json`, not the gap log.
- **Ids:** `git fetch origin main` first, then take the next id above the highest GG on origin/main. Two blocks of the same wave collide
  otherwise (W167: GG-2162 / 2163).
- Run `python3 scripts/lib/gg_id_uniqueness_check.py`.
- A gap you fixed: set its status token to `RESOLVED (<date>, W1xx.n: <sha / test / file:line>)`.

## 3. The handoff (written for the window)
Create `11_MEMORY_HANDOFF/SESSION_HANDOFF_<YYYYMMDD>T<HHMM>Z_W<wave>_<n>.md` from `00_ADMIN/TEMPLATES/TEMPLATE_SESSION_HANDOFF.md`.

**Fill every field of the `session-meta` block:**
- `task_id`: the block, e.g. W169.3.
- `tier`: STANDARD if `src/` changed, else MICRO.
- `commit`, `one_line_summary` (120 characters at most).
- `gg_touched`, `adr_touched`, `vision_pillar`, `gap_measure`.
- `gap_delta`: the measured change with its source, or "none".
- `travelled:` which cells, trees, structures and sports now decide differently, and where else this should go (DOCTRINE 1c; `prepush_check` refuses a handoff without it from Wave 183).
- `pattern_sweep` (Hard Rule 13) and `surface_delta` (Hard Rule 14).

**The body has these five sections, 350 words at most, numbers over prose:**
1. **RESULT.** The number(s) your block ended on, each with its source (result file, box result stem, commit, test). If the number is
   still TO RUN, say so here.
2. **METHODS.** The method you used and why, and which failure modes from your `METHODS_LIBRARY.md` sections you checked (COMMON_RULES
   7). Last line: `LIBRARY: <section> - <what the next terminal should know>`, or `LIBRARY: nothing new`.
3. **TO RUN.** Box keys in the order the window should run them, each with what it proves. Installs are named; they run only with the
   operator's approval by name.
4. **OPEN FOR THE WINDOW.** Anything that needs a decision: a route change, a frozen-test question, an approval, a conflict you saw
   with another block.
5. **NOT VERIFIED.** What you did not check, plainly.

## 4. Land it (Hard Rule 17)
1. **Commit, path-scoped:** your block's files and the handoff. Never `git add -A`, `commit -a`, `stash`, `reset --hard` or force-push.
2. **Merge main in:** `git fetch origin main && git merge --no-edit origin/main`. On a conflict in an append-only file (DECISION_LOG, the
   gap log, nav lines), keep both sides. Anything else, resolve it properly.
3. **Run `python3 scripts/prepush_check.py` until it says CLEAN.** Read every FAIL line, not the first few. A failure that also fails on
   origin/main shows as PRE-EXISTING and doesn't block. Name each one in NOT VERIFIED.
4. **Push once.** Open the PR with a body that states the RESULT, TO RUN and the prepush verdict.
5. **Do not wait on CI** (`no_ci_wait.sh` blocks `gh run watch` / `gh pr checks`). Do not merge your own PR; the window lands the wave as
   one PR. Never push to main yourself, except box requests (COMMON_RULES 2) and the claim row in step 5.

## 5. Close the claim and end
- `scripts/session_landed_check.sh` must say `HANDED OFF` (an open PR at your exact HEAD, prepush CLEAN).
- `scripts/close_session_claim.sh "<W1xx.n>" "<one_line_summary>"` writes your claim row straight to main. That's an append-only file no
  PR touches.
- `scripts/sweep_stray_branches.sh 14`: if a branch of yours is unaccounted for, say so in the handoff. Never merge or delete someone
  else's branch.
- **Then end.** Do not run `scripts/generate_session_artifacts.py`: the window runs it on every handoff after it lands the wave, when the
  commits are on main. That writes the nav lines, the claim closure and the checkpoint, with no conflicts between blocks.

---

**The window's side** (WINDOW_RULES 6 and 9): land the wave as one PR, then run `python3 scripts/generate_session_artifacts.py <handoff>`
for each handoff on main, commit, and push once.
