# Wave pre-flight (WINDOW_RULES 1, 2, 3, 26) - filled BEFORE the first block is drafted; committed beside COMMON_RULES_W<n>.md

Every row is a fresh read with its source (origin/main SHA + file:line, a box result stem, or a GitHub API call). Nothing from recall,
summaries, one-line handoff summaries or a terminal's prose (rule 2: "W1xx says ..." until a second read confirms it).

| Item the wave will touch | State now (built / on / off / blocked / closed / ruled) | Source (SHA:file:line or result stem) | Read by |
|---|---|---|---|

**Mechanical gate (runs whether or not the window thinks to):** `python3 scripts/wave_preflight_check.py --text <draft>` must print CLEAN
(or every finding explained in the table) before the auditor sees the wave and before it is sent.

**Vision gap first (operator 12-15 19:33 PT: the "engines never priced our cells" catch came weeks late; structural catches are the window's job):**
- [ ] For each block: which end-state component it moves (one engine per sport pricing the whole board; factors point-in-time; trees routing on
      engine prices; execution measured), and the test "will the finished system still contain this as built?" (no circular rework).
- [ ] Every 5 waves (and at a window's start), refresh the per-sport engine map: what prices each family, what the router sees, which cells use engine
      prices. Last refreshed: 2026-12-15 (Wave 160 pre-flight).
- [ ] Each block sized to about 3 h after every audit change (W109).

Checked before drafting:
- [ ] Each prior block's handoff read in full (findings, decisions, TO RUN), not its one_line_summary.
- [ ] COMMON_RULES delivery line is Hard Rule 17 verbatim: prepush_check CLEAN, push once, open the PR, handoff, end; never wait on CI;
      never "done when merged", "push after every step" or "full suite before push" (operator 12-18).
- [ ] DECISION_LOG rows since the last wave, including rulings Earl gave a terminal directly.
- [ ] HYPOTHESIS_DOCTRINE grep for every measure, mechanism and family the wave tests (closed? licensed? overlapping?).
- [ ] Registry / RUNTIME_REGISTRY / deploy env for every cell, switch or install the wave names (built? on since when?).
- [ ] Every claim about which venue / file / endpoint a number came from, read at the call that fetched it (W101).
- [ ] DOCTRINE.md, OPERATOR_DIRECTIVES.md, top of ROLLING_BACKLOG, newest PROJECT_REVIEW_*.
- [ ] Every factual line in every block (file names, functions, switches, cells, tests, rulings, numbers) traced by the window to a row above.

**Ownership (operator 12-09 13:33 PT):** tactical correctness is the window's, finished before the auditor sees the wave. The auditor shapes
strategy (doctrine drift, what's missing, sequencing, the biggest unraised gap). A tactical must-fix from the auditor is a window error and is
logged in WINDOW_ERROR_LOG the same turn.
