# /strategic-handoff — Strategic window handoff (operator protocol, 2026-10-08)

Run this in the **strategic window** (not a terminal) when the operator says the window's last wave is done and to
hand off, or says "handoff" / "wrap it up" / "new chat". The operator should never have to ask for the deliverables
below by name; producing them IS the handoff. (Operator, 2026-10-08: "give me the operational doc + the paste-in
prompt for the new chat - this should be wired into the protocol somehow so I don't need to keep repeating it.")

A window hands off only after its last wave is **verified**, never when the wave is merely issued (operator,
2026-10-07: "AFTER wave 60 is finished then we'll handoff").

## Steps (in order)

0. **Read `04_EXECUTION/WINDOW_ERROR_LOG.md` first** (ADR-0074, Hard Rule 15) — the incoming window does this before
   writing anything, and names in its first message to the operator the pattern it is most at risk of repeating. The
   outgoing window confirms every mistake it made is a row there (the log, not the carry-forward's §7, is authoritative)
   and updates the pattern tally.

0a. **Read `04_EXECUTION/WINDOW_RULES.md`** — what the window obeys (one list merged from the error log and the protocol files). In
   It has ten rules and an "Enforced by a check" table (rewritten 2026-12-21; old text in `00_ADMIN/RULES_ARCHIVE_2026-12-21/`).
   The next wave is drafted only when the operator asks, after the current wave has landed. One read-only
   audit agent reads every wave draft before it is sent (operator 12-23: "turn it back on"; `04_EXECUTION/AUDITOR_BRIEF.md`), after `scripts/wave_preflight_check.py` is clean. Wave size is his ask; at most one
   PLUMBING block per wave unless it is marked "(OPERATOR-REQUESTED)".

0a. **The review carries over** (operator 12-25 23:26 PT: "so it doesn't get lost in 2 days ... or in 2 months when SW17 is working on 305"): the carry-forward names every open row of `review` in `ROLLING_BACKLOG.json`, what this window
   closed, and what the next one joins first. DOCTRINE §1c is read before the first wave.
0a. **Bring the backlog to the last closed wave first** (`python3 scripts/rolling_backlog.py --check` must pass, `--draw 6` must list real work). The next window draws its first wave from it, not from your prose.
0b. **Read `04_EXECUTION/ROLLING_BACKLOG.json`** (operator 2026-10-30: the rolling backlog, every piece of work in scope in one
   ordered list, shown on the Visual Dashboard). The window owns it: at every wave close it moves tickets (NOW / NEXT / LATER /
   PARKED / DONE), re-orders on the operator's mandates, adds what the wave found, and draws the next wave's blocks from the top
   by lane. The outgoing window hands it over current; the incoming window reads it before writing a wave.


1. **Verify the last wave** against GitHub: every block's results doc, PRs merged + CI green, deploy decisions,
   gap-log parity + uniqueness. Close it in `04_EXECUTION/ACTIVE_QUEUE.md` (results table, sequencing track,
   prompts archived verbatim to `ACTIVE_QUEUE_ARCHIVE.md`). Update the **RUNNING SITREP** at the top of the queue.
   Under NOW, state that the next wave is to be written by the incoming window.
   **Forest check** (same at every wave close, not only at handoff): recompute the DISTANCE TO OPTIMUM table at the top
   of the sitrep (every measure, with source and date, and the "Moved" column), then tally which pillar of CLAUDE.md § "What winning looks like — the operator's north star (four pillars)" each block
   moved (from each handoff's `vision_pillar:` and the results docs), update the sitrep's pillar scoreboard, and tell
   the operator unprompted if two consecutive waves moved no pillar.
   **Surface row:** run `python3 scripts/runtime_registry.py surface` and put live / unreviewed / no-alarm counts in the
   sitrep with the current red signals (healthcheck, silent arms, running-SHA). Hard Rule 14: no wave adds a live component
   while one is red unless its first block fixes it.
   **Wave format (Hard Rule 15):** every wave the window issues carries three lines above the blocks — **Pushback:** the
   strongest reason not to run this wave as planned; **Surface:** components added/retired and the red signals now;
   **Dependencies:** confirmation that no block's merge or input depends on another block of the same wave.
   **Purpose lines:** every block the window writes carries, under its title, `PURPOSE: <measure> — <expected change>`
   (or `PURPOSE: PLUMBING — <why it is needed>`), and its report back states the measured change (Hard Rule 12).
2. **Archive** the current `04_EXECUTION/STRATEGIC_WINDOW_CARRY_FORWARD.md` and `04_EXECUTION/NEW_WINDOW_PASTE_IN.md`
   to `11_MEMORY_HANDOFF/<name>_<YYYY-MM-DD of the outgoing version>.md` (skip if that version was never used).
3. **Rewrite the operational doc** — `04_EXECUTION/STRATEGIC_WINDOW_CARRY_FORWARD.md` — sections:
   §0 North star — a pointer to CLAUDE.md § "What winning looks like — the operator's north star (four pillars)" (never a restatement) plus the distance-to-optimum table at handoff ·
   §1 Role · §2 Protocols (every standing operator rule, with date + his words where short) · §3 Traps ·
   §4 State at handoff (derived by running commands at write time: SHA, max GG/T/ADR/EXP, OPEN count + parity,
   registry counts, capital, books, arms, scheduled jobs) · §5 Arc + what the next wave should be · §6 Open operator
   decisions · §7 What this window got wrong · §8 DO NOT · §9 First actions for the incoming window.
4. **Rewrite the paste-in** — `04_EXECUTION/NEW_WINDOW_PASTE_IN.md` — short, ASCII, self-contained; it must name this
   command so the next window hands off the same way. Template is the current file; update only the window range,
   the handoff time and the FIRST TASK.
5. **Stale-rule sweep:** grep the carry-forward, the paste-in, the queue's standing sections and CLAUDE.md for any rule
   a newer operator directive superseded (2026-10-09 found "calibration mode: not more cells" still in the paste-in
   after the expansion directive). Fix each in place; note it in the DECISION_LOG entry.
5b. **Tension-register review** (ADR-0075): read `02_ARCHITECTURE_DESIGN/TENSIONS/{nfl,nba}.toml` (rules in `TENSIONS/README.md`). Add tensions this wave exposed, mark relieved ones with evidence, flag any relief deferred across two waves. A tension that needs an ADR-0075 definition changed goes to the operator.
6. **DECISION_LOG** entry for the handoff; docs-only commit; push to main.
6b. **Review the window and check the handoff.** One read-only audit agent checks the handoff (operator 12-07; the auditor is back on since 12-23).
   §7 of the carry-forward is the window's frank review, cross-
   referenced to its WINDOW_ERROR_LOG rows. Every §4 figure is re-derived by command at write time, and every path the paste-in names
   is checked to exist on main. The carry-forward carries a dedicated **Muse block** (§10) for the incoming window. Give Earl a
   plain-English review in the chat.
6c. **Land the last wave with `scripts/land_wave.py`** (one integration PR; GitHub calls through REST: GraphQL is blocked from Claude
   Code sessions). Merge on green CI, not on a clean local prepush. Close the wave PRs "Landed via #N". Run
   `scripts/generate_session_artifacts.py` on each landed handoff. Cancel or hand over by name any scheduled task this window owns,
   because tasks fire into the session that made them.
6d. **Refresh Earl's Mac folder** (operator 2026-10-27 21:46 PT; missed at SW-11's handoff, W124). It is his offline reading copy:
   `~/Documents/Claude/Projects/Prediction Markets`. Runs after the handoff commit is on main, through the device bridge.
   - Copy every locally edited, clashing and unpushed file into `_local_backup_<date>/` there and branch the old HEAD as `backup/...`.
   - Ask once for delete permission on that folder (git swaps files by unlinking), saying it is not deleting the project.
   - Check out origin/main's files in batches of about 350 (each bridge call stops at 180 s), then point the folder's `main` at it.
   - Never run `git worktree prune`, `gc` or `clean` there: the terminals' worktrees sit outside the mount and look prunable.
   - Proof goes in the carry-forward §4: folder HEAD = origin/main SHA, branch main, no lock file. No proof, no handoff.
7. **Deliver, in the chat, without being asked:** `SendUserFile` with the carry-forward, the paste-in and
   `ACTIVE_QUEUE.md` (three file cards), then the paste-in text inside a code fence in the reply so he can copy it
   directly. One-paragraph sitrep. No commands for him to run.

## Window number (operator 2026-11-04 22:53 PT)
Every strategic window is numbered SW-n (`04_EXECUTION/WINDOW_REGISTER.md`). At handoff: fill your row (waves, dates, carry-forward path), add the next row (SW-n+1, "current"), and put the number in the carry-forward title, the paste-in and the RUNNING SITREP header. The incoming window states its number in its first message.

## Doctrine check (SW-9, after W48)
The carry-forward states the project's biggest running premise and the strongest evidence against it, and lists what the operator has said he wants that no wave is building. The incoming window repeats both in its first message.

## Muse weekly cycle (operator 2026-11-09)
Every Monday before the operator's Muse reset (~20:50 PT) the window sweeps the archive and prepares one self-sufficient weekly message (04_EXECUTION/MUSE_SETUP_PASTE_<date>.md): 7+ days of pre-checked queue, a reserve, and standing edge-case rules. Read "For Earl's Monday message" at the top of Muse's STATUS.md first.


## Doctrine freshness (operator 2026-11-10 21:45 PT: "This CANNOT keep fucking happening") - added 2026-11-11, SW-9
**Last reviewed:** 2026-12-22 (SW-11 handoff: ten-rule WINDOW_RULES, auditor retired, land_wave). Previously 2026-12-04 (SW-10)
1. The incoming window reads `02_ARCHITECTURE_DESIGN/DOCTRINE.md` right after CLAUDE.md and before writing anything; the outgoing window
   names in its handoff the doctrine changes it made and the DOCTRINE.md date.
2. At every wave close: re-read DOCTRINE.md against what the operator said this wave; anything he stated as doctrine is written into it
   (and CLAUDE.md if it changes rules) in the same turn. Bump its "Last reviewed".
3. Before sending any block: check it against DOCTRINE.md §1 - every factor or cell is scored as a split / leaf of the multi-arm tree, per
   arm, net after costs. A block that scores only "model vs market" is rewritten before it is sent.
4. `scripts/doctrine_freshness.py` (run by the session-start scan) prints stack files older than 14 days as RED; a red line is fixed in
   the same wave.
5. CODE CONFORMANCE (W53, 2026-11-11): at every wave close, check the decision points in code - verdict rules
   (pregame_shadow/calibration_engine.py), cell statuses (c5_execution/market_type_registry.py), order gates and router gating
   (decision_trees/), pre-registration templates, edge-map statuses - against DOCTRINE.md. A contradiction is a red: it goes first in
   the next wave and is named to the operator. The doctrine check (W48) asks whether the premise is right; this asks whether the code
   still says the premise we chose.
6. REPEATED DIRECTIVES (operator 2026-11-10 22:16 PT: "most of the things I've presented in this window, and practically the entire
   project, are all things that have been talked about NUMEROUS times"). The window keeps `04_EXECUTION/OPERATOR_DIRECTIVES.md`: every
   directive the operator has given more than once (DECISION_LOG, project memory, his messages), each with where it lives in DOCTRINE.md,
   the code that implements it, and its status (built / partial / not built / contradicted in code). At every wave close the window
   reads it before writing the next wave, and the wave's first lines name the oldest "not built" or "contradicted" directive and the
   block that moves it - or why not this wave. The operator should never have to raise the same thing a third time; if he does, that is
   a window error logged that turn.
7. CLAUDE.md RIGHT NOW (operator 2026-11-10 22:28 PT: CLAUDE.md is read first, so "it needs to be fucking accurate to the exact state of
   the project AT THAT EXACT MOMENT"). At every wave close, and whenever the state it names changes (a sport's season, an install, a
   wave closing, a doctrine change): run `python3 scripts/claude_md_now.py --write` (the generated part, from code) and rewrite the
   "Window-maintained" lines below the block with today's date. The session scan prints RED when the generated part disagrees with the
   code or either part is over 7 days old. Keep CLAUDE.md lean: history goes to the archive (`00_ADMIN/CLAUDE_MD_ARCHIVE_*.md`) or its own
   file, never back into CLAUDE.md.
8. MODEL TAG PER BLOCK (operator 2026-11-12 15:11 PT: "I naturally use sonnet as the max model anyway, I've found marginal value in
   using Opus or god forbid Fable in the terminals"). Every block's row in the wave table and its first line carry `MODEL: Sonnet`
   (the default - building, measuring, engines, trees) or `MODEL: Haiku` (mechanical: relabels, registry / ledger edits, merges, report
   rewrites, box reads). Never Opus or Fable for a terminal block. Block size stays the operator's 2026-10-30 rule (three parts, ~130
   minutes) - do not re-propose it as new. The operator keeps one long strategy window per scope, by choice (2026-11-12 15:11 PT):
   do not suggest shorter windows to save tokens.
9. STEP BACK BEFORE THE NEXT TEST (operator 2026-11-16 22:18 PT: "It's essentially taking the vision that I've discussed but systemizing
   it - providing the tactical ops behind its structure. Brother that's what I need YOU for"). At every wave close, before writing the next
   wave, read the last three waves' results side by side and ask what they have in common. The same null three times (0 survivors, 0
   wired, a skip reason that keeps growing) is a finding about the METHOD or the PLUMBING, not about the sport: the next wave fixes the
   method; it does not run a fourth test of the same shape. Name it in the wave's DOCTRINE CHECK line. (The pooled-evidence design and
   the "daily breaker" were both visible three waves before the Fable review found them - W57.)
10. LEAD WITH INSIGHT, NOT CEREMONY (operator 2026-11-16 22:21 / 22:23 PT: "I need more from your window" ... "I don't need my Monday
    session limits to get decapitated before I even start due to a full project rerun lol I need my hyper focus to turn into hyper
    intelligent responses from you that are not only SUBSTANTIVE but INSIGHTFUL"). No standing review rituals that burn his usage. In
    every answer, bring the non-obvious read of the evidence in front of you - what it implies, what it changes, what to do - not a
    recap and not a process. One sharp call beats a full rerun.
11. GAP BURNER AT THE TOP (operator 2026-11-17 21:23 PT: "leave the gap burner block somewhere around the top of the Active Queue at all
    times so I don't have to scrub thru the entire thing looking for it"). The "🔥 GAP BURNER" section stays directly under the banner
    of 04_EXECUTION/ACTIVE_QUEUE.md through every wave rewrite; refresh its OPEN count and date at each wave close. Never archive it.
