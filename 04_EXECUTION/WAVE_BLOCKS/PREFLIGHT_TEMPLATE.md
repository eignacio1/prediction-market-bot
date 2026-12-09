# Wave pre-flight (WINDOW_RULES 1, 2, 3, 26) - filled BEFORE the first block is drafted; committed beside COMMON_RULES_W<n>.md

Every row is a fresh read with its source (origin/main SHA + file:line, a box result stem, or a GitHub API call). Nothing from recall,
summaries, one-line handoff summaries or a terminal's prose (rule 2: "W1xx says ..." until a second read confirms it).

| Item the wave will touch | State now (built / on / off / blocked / closed / ruled) | Source (SHA:file:line or result stem) | Read by |
|---|---|---|---|

**Mechanical gate (runs whether or not the window thinks to):** `python3 scripts/wave_preflight_check.py --text <draft>` must print CLEAN
(or every finding explained in the table) before the auditor sees the wave and before it is sent.

Checked before drafting:
- [ ] Each prior block's handoff read in full (findings, decisions, TO RUN), not its one_line_summary.
- [ ] DECISION_LOG rows since the last wave, including rulings Earl gave a terminal directly.
- [ ] HYPOTHESIS_DOCTRINE grep for every measure, mechanism and family the wave tests (closed? licensed? overlapping?).
- [ ] Registry / RUNTIME_REGISTRY / deploy env for every cell, switch or install the wave names (built? on since when?).
- [ ] Every claim about which venue / file / endpoint a number came from, read at the call that fetched it (W101).
- [ ] DOCTRINE.md, OPERATOR_DIRECTIVES.md, top of ROLLING_BACKLOG, newest PROJECT_REVIEW_*.
- [ ] Every factual line in every block (file names, functions, switches, cells, tests, rulings, numbers) traced by the window to a row above.

**Ownership (operator 12-09 13:33 PT):** tactical correctness is the window's, finished before the auditor sees the wave. The auditor shapes
strategy (doctrine drift, what's missing, sequencing, the biggest unraised gap). A tactical must-fix from the auditor is a window error and is
logged in WINDOW_ERROR_LOG the same turn.
