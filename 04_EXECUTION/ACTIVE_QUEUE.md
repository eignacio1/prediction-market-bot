# Active queue — the only prompt file to read

> **SW-10 · Wave 133: four Sonnet blocks, all independent, all start now. W133.1 box (deploy gap + memory at tonight's peak + installs on GREEN) · W133.2 execution fill rates (challenger, flag off until after the 12-01 look) + Wave 132 close-out · W133.3 PAM into NFL · W133.4 NFL same-game parlays (pot of gold). Written 2026-11-28 17:40 PT.**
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


## ▶ NOW — WAVE 133 · SW-10 · four Sonnet blocks (operator 11-28 17:15 PT: "send 4 ... they all need to be able to run right now - independently of each other")

**Wave 132 result (verified on GitHub 2026-11-28 ~17:30 PT):**
- **W132.1:** box confirmed running #609, #612 and #616 (deploy_truth 00:34Z). #617 (combo RFQ memory) merged but NOT on the box. **Deploy gap: the box pulls only when a file a service uses changes, so cron-only script fixes never land** (deploy_truth 00:58Z: "behind origin/main, no file a service uses differs"). Combo shadow is fine (rows 88 / 156 / 263 on 11-28). Combo RFQ demo hasn't run since 11-26 18:18Z. Post-slate verification and the installs: NOT run.
- **W132.2:** main CI green (GG-2015 resolved); Wave 131 close-out landed (#613).
- **W132.3:** PAM5 archetypes ship to the box; classified / unclassified counted per run; scorer built (synthetic tests only). Box rows not read.
- **W132.4:** NBA engine v4 (matchup class) merged, flag OFF, EXP-NBAMATCHUP-001 pre-registered; GG-2016 (zone data gap).
- **W131.3:** the fill join ran: 3,715 orders, all resolved (see sitrep). No handoff file.

**Pushback:** the box is still RED and one fix can't reach it, so W133.1 fixes the deploy path first: every other memory fix depends on it. The other three are build blocks, and none adds a running component. W133.2's challenger ships flag OFF because turning it on before 12-01 would change which orders fill and contaminate H-EXEC-4. W133.3 and W133.4 are not installed. **Surface:** W133.1 0, then up to +5 installs on GREEN · W133.2 0 · W133.3 0 · W133.4 0 (new script, not installed). **Dependencies: none.** Every block starts now. No block waits on another block, on the queue commit, or on another block's merge. Each reads its rules from "Claude outputs/W133_WAVE_ACTIVE_QUEUE.md" on the operator's machine, or from main once it's there.

**File owners (no two blocks edit the same file):**
- **W133.1:** `deploy/`, `scripts/ops/`, every memory fix (incl. `decision_trees/arm_orders.py` readers, `c8_dashboard/`), `scripts/combo_rfq_demo.py`, `RUNTIME_REGISTRY.toml`, the queue's Needs your decision.
- **W133.2:** `12_EXPLORATORY/exec_placement/` (new), `src/prediction_market_bot/decision_trees/placement_v2.py` (new), plus the close-out files (`ACTIVE_QUEUE_ARCHIVE.md`, `WINDOW_ERROR_LOG.md`, `CLAUDE.md`, `DOCTRINE.md`).
- **W133.3:** `src/prediction_market_bot/pam/nfl_*` (new), `qualitative_data/pam_pit/nfl/`, `12_EXPLORATORY/pam_nfl/` (new).
- **W133.4:** `scripts/nfl_combo_shadow.py` (new), `12_EXPLORATORY/nfl_combos/` (new).
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md` and `HYPOTHESIS_DOCTRINE.md` rows. Rebase before pushing, re-run `scripts/generate_gap_arm_index.py` and `scripts/lib/gg_id_uniqueness_check.py`, and take the next free GG id at push time.

**Wave 133 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` from origin/main and quote its first line. Then read these rules from "Claude outputs/W133_WAVE_ACTIVE_QUEUE.md" (or main's ACTIVE_QUEUE.md if it already shows Wave 133). Start immediately. Never wait for another block.
2. Box tasks: only W133.1 files box tasks this wave, except one read-only request each where a block says so. One request per push; wait for `results/<same stem>.md`; re-file under a new stem if it hasn't appeared 10 minutes after the running job ends (GitHub keeps one pending run per group).
3. Merge only on fully green CI. Main is green as of #613; keep it green.
4. RED box: nothing is installed, enabled or scheduled except by W133.1 step 6 on GREEN. Flags ship OFF.
5. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money. Descriptive E2 is not a verdict.
6. A claim about code or config in your handoff is read from the whole file, or marked unverified (W70).

### W133.1 — BOX: CLOSE THE DEPLOY GAP, MEASURE MEMORY AT TONIGHT'S PEAK, FIX THE NEXT HOGS, INSTALLS ON GREEN

```
W133.1 - BOX RED ALERT - MAKE EVERY MERGED FIX REACH THE BOX, MEASURE MEMORY AT TONIGHT'S NBA PEAK, FIX WHAT'S LEFT, THEN THE
FIVE APPROVED INSTALLS - MODEL: Sonnet
First: rules per Wave 133 common rule 1. Start now.
PURPOSE: PLUMBING (red alert, Hard Rule 14) unblocking BREADTH B1/B3/B4 + EXECUTION E1. Measure: merged-but-not-deployed
count, MemAvailable at NBA peak, OOM kills since the last fix deployed, SURFACE BUDGET colour; installs filed.

0. THIS BLOCK ONLY: replace 04_EXECUTION/ACTIVE_QUEUE.md with "Claude outputs/W133_WAVE_ACTIVE_QUEUE.md" verbatim (docs-only
   commit, push). It's a record, and nobody waits on it. Then session start per CLAUDE.md. Read
   SESSION_HANDOFF_20261129T0045Z_W132_1.md and GG-2014 in full.
1. Deploy gap (W132.1 found it): the box's pull (deploy_truth "no file a service uses differs") skips changes to
   cron-run scripts, so #617 is merged but not running. Read the whole deploy path (the box pull job, scripts/ops/deploy_truth.py,
   GG-1959) and fix it: the box pulls whenever origin/main differs in any file that ANY runtime reads, crons included
   (RUNTIME_REGISTRY lists them). Docs-only changes may still skip service restarts. Test, merge on green, confirm with
   deploy_truth_read that box HEAD = origin/main and #617 is present. Register the gap as a new GG and close it in the same PR.
2. Measure NOW, during tonight's slate (00:00-07:00 UTC is the peak): box_memory_read, then budget_read, one push each.
3. Fix the next-biggest by measured peak RSS, biggest first, until MemAvailable at the peak is >= 250 MB on a fresh read or
   you run out of session: web_dashboard (320 MB), state_of_the_bot (197 MB), the 189 MB arm_orders readers, NHL T3 shadow
   (400 MB). Measure each input first (W70). Stream / bound it, no change to any row or order, a derivation for any cap,
   tests, merge on green, confirm deploy.
4. Combo RFQ demo (silent since 11-26 18:18Z): once #617 is on the box, check whether its next 18:17Z run writes. If the
   session ends first, write "TO RUN: check 11-29 18:17Z combo RFQ log" into the handoff.
5. GREEN = on a read taken during or after the slate: MemAvailable >= 250 MB at the peak, 0 OOM kills since the last memory
   fix deployed (state that timestamp), SURFACE BUDGET GREEN (health's mlb_board_arm_date is cleared by the mlb_board install,
   so treat it as expected until step 6).
6. GREEN only: W131.1 steps 3-7 unchanged (pre-check, then props_arm_orders -> nhl_inplay -> data_offload -> archive_dense ->
   mlb_board, each with its readback, one at a time; one registry-flip PR; strike each in Needs your decision with its stem).
   Operator approval 2026-11-25 20:42 PT stands (DECISION_LOG c2d1691). Close GG-2014 with the GREEN read's stems.
   Not GREEN: write the numbers into GG-2014, file nothing, hand off with the remaining hogs ranked.
7. Last: distance_read, d6_read, state_of_the_bot_read, one push each. Commit the regenerated STATE_OF_THE_BOT.md.
8. Handoff: deploy fix + proof; memory before / after with stems; what each fix was and its measured size; GREEN or not; per
   install stem or "not filed, why"; distance / d6 stems; surface_delta; what you did NOT verify.
END OF BLOCK W133.1
```

### W133.2 — EXECUTION: WHY ORDERS DON'T FILL, PER BOOK, AND A PLACEMENT CHALLENGER (FLAG OFF UNTIL AFTER THE 12-01 LOOK)

```
W133.2 - EXECUTION - FILL RATE PER BOOK: WHY 93% OF DEMO ORDERS NEVER FILL, AND A PRE-REGISTERED PLACEMENT CHALLENGER SHIPPED
OFF - MODEL: Sonnet
First: rules per Wave 133 common rule 1. Start now.
PURPOSE: EXECUTION E1 (fill rate per book) + PROOF P3 (+1 pre-registered execution hypothesis). The complete fill join
(results/20261128T235303Z_fill_join_read.md) shows E1 258 / 3,715 = 6.9%: NHL 3 / 654, NBA total MODEL_FADE 5 / 651, while
NBA spread MOMENTUM fills 73 / 235. An arm that never fills isn't an arm. E2 +0.075 per filled contract after fees and E3
fills winning more than non-fills are descriptive. Don't call them a verdict.

0. Session start per CLAUDE.md. Read the fill join result in full, H-EXEC-4's PREREG (frozen at #554, first look 12-01) and
   its HYPOTHESIS_DOCTRINE row, and how arm orders are priced and cancelled (decision_trees/arm_orders.py, ride_orders.py,
   demo_fill_policy, demo_cancel_sweeper.py). READ ONLY. W133.1 owns those files this wave.
1. Per book (sport x family x arm x side): for every order, its limit price vs the touch and the mid at placement, time
   resting before cancel, and whether the market traded through it. Use only what the ledgers and the join already hold. If
   a field you need isn't logged, say so and register it as a gap. Answer: is the low fill rate placement (too far from the
   touch), lifetime (cancelled too fast), or the market (no flow)? Per book, with n.
2. Build a placement challenger in a NEW module (decision_trees/placement_v2.py): a rule per book that sets limit offset and
   lifetime from step 1, with a derivation for every number (no borrowed real-money constants, GG-1935). Default OFF; no
   import into arm_orders.py this wave. Unit tests.
3. Pre-register it (12_EXPLORATORY/exec_placement/PREREG.md + a HYPOTHESIS_DOCTRINE row, same PR): what it changes (fill
   rate per book) and what it must not cost (net per filled contract after fees, per arm, vs the incumbent, held out). Judged
   n from variance. Explicit: it switches on only AFTER H-EXEC-4's 12-01 first look is recorded, because it changes which
   orders fill. Tests; merge on green.
4. Wave 132 window close-out, docs-only, its own PR, merged on green:
   a. Append "Claude outputs/W132_NOW_ARCHIVE.md" verbatim to the END of 04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md.
   b. Append "Claude outputs/W71_WINDOW_ERROR.md" verbatim to the END of 04_EXECUTION/WINDOW_ERROR_LOG.md.
   c. DOCTRINE.md Last reviewed line -> "**Last reviewed:** 2026-11-28 (SW-10, Wave 132 close; reviewed, no change)" (rest of
      the line unchanged).
   d. python3 scripts/claude_md_now.py --write; in CLAUDE.md's Window-maintained block set the date to "2026-11-28, SW-10" and
      the "Last wave closed" bullet to: "- **Last wave closed:** 132 (2026-11-28, SW-10). Box still RED (GG-2014): fixes #609 /
      #612 / #616 on the box; #617 blocked by a deploy gap (box skips cron-only changes), W133.1 fixing. Complete fill join:
      258 of 3,715 demo orders filled; +0.075 per filled contract after fees (descriptive). PAM5 scorer built; NBA engine v4
      (matchup) merged flag OFF. Wave 133 in flight: deploy gap + memory + installs, fill-rate challenger, PAM into NFL, NFL
      same-game parlays."
5. Handoff: per-book table (top 10 by orders + per-sport totals) with the cause per book; challenger rule + derivations; PREREG
   path, judged n, earliest switch-on date; close-out commit SHAs; surface_delta 0; what you did NOT verify.
END OF BLOCK W133.2
```

### W133.3 — PAM INTO NFL: POINT-IN-TIME NFL PLAYER ARCHETYPES AND A PRE-REGISTERED SPLIT

```
W133.3 - DEPTH / PAM - POINT-IN-TIME NFL PLAYER ARCHETYPES BEYOND THE WR MASS TIER, AND ONE PRE-REGISTERED NFL SPLIT THAT USES
THEM - MODEL: Sonnet
First: rules per Wave 133 common rule 1. Start now.
PURPOSE: DEPTH D5(b) NFL (PAM applied as a tested split) + D3 (+1). Operator: PAM is "piped into every engine"; "obviously
Zubac's 10 rebounds aren't the same as Wembys 10 rebounds". Today PAM is NBA-only (469 PIT archetypes) plus an NFL WR mass
tier (pam/nfl_wr_mass.py). Not a side task.

0. Session start per CLAUDE.md. Read pam/ (nba_pit_archetype.py is the template, nfl_wr_mass.py, schema.py, store.py),
   GRANULARITY_INDEX.md's PAM section, and the NFL engine's player inputs (nfl_engine/, pregame_shadow/nfl_forecaster.py,
   passyds_model.py).
1. Build point-in-time NFL archetypes for the skill positions the NFL engine prices (QB, RB, WR, TE), from free
   play-by-play / player data the repo already uses ($0; anything missing is a registered gap). Signed, fixed features per
   position (e.g. WR: aDOT, target share, air-yards share, YAC over expected, route depth mix; QB: pressure-to-sack, deep
   rate, scramble rate). Fit on seasons <= 2025 only; snapshots as of each game week. Records to qualitative_data/pam_pit/nfl/
   (shipped like W132.3 did for NBA: measure size, public stats only). A test fails on any fit row after 2026-06-30.
2. Pre-register ONE split that uses them (12_EXPLORATORY/pam_nfl/PREREG.md + HYPOTHESIS_DOCTRINE row, same PR): e.g.
   receiver archetype x opponent coverage-tendency on NFL player-prop or team-total leaves, scored per leaf / arm, net after
   costs, forward 2026 rows only, judged n from variance. If judged n can't be reached before the season ends, say so and
   state the first look date (2027), rather than shrinking n.
3. Wire it as a logged field only (no probability change, no new cron): the existing NFL shadow writer adds the archetype per
   player, behind a flag default OFF. Tests; merge on green.
4. Handoff: players / positions classified, features per position, records size + path, PREREG path + judged n + first look,
   D5(b) NFL before / after, surface_delta 0, what you did NOT verify. Never call this money or "PAM built".
END OF BLOCK W133.3
```

### W133.4 — POT OF GOLD: NFL SAME-GAME PARLAYS PRICED FROM THE NFL ENGINE'S GAME DRAWS (SHADOW SCRIPT, NOT INSTALLED)

```
W133.4 - POT OF GOLD - NFL SAME-GAME COMBOS: PRICE EVERY OPEN NFL SAME-GAME COMBO FROM THE NFL ENGINE'S JOINT GAME DRAWS, AS A
SHADOW SCRIPT, PRE-REGISTERED, NOT INSTALLED - MODEL: Sonnet
First: rules per Wave 133 common rule 1. Start now.
PURPOSE: BREADTH B4 (parlay families logging: 1 -> 2 once installed) + DEPTH D3 (+1). Operator: the pot of gold - "big hitters,
longshots, parlays" - is an arm of the same tree now; "beating buddy off his phone placing parlays, that's the first step".
Today only NBA same-game combos are priced (scripts/nba_combo_shadow.py, W126.4).

0. Session start per CLAUDE.md. Read scripts/nba_combo_shadow.py and combo_rfq_demo.py (READ ONLY; W133.1 owns
   combo_rfq_demo.py this wave) and the W110 same-game correlation work, and how the NFL engine produces joint game draws
   (nfl_engine/board_v2.py, forward_test.py).
1. New script scripts/nfl_combo_shadow.py: page Kalshi's open combos while filtering (keep only NFL same-game; never hold the
   full list: the #617 lesson), price each leg set from the NFL engine's joint draws (spread, total, team total, and props
   where the engine draws them), fee-adjusted, and log one row per combo per run (combo id, legs, model p, market p, edge
   after fees, arm the tree would pick: ride / fade / pot-of-gold / no bet). Unsupported leg types: logged as
   "unpriced: <leg type>", counted, never guessed. Bounded memory, measured locally on a full Sunday slate's combos.
2. Pre-register (12_EXPLORATORY/nfl_combos/PREREG.md + HYPOTHESIS_DOCTRINE row, same PR): per leaf, net after costs per arm,
   forward rows only, judged n from variance. If n can't be reached before the season ends, say so and give the 2027 look date.
3. Add nfl_combo_shadow to RUNTIME_REGISTRY as NOT installed, plus an install task stub (nfl_combo_shadow_install) that is
   NOT run. The operator approves it by name later, after the box is GREEN. Tests; merge on green.
4. Optional, read-only, one request: run it once locally against the live combo list (no orders, no box) and report how many
   open NFL same-game combos exist, the leg types, and the priced share.
5. Handoff: combos found / priced / unpriced by leg type, memory measured, PREREG path + judged n + first look, install task
   name for the operator, surface_delta 0, what you did NOT verify.
END OF BLOCK W133.4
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

