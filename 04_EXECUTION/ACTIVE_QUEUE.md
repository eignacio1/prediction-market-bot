# Active queue — the only prompt file to read

> **SW-10 · Wave 132: four Sonnet blocks, paste each into its own terminal (W132.1 first: its step 0 commits this queue). W132.1 box memory verify + combo RFQ + installs · W132.2 main CI green + window close-out · W132.3 PAM5 end to end · W132.4 NBA pre-game matchup engine (D1). W131.3 (fill join) is still in flight: let its terminal finish. Written 2026-11-28 16:10 PT.**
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

**Wave 131 close (SW-10, 2026-11-28):** the distance table below was NOT recomputed. This window can't run box reads, and W131's blocks ran no distance_read after their changes. W132.1 runs distance_read, d6_read and state_of_the_bot_read after tonight's slate; SW-10 recomputes the table from those results at the W132 close. Moved in W131: DEPTH D3, H-DEPTH-PAM-5 factor table frozen (`8505aad`, sha256 b7e51d99…70cc) · PLUMBING: memory fix merged (#609), not yet verified · EXECUTION: fill join merged (#608), first read pending. Box at 23:29Z 11-28: 131 MB free, 39 OOM kills / 24 h, budget RED.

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


## ▶ NOW — WAVE 132 · SW-10 · four Sonnet blocks (operator 11-28 15:54 PT: "set up next wave, send 4")

**Wave 131 result (verified on GitHub 2026-11-28 ~16:00 PT):**
- **W131.2:** memory fix merged (#609, `ab772a2`: streamed whole-file loads). The box had not pulled it at 23:49Z (box HEAD `ec45f342`) and memory is unverified. 0 of 5 installs filed. Merged past red CI (GG-2015) on the operator's go-ahead.
- **W131.3:** fill join merged (#608, `ec45f34`). The first `fill_join_read` ran before the box pulled it (file not found); a retry (`20261128T235303Z`) has no result yet. **No handoff: still in flight.**
- **W131.4:** H-DEPTH-PAM-5 factor table frozen (#610, `8505aad`). The PAM5 arm has written 0 rows, and `qualitative_data/pam_pit/nba/records.jsonl` is gitignored, so it is likely NOT on the box.
- **Main CI is red:** GG-2015 (NBA tensions tests) and Docs Guard "Gaps-by-arm index is current". Three PRs were admin-merged past it.

**Pushback:** the box is still RED (131 MB free, 39 OOM kills / 24 h at 23:29Z), and main CI is red. Two of four blocks are repair, which the red alert forces. The build blocks add nothing that runs until GREEN: W132.3's records file is data the existing arm reads; W132.4's challenger ships with its flag OFF. Merging past red CI three times in one wave is how unverified code reaches the box, so W132.2 makes main green first, and every block after it merges only on green. **Surface:** W132.1 0, then up to +5 installs (only on GREEN) · W132.2 0 · W132.3 0 (a data file for an existing arm) · W132.4 0 (flag off). **Dependencies:** no merge dependency between blocks. File owners: W132.1 `RUNTIME_REGISTRY.toml`, the combo RFQ code, the queue's Needs your decision · W132.2 `GOVERNANCE_GAP_LOG.md` status lines, `SEATS/nba.toml`, `NBA_TENSIONS.md`, `CLAUDE.md`, `DOCTRINE.md`, `WINDOW_ERROR_LOG.md`, `ACTIVE_QUEUE_ARCHIVE.md` · W132.3 `.gitignore`, `qualitative_data/pam_pit/`, `12_EXPLORATORY/pam_archetype/` · W132.4 `src/prediction_market_bot/nba_engine/`, `12_EXPLORATORY/nba_matchup_engine/` (new). If two blocks both need a new GG, each appends and regenerates `scripts/generate_gap_arm_index.py` after rebasing.

**Wave 132 common rules (every block, before anything else):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` from origin/main and quote its first line. It applies unchanged, except where the rules below differ.
2. **Box tasks with several terminals:** GitHub keeps only ONE pending run per concurrency group, so a request pushed while another is waiting can silently replace it. One request per push; wait for `results/<same stem>.md`; if it hasn't appeared within 10 minutes of the running job finishing, re-file under a new stem. Never assume a result you didn't read. A request filed within ~5 minutes of a merge may hit the box before it pulls (W131.3: file not found). Read `deploy_truth_read` HEAD first.
3. **Merge only on green CI.** Until W132.2 lands, a red check is acceptable only if it is exactly GG-2015's two tests and/or the gaps-by-arm index guard, and the handoff names it. Anything else red: fix it or stop.
4. RED box: no block installs, enables or schedules anything, except W132.1 step 5 after GREEN. Read tasks are allowed; run heavy reads outside the NBA slate (slate ~00:00-07:00 UTC).
5. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Every number is scored per arm / leaf, net after costs where money is involved. A calibration gain is not money.

### W132.1 — RED ALERT CLOSE-OUT: VERIFY THE MEMORY FIX, FIND THE SILENT COMBO RFQ, THEN THE FIVE INSTALLS

```
W132.1 - RED ALERT - VERIFY #609 ON THE BOX AFTER A FULL NBA SLATE, FIX WHAT'S STILL BIG, FIND WHY COMBO RFQ IS SILENT, THEN
THE FIVE APPROVED INSTALLS - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 132 common
rules in ACTIVE_QUEUE.md NOW.
PURPOSE: PLUMBING (red alert, Hard Rule 14) unblocking BREADTH B1/B3/B4 + EXECUTION E1. Measure: MemAvailable at NBA peak,
OOM kills / 24 h, SURFACE BUDGET colour; combo RFQ rows; installs filed.

0. THIS BLOCK ONLY, before anything else: replace 04_EXECUTION/ACTIVE_QUEUE.md with "Claude outputs/W132_WAVE_ACTIVE_QUEUE.md"
   verbatim (docs-only commit, push), so the other three terminals read Wave 132 from main. Ignore every other ACTIVE_QUEUE
   copy in Claude outputs. Then session start per CLAUDE.md. Read SESSION_HANDOFF_20261128T2355Z_W131_2.md and GG-2014.
1. deploy_truth_read: confirm box HEAD includes ab772a2 (#609).
2. Now, before the slate: diagnose the silent combo RFQ demo (W130.3, silent since 11-26 18:18Z) and combo shadow (W126.4) from
   their logs and the OOM timestamps (box_memory_read now lists them). Fix the cause in code if it's ours (tests, green CI,
   merge). If it's the OOM killer, say which process died and when. Also measure the state-file sizes the readers load.
   W131.2's "why it was big" is an unmeasured hypothesis; make it a number.
3. After a FULL NBA slate (after ~07:00 UTC; if your session can't wait, hand off with step 3 onward marked TO RUN and stop):
   box_memory_read, budget_read, silent_arms_read, one push each. GREEN = MemAvailable >= 250 MB at the slate peak, 0 OOM kills
   in the last 24 h, SURFACE BUDGET GREEN, both combo arms with rows from that slate.
4. Not GREEN: name the next-biggest process by peak RSS with its measured input size, fix the biggest one (stream / bound it,
   no row or order change, a derivation for any cap), merge on green, and write the numbers into GG-2014. Do not install.
   Then hand off.
5. GREEN only: W131.1 steps 3-7 unchanged (pre-check, then props_arm_orders -> nhl_inplay -> data_offload -> archive_dense ->
   mlb_board, each with its readback, one at a time; one registry-flip PR; strike each in Needs your decision with its stem).
   The operator's 2026-11-25 20:42 PT approval stands (DECISION_LOG c2d1691). Close GG-2014. Note: health's only other red
   was mlb_board_arm_date, which the mlb_board install clears.
6. Last: distance_read, d6_read, state_of_the_bot_read (one push each); commit the regenerated STATE_OF_THE_BOT.md. The window
   recomputes the distance table from these.
7. Handoff: memory before / after with stems; combo cause; per install stem or "not filed, why"; surface_delta; what you did
   NOT verify.
END OF BLOCK W132.1
```

### W132.2 — MAIN CI GREEN (GG-2015) + WAVE 131 WINDOW CLOSE-OUT

```
W132.2 - MAKE MAIN CI GREEN (GG-2015 + GAPS-BY-ARM INDEX GUARD) AND LAND THE WINDOW'S WAVE 131 CLOSE-OUT FILES - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 132 common
rules in ACTIVE_QUEUE.md NOW (if main doesn't show Wave 132 yet, wait for W132.1's queue commit).
PURPOSE: PLUMBING (red alert: main CI red; three merges went past it in Wave 131). Measure: main CI conclusion on the latest
commit = success.

0. Session start per CLAUDE.md. Read GG-2015.
1. Find the real cause of both failures: tests/test_tensions.py::test_evidence_cites_an_existing_file_or_gap ('nba',
   'NBA-T10') and NBA_TENSIONS.md != render_tensions.render(SEATS/nba.toml). Check git log on SEATS/nba.toml,
   NBA_TENSIONS.md and the test (W125.3 / W125.4 / W126.2). Fix the DATA to satisfy the test (cite a real file or gap for
   NBA-T10; regenerate NBA_TENSIONS.md from the renderer). Never weaken or skip a test.
2. Fix Docs Guard "Gaps-by-arm index is current": run scripts/generate_gap_arm_index.py and
   scripts/lib/gg_id_uniqueness_check.py; commit the regenerated index.
3. PR; CI fully green (all jobs, including Docs Guard); merge. Then confirm main's latest-commit CI is green and close GG-2015
   with the run URL.
4. Window close-out, docs-only, its own PR after step 3, merged on green:
   a. Append to 04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md, verbatim, the file "Claude outputs/W131_NOW_ARCHIVE.md" (the Wave 131
      NOW section; heading already in it).
   b. Append to 04_EXECUTION/WINDOW_ERROR_LOG.md, verbatim, the file "Claude outputs/W70_WINDOW_ERROR.md".
   c. 02_ARCHITECTURE_DESIGN/DOCTRINE.md: change only the Last reviewed line to
      "**Last reviewed:** 2026-11-28 (SW-10, Wave 131 close; reviewed, no change)". Everything after it on that line stays.
   d. python3 scripts/claude_md_now.py --write; then in CLAUDE.md replace the "Window-maintained" block's heading date with
      "(as of 2026-11-28, SW-10; ...)" and its "Last wave closed" bullet with:
      "- **Last wave closed:** 131 (2026-11-28, SW-10). Box RED (memory, GG-2014): the five approved installs wait on W132.1.
        H-DEPTH-PAM-5 factor table frozen (8505aad). Complete fill join merged (#608), first read pending. D6 18 of 129 (box
        2026-11-26; not re-read since). Wave 132 in flight: memory verify + installs, main CI green, PAM5 end to end, NBA
        matchup engine (D1)."
5. Handoff: CI before / after with run URLs, GG-2015 cause, files landed in step 4 with commit SHAs, what you did NOT verify.
END OF BLOCK W132.2
```

### W132.3 — PAM: PAM5 END TO END (ARCHETYPES ON THE BOX, ROWS LOGGING, THE SCORER BUILT)

```
W132.3 - DEPTH / PAM - GET H-DEPTH-PAM-5 LOGGING CLASSIFIED ROWS ON THE BOX AND BUILD ITS FROZEN SCORER - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 132 common
rules in ACTIVE_QUEUE.md NOW (if main doesn't show Wave 132 yet, wait for W132.1's queue commit).
PURPOSE: DEPTH D5(b) NBA (PAM applied as a tested split, per leaf) + PROOF P3. W131.4 froze the factor table (8505aad) but:
the PAM5 arm has 0 rows; qualitative_data/pam_pit/nba/records.jsonl is gitignored (.gitignore:96 *.jsonl), so the box
likely has no archetypes and would log every player unclassified; and the scorer that applies the table doesn't exist.
PAM is the operator's highest-value depth work. Not a side task.

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/pam_archetype/PREREG.md and SESSION_HANDOFF_20261128T2355Z_W131_4.md.
1. Get the point-in-time archetypes onto the box, the way the bot already ships small data: a narrow .gitignore exception
   for qualitative_data/pam_pit/nba/*.jsonl if the files are small (measure; this repo is public, so confirm nothing in
   them is private or licensed - public box-score stats only) or a generation step the box already runs. No new cron. The
   arm must read the archetypes as of each game date (point in time), never a later snapshot. Add a test for that.
2. Make an unclassified player a counted, reported number (not a silent default): the arm's run line reports classified /
   unclassified per run.
3. Build the H-DEPTH-PAM-5 scorer exactly as PREREG specifies (the frozen table, its sha256 checked at load, the decision rule,
   judged n 1,100). Unit-test it on SYNTHETIC rows only. Do not run it on 2026-27 rows; the look is at judged n.
4. CI green; merge. After the box pulls (deploy_truth_read HEAD), and after the next NBA game window opens, run
   nba_engine_props_shadow_readback (one push) and report PAM5 rows written and classified share. If no window has opened yet,
   say so; don't call it broken.
5. Update H-DEPTH-PAM-5's HYPOTHESIS_DOCTRINE row (scorer built; logging status) in the same PR as step 3.
6. Handoff: records shipped (size, path), rows / classified share with stem, scorer path + tests, surface_delta 0, what you
   did NOT verify. Never call this money or "PAM built".
END OF BLOCK W132.3
```

### W132.4 — DEPTH D1: AN NBA PRE-GAME ENGINE THAT CONDITIONS ON MATCHUP (CHALLENGER, FLAG OFF)

```
W132.4 - DEPTH D1 - BUILD AN NBA PRE-GAME CHALLENGER ENGINE THAT CONDITIONS ON THE MATCHUP FACTOR CLASS, PRE-REGISTERED,
SHIPPED WITH ITS FLAG OFF - MODEL: Sonnet
First: read 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md from origin/main, quote its first line, then the Wave 132 common
rules in ACTIVE_QUEUE.md NOW (if main doesn't show Wave 132 yet, wait for W132.1's queue commit).
PURPOSE: DEPTH D1 (factor classes a pre-game model conditions on: matchup 0 -> 1 for NBA) + D3 (+1 challenger). D1 is empty for
every sport: no pre-game model conditions on matchup, weather or qualitative factors; today matchup exists only as tree splits
(H-DEPTH-NBA-S2 shot-zone matchup). The operator's bar: "we can't even tell which PG's shoot better in the mid range with 2
minutes left when their lineup is filled with defensive players against a team ranked #4 in defensive rating but #22 in
perimeter shooting" (DOCTRINE 1b). This block puts matchup INSIDE the engine's game simulation, not only in a split.

0. Session start per CLAUDE.md. Read the NBA engine (src/prediction_market_bot/nba_engine/, v3 = the current shadow), the
   H-DEPTH-NBA-S1..S5 rows in HYPOTHESIS_DOCTRINE.md and their EXP (nba_depth_splits), and SEATS/nba.toml. Do NOT edit
   SEATS/nba.toml (W132.2 owns it this wave).
1. Design the matchup class as point-in-time team-vs-team inputs that change the simulated possessions: offense shot-zone mix
   x opponent zone defence, pace interaction, opponent defensive rating split by perimeter / interior. Every input is as-of
   the game date. Free data already in the repo first ($0); anything missing is a registered gap, not a purchase.
2. Pre-register before any forward row (12_EXPLORATORY/nba_matchup_engine/PREREG.md + its HYPOTHESIS_DOCTRINE row, same PR):
   challenger = v3 + matchup class; compared per cell and per leaf as an INPUT to the tree (does it change which arm a leaf
   gets, net after costs), with calibration reported last; judged n derived from variance, forward 2026-27 rows only.
   Training and fitting may use seasons <= 2025-26 only (every NBA season through 2025-26 has been read; nothing on them is
   judged). Add a test that fails on any post-2026-06-30 training row.
3. Build it as engine v4 behind a flag in the existing v3 runner, default OFF, logging to its own ledger beside v3 when on.
   Measure its peak memory on the slate's largest input locally and report it: the box is at its memory limit, so the
   flag is turned on only after the box is GREEN (W132.1), by the window, as a named step in a later wave.
4. Tests; CI green; merge. Changes nothing on the box while the flag is off. Verify that claim in the handoff with the code
   path.
5. Handoff: inputs used (with as-of rule), PREREG path + judged n + first look date, peak memory measured, D1 before / after
   (NBA: personnel, team, venue -> + matchup, once on), surface_delta 0, what you did NOT verify.
END OF BLOCK W132.4
```

---

### W131.3 — STILL IN FLIGHT (carried from Wave 131; let its terminal finish)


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

