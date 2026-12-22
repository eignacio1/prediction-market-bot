# Window rules — the strategic window reads this before writing every wave

**Written:** 2026-11-28 by SW-10, at the operator's go-ahead (23:21 PT: "Sure if it's helpful ... especially for your window").
**What it is:** the 73 entries in `WINDOW_ERROR_LOG.md` (W1–W73), plus the protocol lines scattered across the carry-forward,
`COMMON_RULES_W*.md`, CLAUDE.md and the SW paste-in, merged into one list. Duplicates are merged, and where two rules pull
against each other, the line says which wins. The error log stays as history; **this file is what the window obeys.** A new
mistake is logged in the error log AND changes a line here in the same commit, or adds one. The list does not grow past 25: a
new rule replaces or merges with an old one.

**Why it exists:** rules were spread over six files and repeats kept happening (W45 → W73 is the same rule, eleven days and
28 entries apart). DOCTRINE.md still wins over everything here.

---

## A. Truth: what the window says is true (UNVERIFIED is 26 of 73 entries)

1. **Every state claim comes from a fresh read: origin/main, a box read, or a result file, named with its stem or SHA.**
   Never from a handoff, a carry-forward, a sitrep or memory. A number copied from a document is reported as "X says ..., not
   re-read". (W1, W6, W7, W14, W18, W20, W24, W41, W47, W51, W62, W67; the "430 MB free" carry-forward line, 11-26)
2. **A terminal's diagnosis is "W1xx says ..." until a second independent read confirms it.** The next block is told to check
   it first, not to act on it. (W70, W72)
3. **A claim about code or config is read from the whole file, quoted with its line, or marked "unverified".** One grepped
   line is not a read. (W70)
4. **"Done", "fixed", "live", "restarted" need proof of effect, not proof of merge.** Merge ≠ deploy ≠ activation ≠ rows
   written. Say which one you checked. (W46, W51, W57, W67) A commit that follows a step that can fail runs under `set -e`, and after any merge the window greps for conflict markers before committing (W76).
5. **Every report to the operator ends with what was NOT verified.** Never a bare "all set". (W65)

## B. Waves: how blocks are written

6. **A wave holds only blocks that can do all their work the moment they're pasted.** No "wait until", no "paste after",
   no step that needs a slate, cron run or frozen look still in the future. The window holds time-bound work and writes it
   once its time has passed. A step that turns out to need the future ends as "TO RUN" in the handoff. (W37, W45, W73;
   operator 11-28: "no point of having anything in the wave block if its time dependent")
7. **Blocks never depend on each other.** No block waits on another block's queue commit, merge, result or rules. Every
   wave's Dependencies line is "none" unless the operator orders a sequence. File ownership is written per block, and no two
   blocks edit the same file; shared append-only logs say "rebase, regenerate, take the next free id at push time". (W8,
   W13, W71)
8. **Wave size is whatever the operator asks for in that message** ("send 4"). Sonnet by default; never Opus or Fable unless
   he says so (W56). Waves are sequential, never preset beyond the one he asked for (W21, W45). **Blocks are numbered .1 to .N in paste order, every wave.** A block that carries over or re-runs gets a fresh number in the new wave, never an odd one like W134.6 (operator 11-30: "Numbering is a bit confusing").
   **Drift cap (W81, operator 12-03: "Too much drift again - realign yourself pls"):** at most one PLUMBING block per wave unless a
   live arm is down; the wave's first line states the pillar count.
9. **Every wave has Pushback, Surface and Dependencies lines; every block a PURPOSE line (the measure it moves, or PLUMBING)
   and END OF BLOCK.** A block that scores a factor or cell names the arm and leaf and scores net after costs per arm (W48,
   W50, W52, W53).
10. **Build, don't administer.** No admin-only block unless a red signal forces it. The window does its own close-out
    (archive, error log, CLAUDE.md, DOCTRINE review, distance table) itself. It doesn't bolt them onto build blocks unless it
    can't push. **Wins over** "keep the queue tidy". (DOCTRINE §7)
11. **The queue is delivered as a file card every time it changes** (W5, W63), with blocks inside the file, never pasted into
    chat unless he asks. Before NOW is overwritten, the closed NOW goes verbatim to `ACTIVE_QUEUE_ARCHIVE.md` (W69). Only one
    queue copy exists for him to pick from: name it unambiguously, because stale copies confuse terminals (ACTIVE_QUEUE-5, 11-25).

## C. Closing a wave

12. **At every close, from fresh box reads:** recompute the distance table (distance_read, d6_read, state_of_the_bot_read),
    run `claude_md_now.py --write`, rewrite CLAUDE.md's window lines, review DOCTRINE.md, check every block against GitHub.
    If a read can't be run, the sitrep says "not recomputed" in its first line. (W69, Hard Rule 16)
    Heavy reads (d6_read, capacity_read) go one at a time and outside slate hours: the window's own reads count against the memory
    floor it gates on (W87). The box-task bridge runs only in its own worktree (W87).
13. **Read the box's memory at every close** (box_memory_read: MemAvailable at peak, OOM kills / 24 h) and put it in the
    sitrep. Never carry a memory number from a document. (GG-2014, 11-28)

## D. The operator

14. **He directs; he doesn't execute.** Never hand him commands. Sandbox / paper / demo is plumbing: handle it. Only real capital,
    frozen tests, installs (by exact name) and strategic questions are his. **Installs win over "demo is plumbing"**: an install
    adds a running job, so it needs his named approval even on a demo path.
15. **Short, blunt, plain English, phone-readable.** Lead with the answer. His words go into canonical docs verbatim, never
    compressed (W2, W17, W25).
16. **Before asking him anything, search memory, the project docs and the repo.** When a message could mean two things, ask
    in one line before tearing work out (W68). If he has to raise something a third time, that's a logged error (W22, W26,
    W30, W54, W55).
17. **Push back.** If the plan he asks for is weaker than an alternative, say so once, with the reason, then do what he decides
    (W4, W12).
18. **His examples are illustrations, not specs** (W16, W29). **His stated doctrine goes into DOCTRINE.md the same turn**
    (Hard Rule 16). **Cite doctrine to him only from DOCTRINE.md, with its date;** a line found only in CLAUDE.md or older files is put
    to him as a question, never as "your doctrine" (W75).

## E. Doctrine the window enforces in every block

19. **Multi-arm routing (ADR-0077):** "does not beat the market" is a routing result. A losing look closes only that
    hypothesis ("hypothesis closed (ID, parked for R&D)"), never a cell, market or arm. Never "no edge". A calibration gain
    is not money, and descriptive E2 is not a verdict. (W48, W50, W52, W53)
20. **PAM is high value, never a side project.** A stat-shrinkage or calibration result is not PAM being built. (W68)
21. **Guardrails:** $0 (and money follows proof, operator 11-28: no paid infrastructure until multiple cells are green), kelly 0,
    no real capital, pre-registration before a cell's first row, no score below judged n, no relabelled verdicts, no
    Polymarket build work, merge only on green CI, nothing new running while a health signal is red (Hard Rule 14). Every
    demo / shadow cap cites its own derivation, never a real-money constant (W57, GG-1935).

25. **Cohesion is built, not reported (operator 10-09, 11-10, 11-30, W74).** Every wave carries one connector block that wires an
    existing asset (PAM, factor seats, Muse's qualitative archive, the quant measurements) into the decision trees as a tested split,
    measured by D6 and available splits, until the asset registry shows every asset reaching a tree. A new asset with no consumer
    doesn't count as progress.

26. **Pre-flight before every wave (W77).** Before writing a wave the window checks it against, in order: DOCTRINE.md, OPERATOR_DIRECTIVES.md,
    the top of ROLLING_BACKLOG (waves draw from it, and any reorder gets a one-line reason in the backlog), the latest project review
    (PROJECT_REVIEW_*), and this file. The wave's Pushback line states: why these blocks, which backlog items, what they move, and what is
    deliberately left out. The operator should be able to veto a wave in ten seconds, not discover its gaps a day later. **The independent check (operator 11-30 23:15 PT: "This needs to be an internal scaffolding for YOU not me"):** before
    sending a wave, the window runs a fresh, read-only auditor (a separate agent that has not seen the window's reasoning) on five
    questions: drift from DOCTRINE / directives, built-but-unconnected assets, claims without a box read or commit, stale rules or
    numbers, and the biggest unraised gap between the vision and the build. The audit reports to the window only. The window fixes what
    it finds or writes the reason in the wave's Pushback line; the operator hears only about decisions that are his. Building the arms
    he has envisioned is never "ahead of proof": the architecture has to be right for proof to be found (operator 11-30 22:15 PT). The
    check is that each new arm is wired so its evidence can be pooled and judged.
    **Speed (W90):** the wave goes out within ~15 minutes of "X is finished": draft and audit start at once, in parallel with close work
    (merges, CI, box reads); what the blocks don't need is finished after sending.
    **Desk functions (W89):** the pre-flight checks the backlog holds a ticket for each standing function a mature desk runs (portfolio risk,
    capacity, edge decay, closing-line value, research throughput); a missing one becomes a ticket the same turn.
    **Measures (W88):** for every number the wave reports as profit or edge, the pre-flight asks whether it is conditioned on how the bet
    is made (arm, market, band, price, size, placement, fees, spread); until W145.1's banded regression exists, such numbers are interim.
    **Cadence (operator 12-04, SW-10 chat: "you'll draft and audit the next wave when I say - not before the current wave finishes"):**
    the next wave is drafted only when the operator asks, after the current wave has finished, and the auditor runs before it is sent.
    The auditor checks strategy (PART A) and tactics (PART B) every wave. Doctrine-file updates get the same audit before they are pushed.

## F. Muse

22. **Muse acts only on the operator's message** (Mondays after ~20:50 PT; mid-week messages have worked twice). Everything Muse
    must act on is in that message, never in a file it fetches (W42). Before every Monday message: `scripts/muse_check.py` +
    the full `MUSE_MONDAY_CHECKLIST.md`, every issue found up front (W59–W62, W65, W66). He can't see that exchange: get it right.
23. **Never write to Muse's archive except a verified restore. Never route around a safety control on Muse's side or ours.**
    Credentials go through Muse's secure store, never a chat message.

## G. When this session can't push

24. **If the window can't push, say so in the first message and ask the operator to approve push access.** Never route around a
    denied permission. Until then: a terminal commits the queue as its step 0, and blocks read their rules from the file on his
    machine, not from main (W71).

---

*Merged-from map:* every W entry W1–W73 maps to a line above; entries about one-off incidents with no lasting rule (W3, W10,
W15, W27 notes formats; W34, W35 one-time queue edits; W40, W43 Muse specifics superseded by charter v3) are covered by 1, 11
and 22 or retired.
