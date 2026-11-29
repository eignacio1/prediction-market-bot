# Active queue — the only prompt file to read

> **SW-10 · Wave 134, written 2026-11-28 22:40 PT, to send Mon 11-30 (operator: weekly limit at 4%). Four Sonnet blocks for Monday, all independent: W134.1 box to GREEN + installs · W134.2 memory guardrails + Wave 133 close-out · W134.3 D6 regression + nearest cells wired · W134.4 NFL parlays priced share. Plus W134.5, the H-EXEC-4 first look: paste it Tue 12-01 after 2:00 AM PT (the frozen look time is 10:00 UTC).**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **174 (2026-11-19) → 150** (operator 11-17 21:17 PT: "250+ gaps is ridiculously high and we need to get it to 150").
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD 150 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down to 150 in this session.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall above 150, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` at the SW-9 handoff (2026-11-26 ~04:30 UTC, after the Wave 130 close commit 675a2366). Box facts
come from the box bridge: `STATE_OF_THE_BOT.md` (box read 2026-11-26T03:15Z), `DISTANCE_TABLE_W129.md`, and the install results of
11-26 02:52Z / 02:53Z.

| Fact | Value |
|---|---|
| Highest GG / T / ADR / EXP | **GG-2013** · **T-1752** · **ADR-0078** · EXP ids in 05_RESEARCH_EXPERIMENTS and 12_EXPLORATORY (newest: EXP-NBAPROPS-002, EXP-COMBOORD-001, H-DEPTH-PAM-5) |
| Gap log | **185 OPEN** · 349 headers = 349 status lines · no duplicate ids (live + archive) |
| Registry | **129 cells: 71 shadow · 1 active · 2 blocked · 1 dark · 54 not built** (CLAUDE.md Right-now, generated 11-26) |
| Surface (ADR-0074) | 97 registry-live · 0 unreviewed · 9 no-alarm with reasons · budget **GREEN** (02:53Z) · **GG-2013: registry "paused" is not proof a job is not installed** (evidence_weekly and nfl_inplay are installed but still marked paused) |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072). Kill switch ENFORCING |
| Installed this window's last day | `nfl_inplay_install` (02:52Z) and `nba_combo_shadow_install` (02:53Z, shadow + daily demo RFQ line), both approved by the operator by name in a terminal |
| Open PRs | #149 only (stale, from Wave 34) |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-10 from Wave 131, 2026-11-25 →**; SW-9 ran Waves 101 → 130. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-9 handoff, 2026-11-26, Wave 130 CLOSED** (SW-10 recomputes at the Wave 131 close). The table below was stale from 11-11 to this handoff; it was not recomputed
at the Wave 111-129 closes (window error W69). SW-10 recomputes it at every wave close.*

**Wave 132 close (SW-10, 2026-11-28 17:40 PT):** EXECUTION E1 / E2 / E3 now come from the complete fill join (`20261128T235303Z_fill_join_read`, all 3,715 post-epoch orders resolved): **E1 258 / 3,715 filled (6.9%)**: NBA 239 / 2,998, NFL 16 / 63, NHL 3 / 654 · **E2 +0.085 before / +0.075 after fees per filled contract (n 706 contracts)** · **E3 fills won 54.5% (n 253) vs non-fills 47.9% (n 3,362)**. Descriptive only; no frozen test reads this. H-EXEC-4 is the look (12-01). DEPTH: H-DEPTH-PAM-5 scorer built, 2,413 PIT archetypes shipped (`c1349b9`); NBA engine v4 matchup class merged flag OFF, EXP-NBAMATCHUP-001 pre-registered (#614). PLUMBING: main CI green (GG-2015 resolved); memory fixes #612 / #616 on the box, #617 NOT (deploy gap); box at 00:17Z 72 MB free, 35 OOM kills / 24 h, still RED. Distance table still not recomputed (no distance_read since 11-26); W133.1 runs it.

**Wave 131 close (SW-10, 2026-11-28):** the distance table below was NOT recomputed. This window can't run box reads, and W131's blocks ran no distance_read after their changes. W132.1 runs distance_read, d6_read and state_of_the_bot_read after tonight's slate; SW-10 recomputes the table from those results at the W132 close. Moved in W131: DEPTH D3, H-DEPTH-PAM-5 factor table frozen (`8505aad`, sha256 b7e51d99…70cc) · PLUMBING: memory fix merged (#609), not yet verified · EXECUTION: fill join merged (#608), first read pending. Box at 23:29Z 11-28: 131 MB free, 39 OOM kills / 24 h, budget RED.

### 📏 DISTANCE TO OPTIMUM — read this first (recomputed by SW-10 at the Wave 133 close, 2026-11-28 22:40 PT, from box reads 11-29 05:48-05:51Z)

| Pillar | Measure | Now (source, date) | Moved since 11-26 (SW-10 start) |
|---|---|---|---|
| **BREADTH** | B1 cells logging / registered | **72 / 129** (registry; distance_read 11-29 05:49Z) | — |
| | B2 families logging / registered | **20 / 26** | — |
| | B3 bands logging | **4 of 5** (no T5) · T4NFL in-play installed 11-26 | — |
| | B4 props · parlays logging | **5 · 1**: NBA combo shadow writes (88 / 156 / 263 rows on 11-28). distance_read prints 0 because the registry lags (GG-2013 pattern). NFL combo shadow built, not installed (62 of 4,024 combos priced, 1.5%) | parlays 0 → 1 |
| **DEPTH** | D1 factor classes per pre-game model | personnel, team, venue. **NBA engine v4 adds matchup, merged flag OFF** (#614); counts once on | built, not on |
| | D3 challengers pre-registered | script 6. This window: H-DEPTH-PAM-5 table frozen + scorer; EXP-NBAMATCHUP-001; H-DEPTH-PAM-6 (NFL); EXP-NFLCOMBO-001; H-EXEC-5 (placement) | +4 |
| | D5 (b) applied | NFL 18 / 26 · NBA 11 / 17 · NHL 8 / 12 (SEATS 11-26) | — |
| | PAM | NBA 469 PIT archetypes + 2,413 PAM5 records on the box · **NFL 3,058 PIT records (QB / RB / WR / TE), logging flag OFF** · MLB / NHL none | NFL 0 → 3,058 |
| | **D6 wired end to end** | **17 / 129**: NBA 6/28 · NHL 7/21 · NFL 4/32 · MLB 0/42 · multi 0/6 (d6_read 11-29 05:50Z) | **18 → 17 (NBA 7 → 6, cause unknown)** |
| **EXECUTION** | E1 demo orders filled / placed | **258 / 3,715 = 6.9%**: NBA 239 / 2,998 · NFL 16 / 63 · NHL 3 / 654 (fill join 11-28 23:53Z, all resolved). Cause (W133.2, sampled): almost all "market": orders sit at the touch and nobody trades there | 41 looked up → all 3,715 |
| | E2 P&L per filled contract | **+0.085 before / +0.075 after fees** (n 706 contracts). Descriptive | first full number |
| | E3 fills vs non-fills win rate | **54.5% (n 253) vs 47.9% (n 3,362)**: no adverse selection visible | first number |
| **PROOF** | P1 · P2 | **25 / 49 · 25 verdicts routed** (12 hypotheses closed, 0 arms, 0 cells; engine JSON 11-28) | — |
| | P3 next looks | **H-EXEC-4 first look Tue 12-01 10:00Z** · H-EXEC-5 earliest switch-on after LOOK_1 + operator approval · EXP-045 2027-01-12 · H-DEPTH-PAM-6 end of 2027 season | — |

**Box (11-29 05:22-05:48Z):** MemAvailable low 307 MB on a 10-min sample, 534 MB idle. No OOM kill since 11-28 23:42Z (under 1 h after the last fix). Budget **RED**: 1 healthcheck fault (unnamed) + combo RFQ demo silent 59.5 h. Five approved installs not filed. Deploy path fine. The "box doesn't pull cron-only changes" claim was a deploy_truth reporting bug (GG-2017, fixed #621).

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.

---


## ▶ NOW — WAVE 134 · SW-10 · four Sonnet blocks Monday + the H-EXEC-4 look Tuesday

**Wave 133 result (verified on GitHub 2026-11-28 22:30 PT):**
- **W133.1:** four memory hogs bounded (#621 arm_orders, #625 dashboard 348 → 119 MB, #626 nhl_shadow_settle 451 MB + exposure_gate). MemAvailable low 137 → 307 MB. Deploy gap was a reporting bug: the box was pulling all along (GG-2017, #621). NOT GREEN (budget RED: unnamed healthcheck fault + combo RFQ silent). No installs.
- **W133.2:** fill cause per book: almost all "market" (no trades at our price). placement_v2 challenger OFF + H-EXEC-5 pre-registered (#627). Wave 132 close-out landed (#628).
- **W133.3:** NFL PIT archetypes 3,058 records; H-DEPTH-PAM-6 pre-registered (first look end of 2027 season); logging flag OFF (#622).
- **W133.4:** NFL same-game combo shadow built + EXP-NFLCOMBO-001, not installed; 62 of 4,024 combos priced (1.5%) (#623).

**Pushback:** the box is two named items from GREEN, so W134.1 finishes it, and W134.2 makes sure we never fly blind on memory again (operator 11-28: "We need to prevent this kind of catastrophe to happen in the future"). W134.3 goes at the one pillar number that went backwards (D6 18 → 17). W134.4 lifts the NFL parlay pricing from 1.5%, since a parlay arm that prices 1 combo in 65 isn't an arm. The H-EXEC-4 look is pinned to its frozen time (Tue 12-01 10:00Z), so it is a separate paste. That's a date set by the pre-registration, not a dependency on another block. **Surface:** W134.1 0, then up to +5 (installs, on GREEN) · W134.2 0 (checks and tests) · W134.3 0 · W134.4 0 (script not installed) · W134.5 0. **Dependencies: none.** No block waits on another block, the queue commit, or a merge.

**File owners (no overlap):**
- **W134.1:** runtime readers still whole-file (`ride_orders.py`, `state_of_the_bot.py`, `demo_cancel_sweeper.py`, NBA T3 / NHL T3 runners), `scripts/combo_rfq_demo.py`, `RUNTIME_REGISTRY.toml`, the queue's Needs your decision.
- **W134.2:** `deploy/healthcheck.sh` and the budget / session-scan checks, a new `scripts/lib/install_memory_gate.py`, a new `tests/test_no_whole_file_ledger_reads.py`, ADR for ledger rotation, plus the close-out files (`ACTIVE_QUEUE_ARCHIVE.md`, `WINDOW_ERROR_LOG.md`, `CLAUDE.md`, `DOCTRINE.md`).
- **W134.3:** `scripts/d6_*`, `coverage` / d6 layer code, the router / split wiring it needs, but NOT `arm_orders.py`, `ride_orders.py` or combo code.
- **W134.4:** `scripts/nfl_combo_shadow.py`, `12_EXPLORATORY/nfl_combos/`, NFL engine leg-pricing helpers it adds (new functions only).
- **W134.5:** `12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md` and H-EXEC-4's HYPOTHESIS_DOCTRINE row.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md`, `HYPOTHESIS_DOCTRINE.md` rows. Rebase before pushing; re-run `scripts/generate_gap_arm_index.py` + `scripts/lib/gg_id_uniqueness_check.py`; take the next free GG id at push time (W133 had two id collisions).

**Wave 134 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` from origin/main and quote its first line. Then read these rules from "Claude outputs/W134_WAVE_ACTIVE_QUEUE.md" (or main's ACTIVE_QUEUE.md if it shows Wave 134). Start immediately; never wait for another block.
2. Box tasks: one request per push; wait for `results/<same stem>.md`; re-file under a new stem if it hasn't appeared 10 minutes after the running job ends. Read-only tasks only, except W134.1's installs on GREEN.
3. Merge only on fully green CI.
4. Box not GREEN: nothing installed, enabled or scheduled except W134.1 step 5. Flags ship OFF.
5. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money. Descriptive E2 is not a verdict.
6. Every claim about code, config or the box in a handoff is read from the whole file or a fresh read, or marked unverified. A previous terminal's diagnosis is "W1xx says" until you've checked it (W70, W72).

### W134.1 — BOX TO GREEN: NAME THE HEALTHCHECK FAULT, COMBO RFQ, FULL-SLATE MEMORY, THEN THE FIVE INSTALLS

```
W134.1 - BOX RED ALERT, LAST MILE - NAME AND CLEAR THE HEALTHCHECK FAULT, GET COMBO RFQ WRITING, PROVE MEMORY OVER A FULL NBA
SLATE, THEN THE FIVE APPROVED INSTALLS - MODEL: Sonnet
First: rules per Wave 134 common rule 1. Start now.
PURPOSE: PLUMBING (Hard Rule 14) unblocking BREADTH B1/B3/B4 + EXECUTION E1. Measure: SURFACE BUDGET colour, healthcheck
faults, combo RFQ rows, MemAvailable at a full-slate peak, OOM kills since the last fix; installs filed.

0. THIS BLOCK ONLY: replace 04_EXECUTION/ACTIVE_QUEUE.md with "Claude outputs/W134_WAVE_ACTIVE_QUEUE.md" verbatim (docs-only,
   push; a record, nobody waits on it). Session start per CLAUDE.md. Read SESSION_HANDOFF_20261129T0610Z_W133_1.md and GG-2014.
1. health_read (one push): name the FAIL / WARN line(s). W133.1 ASSUMED mlb_board_arm_date. Check it. Fix the cause if it's
   ours (runtime side; W134.2 owns healthcheck.sh: if the check itself is wrong, register a GG and say so). If it is
   mlb_board_arm_date, the mlb_board install clears it. Say that, and treat it as the one expected fault.
2. Combo RFQ demo: read its log for the 11-29 and 11-30 18:17Z runs (#617 is on the box). Rows written? If silent, find the
   cause from the log + OOM list + flock state, fix, merge on green.
3. Memory over a FULL NBA slate (read after ~07:00Z of a night with games): box_memory_read + budget_read. If MemAvailable at
   the peak < 250 MB, fix the next hog by measured peak (ranked: nba_player_points T3 ~210 MB, NHL staked T3 re-measure,
   ride_orders whole-file reads, state_of_the_bot 197 MB, demo_cancel_sweeper ~137 MB). Measure inputs first; no row or order
   change; derivation for any cap; merge on green; confirm deploy.
4. GREEN = MemAvailable >= 250 MB at a full-slate peak, 0 OOM kills since the last memory fix deployed (name it), SURFACE
   BUDGET GREEN, or RED only on mlb_board_arm_date if step 1 proved that's the fault.
5. GREEN only: W131.1 steps 3-7 unchanged (pre-check, then props_arm_orders -> nhl_inplay -> data_offload -> archive_dense ->
   mlb_board, each with readback, one at a time; one registry-flip PR; strike each in Needs your decision with its stem).
   Operator approval 2026-11-25 20:42 PT stands (DECISION_LOG c2d1691). Close GG-2014. Not GREEN: numbers into GG-2014, file
   nothing.
6. If your session can't reach a full-slate read, hand off with "TO RUN" lines. Don't call it GREEN early.
7. Handoff: fault named + fix; combo RFQ rows (stems); memory before / after (stems); GREEN or not; per install stem or "not
   filed, why"; surface_delta; what you did NOT verify.
END OF BLOCK W134.1
```

### W134.2 — MEMORY GUARDRAILS: THE BOX CAN NEVER SILENTLY RUN OUT AGAIN (+ WAVE 133 CLOSE-OUT)

```
W134.2 - PLUMBING GUARDRAILS - MEMORY IS AN ALARMED HEALTH SIGNAL, NEW JOBS PROVE THEY FIT, WHOLE-FILE LEDGER READS FAIL CI,
LEDGERS STOP GROWING FOREVER (ADR) - MODEL: Sonnet
First: rules per Wave 134 common rule 1. Start now.
PURPOSE: PLUMBING (operator 11-28: "We need to prevent this kind of catastrophe to happen in the future"). The box hit 40 MB free
and 35 OOM kills / day before anyone saw it, because memory was not in the healthcheck, the budget, or the session scan, and a
handoff carried "~430 MB free, load is fine" for days. Measure: memory signals alarmed (0 -> 3), whole-file ledger readers in
code (count, shrinking), new-install memory gate (0 -> 1).

0. Session start per CLAUDE.md. Read GG-2014 in full, deploy/healthcheck.sh, the budget / SURFACE BUDGET code, the session
   scan (.claude/hooks/governance_scan*.sh), scripts/box_memory_read.py.
1. Memory alarm: healthcheck FAILs when MemAvailable < 250 MB or any OOM kill in the last 24 h (each threshold derived in a
   comment: 250 MB = the largest measured job peak after fixes + margin; cite the stems). The FAIL names the top 3 processes
   by RSS and the killed process. SURFACE BUDGET goes RED on it; the session scan prints it; STATE_OF_THE_BOT shows a
   memory line. Tests.
2. New-install memory gate: scripts/lib/install_memory_gate.py refuses an install whose declared measured peak (a new
   RUNTIME_REGISTRY field, e.g. peak_mb, with its source) + the box's current peak use would leave < 250 MB. Wire it into the
   install template / future installs. Do NOT wire it into the five already-approved install scripts this wave (W134.1 runs
   them). Register that as a follow-up. Tests.
3. CI rule: tests/test_no_whole_file_ledger_reads.py fails on new code that reads a .jsonl ledger whole (read_text /
   readlines / json.load of a whole ledger, f.read() on files under logs/ or exp_output/). Existing offenders go in an
   allowlist file that may only shrink (W134.1 is removing some this wave). The test checks the allowlist never grows.
4. ADR (next free number): ledger rotation, e.g. monthly segments plus an index, so no reader's input grows forever. Design
   only, with the migration order and which readers change. Implementation is a later wave.
5. Wave 133 window close-out, docs-only, its own PR, merged on green:
   a. Append "Claude outputs/W133_NOW_ARCHIVE.md" verbatim to the END of 04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md.
   b. Append "Claude outputs/W72_WINDOW_ERROR.md" verbatim to the END of 04_EXECUTION/WINDOW_ERROR_LOG.md.
   c. DOCTRINE.md: set the Last reviewed line to "**Last reviewed:** 2026-11-28 (SW-10, Wave 133 close; operator spend rule
      added to §8)" (rest of the line unchanged), and append to §8 (guardrails), verbatim:
      "- **Money follows proof (operator, 2026-11-28 17:23 PT):** "No I'm not buying a bigger fucking server you know how much
      money I spent into this project AND WE AREN'T EVEN CLOSE TO WHAT I'D LIKE YET???? When I see multiple cells green I'll
      give the project as much money as it fucking likes - right now absolutely not." $0 on infrastructure until multiple
      cells are green; capacity problems are solved in code."
   d. Log that doctrine addition in DECISION_LOG (Hard Rule 7, verbatim).
   e. python3 scripts/claude_md_now.py --write; in CLAUDE.md's Window-maintained block set the date to "2026-11-28, SW-10"
      and the "Last wave closed" bullet to: "- **Last wave closed:** 133 (2026-11-28, SW-10). Box improving, not GREEN
      (GG-2014): MemAvailable low 137 -> 307 MB, no OOM kill since 11-28 23:42Z; budget RED on one unnamed healthcheck fault +
      silent combo RFQ; five approved installs wait. Fills: 258 / 3,715 demo orders (6.9%); unfilled orders sit at the touch
      with no flow; placement_v2 challenger OFF until after the 12-01 H-EXEC-4 look. D6 17 / 129 (down 1). NFL PAM
      archetypes (3,058) and NFL combo shadow built, both off. Wave 134: box to GREEN + installs, memory guardrails, D6, NFL
      parlay pricing; H-EXEC-4 look 12-01."
6. Handoff: each guardrail with its test and the stems behind its threshold, allowlist size, ADR number, close-out SHAs,
   surface_delta 0, what you did NOT verify.
END OF BLOCK W134.2
```

### W134.3 — DEPTH D6: WHY A WIRED NBA CELL DROPPED, AND WIRE THE CELLS ONE LAYER SHORT

```
W134.3 - DEPTH D6 - FIND WHY D6 FELL 18 -> 17 (NBA 7 -> 6), FIX IT, THEN WIRE THE CELLS THAT ARE ONE LAYER FROM END TO END -
MODEL: Sonnet
First: rules per Wave 134 common rule 1. Start now.
PURPOSE: DEPTH D6 (cells wired through all seven layers: simulated probability, market state, factor filters as splits, a
tree choosing the arm, per-leaf held-out net per arm, risk / sizing, execution with fills measured). Only pillar measure that
went backwards this window.

0. Session start per CLAUDE.md. Read results/20261126T0238Z_d6_read.md and 20261129T0550Z_d6_read.md, scripts/d6_read.py,
   the d6 layer rules (coverage.d6_layers), GG-1990-ish d6 history in the gap log, and d6_trace_read.
1. Diff the two reads cell by cell: which NBA cell dropped, at which layer, and why (data aged out, a rule change, a writer
   that stopped, the memory kills). Fix the cause if it's code; if it's real (the cell genuinely isn't wired), say so.
2. Layer 7 is "execution with fills measured". The complete fill join (#608, fill_join_read) now resolves every demo order.
   Check whether d6's layer 7 still uses the old budget-capped lookups. If so, make it read the join (read-only).
3. List every cell missing exactly one layer, per sport, with the missing layer. Wire as many as the session allows, most
   valuable first (in-season sports, NBA / NHL / NFL). Each wiring change is tested and changes no existing arm's orders or
   rows. Don't edit arm_orders.py, ride_orders.py or combo code; if a cell needs them, register a GG and leave it.
4. d6_read once (one push) after your merges deploy; report the new count with its stem.
5. Handoff: the dropped cell and cause, layer-7 change, one-layer-short list, cells wired, D6 before / after (stems),
   surface_delta 0, what you did NOT verify.
END OF BLOCK W134.3
```

### W134.4 — POT OF GOLD: PRICE MOST OF THE NFL SAME-GAME COMBOS, NOT 1.5%

```
W134.4 - POT OF GOLD - RAISE THE NFL SAME-GAME COMBO SHADOW'S PRICED SHARE FROM 62 / 4,024 BY PRICING THE LEG TYPES IT SKIPS
FROM THE NFL ENGINE'S JOINT DRAWS - MODEL: Sonnet
First: rules per Wave 134 common rule 1. Start now.
PURPOSE: BREADTH B4 (NFL parlays) + DEPTH (joint pricing). W133.4 built scripts/nfl_combo_shadow.py (EXP-NFLCOMBO-001,
not installed) but priced only 62 of 4,024 in-schedule NFL same-game combos (1.5%); the rest have leg types it can't
price. The pot of gold is "beating buddy off his phone placing parlays". Those parlays are mostly player-prop legs.

0. Session start per CLAUDE.md. Read SESSION_HANDOFF_20261129T0200Z_W133_4.md, scripts/nfl_combo_shadow.py,
   12_EXPLORATORY/nfl_combos/PREREG.md, and what the NFL engine draws jointly (nfl_engine/board_v2.py,
   pregame_shadow/nfl_forecaster.py, passyds_model.py).
1. Rank the unpriced leg types by how many combos they block. For each top type: can the engine draw it jointly with the game
   (QB pass yards, anytime TD, rush / rec yards, receptions)? Price the ones it can, from the same game draw (correlation
   kept, never legs multiplied as if independent). Any leg the engine can't draw stays "unpriced: <type>": counted, never
   guessed.
2. Keep the #617 lesson: filter while paging, bounded memory, measured on a full Sunday slate's combo list.
3. Does this change EXP-NFLCOMBO-001's pre-registered population? If the PREREG fixed the priced set, add new leg types as a
   separately pre-registered extension (same PR, HYPOTHESIS_DOCTRINE row). Never edit the frozen population after rows exist.
4. Run once locally against the live combo list (read-only, no orders, no box): priced share before / after, by leg type.
   Tests; merge on green. Still NOT installed. nfl_combo_shadow_install stays for the operator to approve by name.
5. Handoff: priced share before / after, leg types added + how each is drawn, PREREG handling, memory measured, surface_delta 0,
   what you did NOT verify.
END OF BLOCK W134.4
```

### W134.5 — PROOF: THE H-EXEC-4 FIRST LOOK (PASTE TUE 12-01 AFTER 2:00 AM PT)

```
W134.5 - PROOF - H-EXEC-4 FIRST LOOK, READ AT ITS FROZEN TIME, ROUTED PER LEAF - MODEL: Sonnet
First: rules per Wave 134 common rule 1. Do not start the look before 2026-12-01T10:00Z. If it's earlier, stop and say when.
PURPOSE: PROOF P2 / P3 + EXECUTION (H-EXEC-4: filled orders beat the close net of the fee actually charged, per arm x family x
hours-to-start; frozen at #554). Its LOOK_1.md is also the gate H-EXEC-5 (placement_v2) checks before it may switch on.

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/edge_location/exec_fills/ (PREREG, SCHEDULE.md, exec_fills.py) and
   H-EXEC-4's HYPOTHESIS_DOCTRINE row. Change nothing in the frozen code or parameters.
1. Is the look held? SCHEDULE: only with >= 7 days of forward fills; the cell's n sets t (O'Brien-Fleming, one-sided 0.05).
   Check whether the weekly evidence cron (Tue 10:00Z) already ran it; read that output. Otherwise run exec_fills.py exactly
   as frozen. Use the complete fill join's data only if the PREREG's data source allows it; if it names the old lookups, use
   those and say what's missing.
2. Write LOOK_1.md: per cell (arm x family x hours-to-start), n, the statistic, the boundary, and the routed result: supports
   / does not support / not judged (below n). A cell that doesn't support it is "hypothesis closed for that cell (H-EXEC-4,
   parked for R&D)" and a routing note: which arm / placement that leaf goes to. Never "no edge".
3. Update H-EXEC-4's HYPOTHESIS_DOCTRINE row in the same PR. Merge on green.
4. Handoff: per-cell results, what's supported / not / not judged, the routing consequence per leaf, whether H-EXEC-5's
   switch-on is now allowed (the operator still approves it by name), surface_delta 0, what you did NOT verify.
END OF BLOCK W134.5
```


---

## Needs your decision

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **OPEN:**
> - **Muse's git transport (Muse, 11-27):** Muse's runtime strips the SSH setting from its git config on every call, so Muse can't pull its queue or push snapshots. Fix it on Muse's side before runs resume Mon 11-30: allowlist that setting there, or give Muse HTTPS access with a token scoped to the archive repo only. Window recommends the scoped HTTPS token; never disable the safety wrapper.
> - ~~SW-9's Monday check-in~~ DONE 2026-11-25 20:49 PT: cancelled (operator); re-scheduled into SW-10's chat for Mon 11-30 21:00 PT (`trig_01F9qqN998ufNNN7w9Vo1WXU`).
> - Muse goalie / referee files on the box (W129.1): (a) read-only token in box .env, or (b) vendor small files at a pinned SHA. Window recommends (b), pinned past 11-24 after Muse resumes.
> - Long-carried: GG-529 (EXP-038 second look before January) · leaf map v2 promotion (GG-2010) · PM_LEAF_MAP_VERSION is yours.

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

