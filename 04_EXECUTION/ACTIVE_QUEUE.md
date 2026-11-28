# Active queue — the only prompt file to read

> **SW-10 · Wave 131: three Sonnet blocks, paste each into its own terminal. W131.2 red alert (box memory, then the five approved installs) · W131.3 complete fill join (EXECUTION) · W131.4 freeze the PAM-5 factor table (DEPTH / PAM). Written 2026-11-28 15:40 PT. W131.1 closed, installs NOT filed (GG-2014).**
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

### 📏 DISTANCE TO OPTIMUM — read this first

| Pillar | Measure | Now (source, date) | Moved since 11-06 (start of SW-9) |
|---|---|---|---|
| **BREADTH** | B1 cells logging / registered | **72 / 129** (registry 11-26; 71 shadow + 1 active) | 52 / 108 → 72 / 129 |
| | B2 families logging / registered | **20 / 26** (registry 11-24) | 17 / 19 → 20 / 26 |
| | B3 bands logging | **4 of 5** (no T5). T4 sub-bands: T4NFL in-play installed 11-26 (rows from the 11-26 slate) · T4NHL-ARITH built, install pending · T4M-PROJ idle (MLB) | +T4NFL |
| | B4 props · parlays logging | **5 · 0 → 1** (combo shadow installed 02:53Z; first hourly run after the handoff) | 2 · 0 → 5 · 1 |
| **DEPTH** | D1 factor classes per pre-game model | personnel, team, venue; none of matchup, weather, qualitative in a pre-game model (DISTANCE_TABLE_W129) | split work moved D5b, not D1 |
| | D3 challengers ready | 5 by the script; pre-registered this week: EXP-047-S (SUPPORTED, logging), H-DEPTH-PAM-4, H-DEPTH-PAM-5 (logging), EXP-NBAPROPS-002, EXP-COMBOORD-001 | 5 → 5 (the script undercounts) |
| | D4 engine stage | NFL / NHL / MLB data + engine + test · NBA data + test (ARCHITECTURE_COMPONENTS, 11-25) | MLB none → engine |
| | D5 (a) scaffolds · (b) applied | (a) NFL 8/8 · NBA 8/8 · NHL 7/8 · MLB 4/8 · (b) applied NFL 18 / 26 · NBA 11 / 17 · NHL 8 / 12 (SEATS, 11-25) | (a) MLB 3 → 4 · (b) NFL 14 → 18 |
| | PAM | 469 NBA players with a point-in-time archetype (W130.4) · state tables (W129.4) · operator: "not even 1/4 built out yet" | 0 → 469 |
| | **D6 wired end to end** | **18 / 129** — NBA 7/28 · NHL 7/21 · NFL 4/32 · MLB 0/42 · multi 0/6 (box d6_read 11-26 03:15Z) | 0 → 18 |
| **EXECUTION** | E1 demo orders placed / filled (ADR-0072 forward test since 11-06 epoch) | NBA 1,686 placed, 41 fills looked up = 41 filled · NFL 18 placed, 3 settled · NHL 316 placed, 0 looked up · combos 2 demo fills settled. **Fill lookups ran out of budget, so fills are understated** | MLB-only → three sports + combos |
| | E2 P&L per filled contract, before fees | NBA +0.010 (n 41) · NFL +0.497 (n 3) · combos +0.45 / −0.45 (n 2). Far below any judged n | — |
| | E3 fills vs non-fills | not measured for the winter books (MLB 10-29: 25.4% vs 48.3%) | — |
| **PROOF** | P1 · P2 | **25 / 49 cells at a scored look · 25 verdicts routed** (engine JSON 11-25 13:49Z). Since then: H-DEPTH-PAM-3 and EXP-047-S SUPPORTED; EXP-NFLINPLAY-001 (model vs Kalshi mid) closed; NFL play-level 0 of 74 earned | 12 → 25+ |
| | P3 next looks | **H-EXEC-4 first look 12-01** · weekly evidence look Tuesdays 10:00 UTC (installed 11-20) · EXP-045 2027-01-12 · MLB 2027 looks per `12_EXPLORATORY/mlb_engine/` PREREG | — |

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.

---


## ▶ NOW — WAVE 131 · SW-10 · three Sonnet blocks (operator 11-28: "give me the next wave")

**W131.1 CLOSED 2026-11-25 21:04 PT, installs NOT filed:** the pre-check found the box at 40 MB free, 20 OOM kills in 24 h, SURFACE BUDGET RED (GG-2014). The approval and queue reset landed (`c2d1691`, `4b664c3`).

**Pushback:** the box is RED, so Hard Rule 14 holds every install and new running component until W131.2 turns it green. W131.3 and W131.4 add nothing that runs: one read-only allowlisted box task and one frozen file. A memory fix that changes no arm moves no pillar, but the red alert forces it. The two build blocks go at EXECUTION (the weakest pillar) and PAM. **Surface:** W131.2 0 then up to +5 (installs, only on GREEN) · W131.3 +1 read-only box task, 0 crons · W131.4 0. **Dependencies:** none between blocks, and no block's merge needs another's. Shared files: W131.3 alone edits `scripts/box_tasks.py`; W131.2 alone edits `RUNTIME_REGISTRY.toml` and the queue; W131.4 alone edits `12_EXPLORATORY/pam_archetype/` and its HYPOTHESIS_DOCTRINE row.

**Wave 131 common rules (every block, before anything else):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` from origin/main and quote its first line. It applies unchanged, except where the rules below differ.
2. **Box tasks with three terminals at once:** the workflow queues runs in one concurrency group, and GitHub keeps only ONE pending run. A request pushed while another is waiting can silently replace it. So: one request per push; wait for `results/<same stem>.md`; if it hasn't appeared within 10 minutes of the running job finishing, re-file it under a new stem. Never assume a result you didn't read.
3. RED box: no block installs, enables or schedules anything, except W131.2 step 5 after GREEN. Read tasks are allowed. Run heavy reads outside the NBA slate (00:00-06:00 UTC).
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Every number is scored per arm / leaf, net after costs where money is involved.

### W131.2 — RED ALERT: BOX MEMORY (GG-2014), THEN THE FIVE APPROVED INSTALLS

```
W131.2 - RED ALERT - FIX BOX MEMORY (GG-2014), CONFIRM COMBO ARMS, THEN FILE THE FIVE APPROVED INSTALLS - MODEL: Sonnet
PURPOSE: PLUMBING (red alert, Hard Rule 14) that unblocks BREADTH B1/B3/B4 + EXECUTION E1. Measure: MemAvailable at NBA peak,
OOM kills / 24 h, SURFACE BUDGET colour; then installs filed.

0. Session start per CLAUDE.md (worktree, claim, scan). git fetch; work from origin/main. Read GG-2014 and
   results/20261126T0452Z_box_memory_read.md first.
1. Read the box fresh: box_memory_read, then capacity_read, then budget_read - one push each, wait for each result before the
   next push (a newer push CANCELS an in-flight box run, W130.1).
2. Diagnose before fixing. Window's read of the 04:52Z result (verify it, don't trust it):
   - The "3-4 copies" are mostly sh / flock / timeout wrappers at ~1-2 MB, not duplicate interpreters. Check parent pids. If
     so, fix box_memory_read.py to count interpreters only, and correct GG-2014's text.
   - The real weight: run_nba_pregame_shadow.py --bands T3 (rss 227 MB, PEAK 753 MB, 565 MB in swap on a 1 GB box);
     demo_cancel_sweeper.py (218 MB rss, runs EVERY MINUTE with no flock in deploy/cron_demo_fill.conf);
     nba_engine.live (131 MB rss).
   Find why each one is that big (whole-file loads, unbounded history, import weight) and whether runs overlap.
3. Fix in code, smallest change that works, no behaviour change to any arm's rows or orders: stream / bound what the T3
   pregame shadow loads; flock the sweeper and cut its memory (frequency change only with a written derivation); stagger
   minutes if jobs collide. Every cap change cites its own derivation (GG-1935). Tests; PR; CI green; merge. Confirm the box
   pulled it (deploy_truth_read HEAD).
4. Re-read after the next full NBA slate: box_memory_read + budget_read + silent_arms_read. GREEN means MemAvailable >= 250 MB
   at the NBA peak, 0 OOM kills in the last 24 h, and SURFACE BUDGET GREEN. The two silent NBA combo arms (W126.4 shadow,
   W130.3 RFQ demo) must have rows from that slate, or a found and fixed cause. If not GREEN: stop, write the numbers into
   GG-2014, hand off. Do not install.
5. Only if GREEN: run W131.1 steps 3-7 unchanged (pre-check, then props_arm_orders -> nhl_inplay -> data_offload ->
   archive_dense -> mlb_board, each with its readback, one at a time; registry flips; strike in Needs your decision).
   Operator authorization of 2026-11-25 20:42 PT stands (DECISION_LOG c2d1691).
6. Handoff: memory before / after with result stems; what was fixed and why it was big; combo arms status; per install
   result stem or "not filed, why"; surface_delta; what you did NOT verify. Close GG-2014 only if step 4 was GREEN.
END OF BLOCK W131.2
```

### W131.3 — EXECUTION: COMPLETE FILL JOIN (B-136)

```
W131.3 - EXECUTION - COMPLETE FILL JOIN: E1 / E2 / E3 PER BOOK FROM EVERY DEMO ORDER, NOT A BUDGET-CAPPED SAMPLE - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 131 common
rules in ACTIVE_QUEUE.md NOW.
PURPOSE: EXECUTION E1 (orders filled / placed, per book), E2 (P&L per filled contract, before AND after fees), E3 (win rate,
fills vs non-fills = adverse selection). Today: NBA 41 of 1,686 placed looked up, NFL 3 of 18, NHL 0 of 316
(STATE_OF_THE_BOT 11-26), because scripts/state_of_the_bot.py looks fills up one order at a time under a time budget.

0. Session start per CLAUDE.md (worktree, claim, scan). Backlog B-136.
1. Read how fills are fetched today: scripts/state_of_the_bot.py (fills_by_sport, FILLS_BUDGET_S), the arm-order reader it
   calls, and the paginated pullers that already exist: src/prediction_market_bot/t4_fill_status.py (_paginate
   /portfolio/fills) and scripts/w60_1_cohort_fill_truth.py (fills + settlements, retention horizons). Reuse; don't write a
   third puller.
2. Build one read-only fill join: page through demo GET /portfolio/fills and /portfolio/settlements to the end, once each,
   then join to every post-epoch placed order (epoch 2026-11-06T01:03:42Z) by order_id. Bounded memory (stream pages, don't
   hold raw JSON). Report the oldest fill the venue still returns. If it is newer than the epoch, say so and count the orders
   that can't be resolved. Never call an unresolved order "unfilled".
3. Output per book (sport x family x arm, YES/NO side kept): placed, filled (full / partial), fill rate; settled; P&L per filled
   contract before fees AND after Kalshi's fee schedule (cite the fee formula's source in the code); win rate on fills vs the
   same leaves' non-filled orders at settlement (E3). n on every number. No verdict: no frozen test reads this. It's the
   measurement.
4. Wire it: add a read-only allowlisted box task (name it fill_join_read) in scripts/box_tasks.py with a test, CI green,
   merge. Make state_of_the_bot.py use the join instead of per-order lookups, so the state page's fills line is complete.
5. Run fill_join_read once (00:00-06:00 UTC), then state_of_the_bot_read. Commit the regenerated STATE_OF_THE_BOT.md.
6. Handoff: the per-book table (top 10 books by orders + all-sport totals), oldest fill returned, unresolved count, E1/E2/E3
   before -> after with result stems, surface_delta (+1 read task, 0 crons), what you did NOT verify.
END OF BLOCK W131.3
```

### W131.4 — DEPTH / PAM: FREEZE THE H-DEPTH-PAM-5 FACTOR TABLE BEFORE ANY 2026-27 SCORING

```
W131.4 - DEPTH / PAM - BUILD AND FREEZE THE H-DEPTH-PAM-5 FACTOR TABLE (PLAYER ARCHETYPE x OPPONENT ARCHETYPE) - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 131 common
rules in ACTIVE_QUEUE.md NOW.
PURPOSE: DEPTH D3 / D5(b) NBA (PAM applied as a tested split) + PROOF P3. W130.4 pre-registered H-DEPTH-PAM-5 and turned on the
PAM5 shadow arm, but left its factor table (scripts/pam_pit_factor_table.py -> factors_frozen.json) UNWRITTEN. PREREG §4: if the
table isn't committed with its sha256 before the first 2026-27 PAM5 row is scored, H-DEPTH-PAM-5 is not judged this season.
PAM is the operator's highest-value depth work ("it's not even 1/4 built out yet"). This is not a side task.

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/pam_archetype/PREREG.md in full and
   11_MEMORY_HANDOFF/SESSION_HANDOFF_20261126T0300Z_W130_4.md.
1. Before building: confirm nothing has scored a 2026-27 PAM5 row (grep the ledger readers and any scheduled look for
   PAM5). If something has, STOP and report it. Don't write the table after a look.
2. Build the table exactly as PREREG specifies: training seasons <= 2025-26 ONLY, using the point-in-time archetypes in
   qualitative_data/pam_pit/nba/. No 2026-27 outcome may enter. Add a test that fails if any training row is dated after
   2026-06-30. Change no PREREG parameter. If the PREREG is ambiguous, pick the reading that's most conservative for the
   challenger, write the choice into the handoff, and do not edit the PREREG.
3. Freeze: write factors_frozen.json, record its sha256 in the PREREG's freeze line (the only PREREG edit allowed, and it's
   the one §4 asks for) and in HYPOTHESIS_DOCTRINE.md's H-DEPTH-PAM-5 row, same PR. CI green, merge.
4. Confirm the PAM5 arm is writing: file nba_engine_props_shadow_readback (00:00-06:00 UTC) and report PREGAME_SHADOW_EXP047_PAM5
   rows / last row. Whether it reads the frozen table at run time or needs a code path to: if it needs one, build it behind
   the existing PM_PROPS_PAM5 flag with a test, so it never changes S's probability, and merge it. Change nothing on the box
   beyond the normal 5-minute pull.
5. Handoff: table sha256 + commit, training window, cells in the table, PAM5 rows logging yes/no (result stem), the judged-n
   date the PREREG implies, surface_delta 0, what you did NOT verify. Never describe this as money or as PAM being "built";
   it's one frozen factor for one forward test.
END OF BLOCK W131.4
```

### W131.1 — INSTALL BATCH · CLOSED, NOT FILED (GG-2014) — kept for its steps 3-7 (operator-approved by name 2026-11-25 20:42 PT)

```
W131.1 - INSTALL BATCH - FILE FIVE OPERATOR-APPROVED BOX INSTALLS, ONE AT A TIME, EACH READ BACK - MODEL: Sonnet
PURPOSE: BREADTH B1/B3/B4 + EXECUTION E1 (props demo orders). Activates five approved jobs; surface_delta up to +5.

AUTHORIZATION (operator, verbatim, 2026-11-25 20:42 PT, in the strategic window): "I approve all installs required from the
operator: props_arm_orders_install, nhl_inplay_install, data_offload_install (this also accepts MoneyPuck's terms),
archive_dense_install, mlb_board_install (must run by 2027-03-18)". These five task names and no others.

0. Session start per CLAUDE.md (worktree, claim, scan). git fetch; work from origin/main.
1. Land the queue reset first, in one docs-only commit: replace 04_EXECUTION/ACTIVE_QUEUE.md with the file the operator gives
   you, and append the SW-9 final queue verbatim to the END of 04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md under
   "## SW-9 FINAL QUEUE, 2026-11-26 (archived by SW-10 at Wave 131)" (the operator gives you that file too). Do not edit
   either file's content. Push.
2. Record the approval verbatim in 03_DECISIONS/DECISION_LOG/DECISION_LOG.md (incl. MoneyPuck: free for non-commercial use,
   credit MoneyPuck.com). Push.
3. Pre-check: file 04_EXECUTION/BOX_TASKS/requests/<UTC>_box_memory_read.toml, then <UTC>_budget_read.toml - separate pushes,
   wait for each results/<same>.md before the next push (a newer push CANCELS an in-flight box run, W130.1). STOP and report
   if SURFACE BUDGET is not GREEN or free memory < 250 MB.
4. For each task IN THIS ORDER, one at a time: file <UTC>_<task>.toml with note = "operator approved by name 2026-11-25
   20:42 PT", push, wait for its result; then file the readback, push, wait. If an installer REFUSES (gate, budget), record
   its numbers and move to the next. Do not retry or work around a refusal.
     a. props_arm_orders_install  -> props_arm_orders_readback
     b. nhl_inplay_install        -> nhl_inplay_readback
     c. data_offload_install      -> data_offload_readback
     d. archive_dense_install     -> archive_dense_readback
     e. mlb_board_install         -> mlb_board_readback
5. For each install that verified: flip its RUNTIME_REGISTRY.toml entry to live (one PR for all), regenerate RUNTIME_MAP.md,
   CI green, merge. GG-2013: "paused" is not proof of not-installed; the install result file is the proof.
6. End: budget_read and silent_arms_read again. In ACTIVE_QUEUE.md "Needs your decision", strike each installed item as DONE
   with its result-file stem.
7. Handoff: per install - result stem, installed or refused, gate numbers, readback line; final budget + memory; surface_delta;
   what you did NOT verify (first rows land after each job's next cron tick - say so).
END OF BLOCK W131.1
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

