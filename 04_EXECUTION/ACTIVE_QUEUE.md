# Active queue — the only prompt file to read

> **SW-10 · Wave 138 (12-02 19:55 PT): five Sonnet blocks, 138.1-138.5, all independent, all runnable the moment they're pasted. Wave 137 closed (all six merged). Box NOT GREEN yet (GG-2030; GREEN read after tonight's slate); five approved installs wait on it. Muse dark to 12-07.**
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

### 📏 DISTANCE TO OPTIMUM — read this first (SW-10, Wave 133 close 11-28 22:40 PT; D6, B4 and box rows updated at the Wave 134 close 11-30 17:45 PT from box reads 12-01 00:22-01:33Z)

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
| | **D6 wired end to end** | **19 / 129** (d6_read 12-03 03:20Z): NBA 7 · NHL 7 · NFL 5 · MLB 0 · multi 0. **NBA layer 1 15 → 24** (W137.2); the 12 NBA prop cells stop at layer 2 (market state, B-148) | layer 1 +9 |
| **EXECUTION** | E1 demo orders filled / placed | **453 / 6,931 = 6.5%**: NBA 421 / 5,833 (7.2%) · NFL 16 / 63 · NHL 16 / 1,035 (1.5%) (fill join 12-03 01:51Z) | more orders, same rate |
| | E2 P&L per filled contract | **+0.059 before / +0.049 after fees** (n 1,273 contracts, 451 settled; fill join 12-03). H-EXEC-4 forward export: +0.079, interval [-0.089, +0.202], 294 fills / 70 games | down from +0.075, interval spans 0 |
| | E3 fills vs non-fills win rate | **52.1% (n 451) vs 48.4% (n 4,677)**: no adverse selection visible | — |
| | **PRIZE** ($/day ceiling at $10k, real fills) | **$163 [-$213, +$539], spans 0; 0 / 54 cells judged** (capacity_read 12-03 01:45Z; W137.6). Ceiling, not sizing; Kelly 0 | new row (paper ceiling 11-20: ~$1,300) |
| **PROOF** | P1 · P2 | **25 / 49 · 25 verdicts routed** (12 hypotheses closed, 0 arms, 0 cells; engine JSON 11-28) | — |
| | P3 next looks | **H-EXEC-4 Look 2 Tue 12-08 10:00Z** (Look 1 = continue) · H-EXEC-5 switch-on: gate met, operator's call · EXP-045 2027-01-12 · H-DEPTH-PAM-6 end of 2027 season | Look 1 done |

**Box (W134.6, 12-01 00:22-00:45Z):** SURFACE BUDGET **GREEN** (97 live); 0 OOM kills since #633 (11-29 06:53Z); combo RFQ writing again (11-29 and 11-30: 12 quoted, 6 executed each). Slate-peak memory **not yet measured**: the 1/min sampler went live 12-01 00:44Z (first sample 105 MB, mid-slate). GREEN needs tonight's slate read. Five installs wait on it. NFL combo shadow prices 2,847 of 87,938 live combos (3.2%, was 0.2%), still not installed. Memory guardrails live (#638: alarm, install gate, ledger-read CI test, ADR-0079).

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.

**Wave 137 close (SW-10, 12-02 19:40 PT):** distance recomputed (`distance_to_optimum.py` + box d6_read 12-03 03:20Z). Moved: D6 NBA layer 1 +9; E rows refreshed from the fill join; PRIZE row added. The forest read: **the evidence rate binds** (W137.1 calendar). Wave 138 attacks it directly (138.1) and finishes the connectors 137.1 / 137.3 left open (138.2). Box GREEN read: after tonight's slate.

**Close notes (SW-10, 12-01 02:45 PT):** the distance table was NOT recomputed at the Wave 135 or 136 closes (rule 12). From W136.4 on, `distance_read` computes E1-E3 from the fill join and marks rows STALE after 7 days. The window recomputes the table at the Wave 137 close from one distance_read. PAM row correction: NHL now has 853 players / 1,814 PIT records (W136.2), not "none". **Box 12-01 (mem_sample_read 10:31Z, 587 samples since 00:45Z): min MemAvailable 29 MB at 10:24Z (run_nba_pregame_shadow_settle.py 519 MB), 30 samples under 250 MB, 0 OOM kills (swap absorbed it); at 10:31Z run_evidence_weekly.py rss 537 MB, peak 736 MB, swap 773 MB. NOT GREEN. The five installs were not filed.**

## ▶ NOW — WAVE 138 · SW-10 · five Sonnet blocks, 138.1-138.5 (operator 12-02 19:19 PT: "137 finished - send me 4 for the next wave"; 138.5 added 19:40 PT, the box's root cause, W79)

**Wave 137 result (verified on GitHub 12-02 19:30 PT; all six merged):**
- 137.1 (#658): router v2 split pooling, flag off. Its power calendar is the wave's main finding: at today's evidence rate (8.24 arm-order
  games / week per NBA game family) pooling earns a large effect (+0.10 net) by about 2027-05 and a small one (+0.02 to +0.05) not this
  season. **The evidence rate, not the model, is what stands between the trees and their first earned arm.**
- 137.2 (#662): d6_read reads the NBA props engine ledger. Box d6 12-03 03:20Z: **NBA layer 1 15 → 24**; wired stays 19 / 129. The 12 NBA
  prop cells now stop at layer 2 (no market state).
- 137.3 (#657): NHL PAM candidate in filter_supply, flag off. Its leaf is `unknown` on every row: no provider supplies starters and danger mix.
- 137.4 (#660): settle 1.17 GiB → 183 MiB and weekly evidence 1.13 GiB → 406 MiB on fixtures, deployed 12-03 01:08Z. New top process at
  the 23 MB minimum: `demo_fill_forward_report.py` 562 MB (GG-2030). GREEN read after tonight's slate.
- 137.5 (#656 #664 #666): H-EXEC-4 Look 1 = **continue** (294 fills / 70 games, net +0.079 per contract, interval [-0.089, +0.202]; no cell
  supported or against). Look 2: 12-08 10:00Z. H-EXEC-5 gate (LOOK_1 exists) is met; switch-on is the operator's call.
- 137.6 (#659 #663): **PRIZE $163/day [-$213, +$539] at $10k, 0 of 54 cells judged.** The 11-20 paper ceiling was ~$1,300/day; real fill
  rates (6.5%) and real fills cut it.

**Pre-flight (WINDOW_RULES 26).** Backlog read top-down:
- B-135 / B-119 / B-128 wait on GREEN and approvals: not blocks.
- B-143 (pot-of-gold evidence path) is the first runnable ranked ticket: 138.3.
- Wave 137's handoffs name three new needs: GG-2030 (the GREEN gate), the provider + leaf-logging hook that 137.1 and 137.3 left open
  (without it both are inert even with their flags on), and the evidence rate.
- New tickets: B-145, B-146, B-147. NBA props layer 2 (market state) is B-148, NEXT: the 12 cells also need props arm orders, an
  approved install waiting on GREEN.
- Independent audit (12-02 19:50 PT): verdict "send with fixes", all five acted on. The demo caps profile already exists (`ARM_BOOK_CAPS`, W115.2), so 138.1 extends the skip report instead of adding a flag. 138.2 logs leaves as a dict, unknowns kept, and builds goalie IDs, not names. 138.3's file list was completed. 138.4 owns `mem_sample_read.py`, and its consumer list was completed. The allowlist is now shared.

**Why these blocks / what they move:**
- 138.1 (B-147): PROOF. The evidence rate; every leaf's earliest verdict date depends on it.
- 138.2 (B-146): connector (rule 25). PAM / archive / NHL leaves actually reach the tree logs, so a switch-on is a real test.
- 138.3 (B-143): PROOF for the pot-of-gold arm (DOCTRINE §6). Today it cannot earn under router v2.
- 138.4 (B-145): Hard Rule 14. The last named memory peak between the box and GREEN, which unblocks five approved installs.
- 138.5 (B-149): the root cause of every box-memory block so far: recurring jobs that load whole logs. Batch 1 of a burn-down that runs
  every wave until the recurring list is zero (W79).

**Left out:** switch-ons (B-141, after GREEN), placement switch-on (B-142, operator's call), NBA props layer 2 (B-148, needs the props
install), Muse goalie / ref vendoring (B-134, Muse dark to 12-07). **Surface:** 0 every block. **Dependencies: none.**

**File owners (no overlap):**
- **138.1:** `scripts/arm_orders_read.py`, `scripts/box_tasks.py` (one new read-only task, if needed), `c4_risk_engine/arm_sizing.py`,
  `decision_trees/arm_orders.py`, new `12_EXPLORATORY/evidence_rate/`. Read only: `demo_fill_forward_report.py`, `shadow_route.py`,
  `filter_supply.py` (a defect found there gets a GG number only).
- **138.2:** `decision_trees/shadow_route.py` (route_row output only), `decision_trees/filter_supply.py`, `decision_trees/pam_splits.py`,
  new `decision_trees/pam_inputs.py`. Read only: `filters/nhl_depth.py`, `evidence/weekly.py`.
- **138.3:** `decision_trees/evidence/` (pipeline.py, model.py, sequential.py, weekly.py, calendar.py), new `scripts/w138_3_*`, new
  `12_EXPLORATORY/pot_of_gold_evidence/`. Read only: `quant/retro_route.py` (POT_OF_GOLD net already in `extra_nets`).
- **138.4:** `scripts/demo_fill_forward_report.py` and modules only it imports, `scripts/mem_sample_read.py`.
- **138.5:** the recurring whole-log readers on `tests/ledger_read_allowlist.txt`, except any file another 138 block owns; new
  `12_EXPLORATORY/box_memory/BURN_DOWN.md`.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md`, `HYPOTHESIS_DOCTRINE.md`, `DECISION_LOG.md`, `ASSET_REGISTRY.toml`,
  `tests/ledger_read_allowlist.txt` (shrink-only). Rebase before pushing, regenerate the gap index, next free GG id at push time. After any merge, grep for conflict markers before committing.

**Wave 138 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` and these rules (ACTIVE_QUEUE.md NOW) from origin/main; quote the first line of
   each. Start immediately; never wait for another block.
2. Box tasks: 138.1 files only read-only tasks (it alone may add one to box_tasks.py); 138.4 files deploy_truth_read and
   mem_sample_read; 138.2 and 138.3 file none. One request per push; wait for `results/<same stem>.md`; re-file under a new stem if it hasn't appeared 10 minutes
   after the running job ends.
3. Merge only on fully green CI. Flags ship OFF. Nothing installed, enabled or scheduled. No frozen PREREG, test population or parameter
   changes; if the work needs one, stop that part and write it up for the operator.
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf,
   net after costs. No score is read below its judged n. Kelly stays 0.
5. Every claim about code, data or the box in a handoff is read from the whole file or a fresh read, or marked unverified.

### W138.1 — PROOF: THE EVIDENCE RATE, MEASURED STEP BY STEP, AND EVERY CAP WITHOUT A DERIVATION FIXED (B-147)

```
W138.1 - PROOF - WHY DO THE TREES SEE ~8 ARM-ORDER GAMES A WEEK PER FAMILY WHEN THE SLATES HOLD FAR MORE? MEASURE THE FUNNEL FROM SLATE TO
SETTLED FILL PER SPORT x FAMILY x ARM, NAME EACH LOSS WITH A NUMBER, AND FIX THE ONES THAT ARE CAPS WITHOUT A DERIVATION (FLAG OFF) -
MODEL: Sonnet
PURPOSE: PROOF (the date every leaf can earn its first arm). W137.1's calendar: at 8.24 games / week a +0.10 leaf earns by ~2027-05 and a
+0.05 leaf not this season. Fill join 12-03: E1 6.5% overall, NHL 16 / 1,035 = 1.5%, NFL 63 orders in four weeks of Sundays.

0. Session start per CLAUDE.md. Read W137.1's handoff (power calendar), GG-1935, scripts/arm_orders_read.py, c4_risk_engine/arm_sizing.py,
   decision_trees/arm_orders.py, the newest results/*_fill_join_read.md and *_arm_orders_read.md, and CLAUDE.md Q1 ("every cap on a DEMO
   path must cite its own derivation; every skip reason is a reported number").
1. First read the box's ARM_BOOK_CAPS value (base or raised) and say which profile the numbers come from. The caps already have their
   own demo profile (W115.2, arm_sizing.py) and arm_orders_read.py already reports skip reasons per epoch and arm: extend those, no
   second caps flag. New: the funnel per sport x family x arm, games and orders per week since the 11-06 epoch: games on the slate ->
   rows the router saw -> routed to an arm (vs NO_BET, UNROUTED, ERROR) -> order sent (vs each skip reason, existing) -> filled (E1) ->
   settled. Read-only box task (one new allowlisted task if cleaner, with a test). Every step is a number with its source.
2. For each loss step, classify it: (a) routing by design (NO_BET is a routing result, keep it), (b) a cap or filter on the DEMO path with no
   derivation in DECISION_LOG, (c) a bug, (d) market (no flow at our price). Name the code line for (b) and (c).
3. Fix (b) in arm_sizing.py's existing profile mechanism, and (c) in the files you own, flag OFF: each demo cap value cites its
   derivation (box memory, rate limits, venue rules), never a real-money constant. A (c) in shadow_route.py / filter_supply.py gets a GG
   number only (138.2 owns those). Leave (a) and (d). Do not change what any frozen test counts; if a fix would, stop it and write it up.
4. Re-run W137.1's power calendar with the projected rate if the flag were on; the result goes in FUNNEL.md only, not in the split
   PREREGs. Tests; merge on green.
5. Write 12_EXPLORATORY/evidence_rate/FUNNEL.md: the funnel table, the classification, the flag, the projected games / week and the new
   earliest-earned-arm dates. Handoff: those numbers, what you did NOT verify, and the switch-on as a line for B-141 that says
   plainly: turning it on adds orders to H-EXEC-4's population, so the operator decides it after Look 2 (12-08) or accepts that.
END OF BLOCK W138.1
```

### W138.2 — CONNECTOR: PAM, ARCHIVE AND NHL LEAVES REACH THE TREE LOGS (B-146)

```
W138.2 - CONNECTOR - THE LEAF-LOGGING HOOK W137.1 SPECIFIED, AND THE NHL PAM PROVIDER W137.3 LEFT OPEN, SO A SPLIT SWITCHED ON IS
ACTUALLY TESTED - MODEL: Sonnet
PURPOSE: DEPTH D5(b) / D6 layer 3 + cohesion (WINDOW_RULES 25). Today PAM / archive leaf values never reach the logged route rows, so router
v2's pooling (137.1) can't see them. The NHL PAM leaf is `unknown` on every row because nothing supplies its inputs (137.3). Switching
either flag on now would look like a test and wouldn't be one.

0. Session start per CLAUDE.md. Read the W137.1 handoff "filter_supply hook" section and the W137.3 handoff in full, then
   decision_trees/shadow_route.py (route_row), filter_supply.py, pam_splits.py and filters/nhl_depth.py (expected_goalie). READ ONLY:
   decision_trees/evidence/ (138.3 owns it), nhl_depth.py.
1. Hook: route_row's output dict gains `filter_leaves`, a dict {split name: leaf} of the PAM / archive / NHL candidate splits, with
   "unknown" KEPT (evidence/weekly.split_leaves_of reads exactly this shape and counts unknowns), behind a flag (default OFF).
   filter_supply keeps those values in `filters`. Flag off: route rows byte-identical on a fixed fixture.
2. Provider: new decision_trees/pam_inputs.py implementing pam_inputs(row) -> {"goalies": [home_id, away_id], "danger_mix": float} for
   NHL rows and None for every other sport (filter_supply calls one pam_inputs for NBA and NHL). Point in time, from the bot's own NHL
   event store, loaded lazily and only when the flag is on (box memory). Goalies = PAM player_ids (pam_splits keys by id): build each
   team's prior starters as ids from box_players, strictly before the game, and pick the most-played of the last 10, the same rule as
   nhl_depth.expected_goalie (no nhl_depth.py edit; label the leaf expected, not confirmed). danger_mix = the game's mean top-12-forward danger share from the PIT
   archetypes, with each team's top-12 forwards taken from its previous game (point in time; labelled expected). Missing input = "unknown" (counted, never scored). No Muse files (Muse is dark until 12-07 and has gaps).
3. Fixture test: share of NHL rows whose PAM leaf is not "unknown" on a fixed slate. No box task (138.1 owns box_tasks.py): mark the box
   share unverified.
4. Tests; merge on green.
5. Handoff: what now reaches the logs, the flag-off proof, the share of NHL rows with a known PAM leaf, what you did NOT verify, and the
   switch-on as a line for B-141.
END OF BLOCK W138.2
```

### W138.3 — PROOF: THE POT-OF-GOLD ARM CAN EARN (B-143)

```
W138.3 - PROOF - ROUTER V2 GETS A POT_OF_GOLD ARM WITH A SKEW-ROBUST E-PROCESS FOR LONGSHOTS AND COMBOS, SO THE ARM DOCTRINE §6 SAYS
EXISTS CAN BE JUDGED - MODEL: Sonnet
PURPOSE: PROOF for the pot-of-gold arm (DOCTRINE §6: "an arm of the same tree now, not a later phase"). Audit 12-01: pipeline.py ARMS has
no POT_OF_GOLD; model.py excludes deep longshots; longshot_cells.toml is all IN_SAMPLE. A longshot's payoff is mostly zeros with rare large
wins, so an e-process built for near-symmetric net mis-states it.

0. Session start per CLAUDE.md. Read DOCTRINE §6, decision_trees/evidence/ (pipeline.py, model.py, sequential.py, calendar.py),
   longshot_cells.toml, the same-game combo PREREGs (EXP-NFLCOMBO-001 and the NBA combo shadow) and HYPOTHESIS_DOCTRINE's routing rule.
   READ ONLY: shadow_route.py, arm_orders.py, quant/retro_route.py (POT_OF_GOLD's net is already computed in extra_nets; use it).
1. Report from code: why POT_OF_GOLD is not in pipeline.py's ARMS and how longshots and combos are excluded today (model.py's longshot
   note is a docstring caveat, check whether any code acts on it), and what net per contract looks like on the logged longshot / combo
   rows (skew, share of zeros, n). Read-only box task if needed.
2. Add POT_OF_GOLD to router v2 behind a flag (default OFF): a betting-martingale e-process that is valid for bounded, heavily skewed
   payoffs (cite the construction; payoff per contract is bounded by price). Same routing rule (P(net > 0) >= 0.90 and e >= 10) unless the
   pre-registration says otherwise. A change to the rule is the operator's call: write it up, don't make it.
3. Power calendar for the pot-of-gold arm at today's logged longshot / combo rate (same script family as W137.1).
4. Pre-register: a new PREREG (12_EXPLORATORY/pot_of_gold_evidence/PREREG.md) committed before any pot-of-gold row is scored, plus its
   HYPOTHESIS_DOCTRINE row. Flag off = today's routing AND the weekly evidence output (cron Tuesdays 10:00Z) byte-identical on a fixed
   fixture. Tests; merge on green.
5. Handoff: how the arm is judged, the calendar, the flag-off proof, what you did NOT verify.
END OF BLOCK W138.3
```

### W138.4 — BOX: CUT demo_fill_forward_report.py (562 MB AT THE 23 MB MINIMUM) (B-145)

```
W138.4 - BOX RED - CUT THE PEAK MEMORY OF scripts/demo_fill_forward_report.py (562 MB, THE TOP PROCESS AT THE 23 MB MINIMUM, 12-02 11:28Z,
CRON 11:25 UTC) WITH NO CHANGE TO ITS OUTPUT, AND NAME THE 12-02 17-23Z LOW-MEMORY PROCESS - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14). GG-2030. The box GREEN read gates five approved installs and every switch-on (B-141). W137.4 cut the
settle and weekly jobs; this is the last named peak.

0. Session start per CLAUDE.md. Read GG-2030, GG-2014, ADR-0079, the W137.4 handoff, results/20261203T0109Z_mem_sample_read.md and
   tests/ledger_read_allowlist.txt.
1. Measure first: reproduce the script's peak locally on real input sizes (name them). Find what holds the memory.
2. Fix: stream / bound / lazy-import. Keep every name other scripts use, with its signature: lookup_fill (arm_orders_read.py),
   _clustered (quant_reconcile.py), normalize_timing_rows (demo_fill_timing_audit.py), effective_side (demo_fill_timing_audit_collect.py),
   and the CLI flags --out, --no-act, --print-json (demo_fill_rearm.py, box_tasks.py). Output JSON byte-identical on a fixed fixture before / after. Remove its ledger-read
   allowlist entry if it no longer needs it.
3. mem_sample_read.py (you own it) prints the top process only at the overall minimum and its box task's --since is fixed at 12-01: add
   the top process per hourly minimum and a --since option (box_tasks.py's fixed argument is 138.1's file; pass --since only if the task
   already accepts it, else report the per-hour tops from the existing window). Name the top process at each 12-02 17:00-23:00Z hourly
   minimum. A different script goes into GG-2030 with its numbers; don't fix it here.
4. Tests; merge on green; deploy_truth_read confirms the box pulled it (one push). Then mem_sample_read once (one push): report the
   per-hour minima after your deploy time (not the overall minimum, which still shows 12-02). Don't call it GREEN. The window does the GREEN read after the next slate.
5. Handoff: peak before / after and how measured, the 17-23Z process, deploy proof, mem_sample stem, what you did NOT verify.
END OF BLOCK W138.4
```

### W138.5 — ROOT CAUSE: EVERY RECURRING JOB STOPS LOADING WHOLE LOGS (B-149, BATCH 1)

```
W138.5 - BOX ROOT CAUSE - CONVERT THE RECURRING WHOLE-LOG READERS (tests/ledger_read_allowlist.txt x deploy/cron.conf / RUNTIME_REGISTRY)
TO INCREMENTAL OR BOUNDED READS, SO MEMORY STOPS GROWING WITH THE LOGS - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14), root cause of GG-2014. Eight memory blocks in seven waves fixed whichever job topped memory that day;
the cause is 155 whole-log reads in 89 files whose memory grows every day (W79). Measure: recurring whole-log readers on the allowlist,
now -> 0, and the allowlist line count.

0. Session start per CLAUDE.md. Read ADR-0079, GG-2014, tests/test_no_whole_file_ledger_reads.py, tests/ledger_read_allowlist.txt,
   deploy/cron.conf and RUNTIME_REGISTRY.toml. NOT YOURS (other 138 blocks own them; skip them): demo_fill_forward_report.py,
   mem_sample_read.py, arm_orders_read.py, box_tasks.py, shadow_route.py, filter_supply.py, pam_splits.py, decision_trees/evidence/.
1. The list: join the allowlist with cron.conf and the registry. Per entry: recurring (cron / service, with its schedule) or one-off
   (installer, repair, preflight). Rank the recurring ones by how often they run x the size of the log they read (sizes from the newest
   box read that has them, else mark unknown).
2. Convert the recurring readers, biggest first, as many as this session can do with proof: read only new rows since a small state file
   (offset + running totals), or a bounded window, or stream line by line. Each conversion: output byte-identical on a fixed fixture
   before / after (for incremental state: identical after a cold start and after N incremental runs), then prune it from the allowlist.
3. One-offs stay on the list, marked `# one-off` in a comment line above them (the test still counts them; no exemption mechanism).
4. Tests; merge on green (rebase and re-run `--prune` if another block pruned the allowlist first). One deploy_truth_read is allowed via the
   existing task, only if the merge needs proving on the box: 138.4 owns the memory reads.
5. Write 12_EXPLORATORY/box_memory/BURN_DOWN.md: the ranked recurring list, what this batch converted, what's left (it is the next wave's
   batch). Handoff: recurring readers before / after, allowlist lines before / after, what you did NOT verify.
END OF BLOCK W138.5
```

---

## Needs your decision

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **W134.6 (2026-12-01): combo RFQ writing rows, 0 OOM kills since #633, budget GREEN, but slate-peak memory unmeasured, so NOT GREEN; 0 of 5 installed.** `mem_sample_install` approved and DONE 00:44Z (logger live, once a minute, read-only, removable with `mem_sample_uninstall`). Next: after one full slate run `mem_sample_read` + `box_memory_read_w134`; GREEN gates the five installs. No yes needed from you now.
>
> **OPEN:**
> - **Muse's GitHub token expires ~2027-02-28** (fine-grained, sports-intel-archive only, made 11-30). Renew it before then: same steps, paste the new one into Muse's Settings → Secure store.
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

