# Active queue — the only prompt file to read

> **SW-10 · Wave 139 (12-02 22:50 PT): four Sonnet blocks, 139.1-139.4, all independent, all runnable the moment they're pasted. Wave 138 closed. Main CI green (4944cf4). Box memory GREEN 12-03 (hourly minima since 05:12Z >= 253 MB, 0 OOM). Installs still refused by the budget gate: five silent NBA arms (GG-2033), so W139.1 is now the install gate. Muse dark to 12-07.**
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

## ▶ NOW — WAVE 139 · SW-10 · four Sonnet blocks, 139.1-139.4 (prepared 12-02 22:30 PT; 139.4 added 12-03 16:42 PT: "set up the block for a terminal -- lets do it")

**Wave 138 result (verified on GitHub 12-02 22:00 PT):**
- 138.1 (#667 #671): funnel measured. The ~8 games / week is H-EXEC-2's *filled* FADE games. Orders go out for 10-37 games / week per
  arm x family; the loss is sent → filled (market, no flow at our price). The caps and router errors that dropped rows were already
  fixed: 0 rows since 11-18. No flag shipped. GG-2031, GG-2032.
- 138.2 (#669): `router.filter_leaves` + NHL `pam_inputs` provider, flags off, route rows byte-identical with the flag off.
- 138.3: POT_OF_GOLD arm + betting e-process, flag off, EXP-POTEVID-001 pre-registered. Weekly job ~400 MB with the flag on (measured on
  the box). Its flag-off test failed on CI (Python 3.11 vs 3.13 float digits); the window fixed it 12-03 06:15Z, main green at 4944cf4.
- 138.4 (#668): daily fill report peak ~4x lower on fixtures, deployed. mem_sample names the top process per hour; its names still read
  "python" (139.3).
- 138.5 (#670): 20 recurring readers stream. **Recurring whole-log readers 30 → 16, and all 16 left read JSON documents, not growing
  logs.** Allowlist 155 → 130 reads.
- Found at the close: **GG-2033**. ESPN and cdn.nba.com return 403 to the box since 12-02 ~03:41Z. silent_arms 12-03 05:48Z: the NBA
  combo shadow is silent for 26 h; props challengers C2 and S are silent for 13 h. The main game shadows, EXP-047, arm orders and combo RFQ
  are OK.

**Pre-flight (WINDOW_RULES 26).** GG-2033 is live data loss every night: 139.1. Backlog: B-149 (box root cause) continues: 139.3.
B-147 / B-146 / B-143 / B-145 are done. B-135 / B-119 / B-128 / B-141 / B-148 wait on GREEN (read 12-03 05:40 PT) and the approved
installs. The D6 gaps the box reported on 12-03 that need no install are 10 cells at layers 4-5: 139.2. NFL / NHL T4-T5 (layer 1) wait on the
in-play installs. Independent audit (12-02 22:40 PT): "rework 139.2, send 139.1 / 139.3 with fixes"; all six acted on. 139.2 was aimed at cells whose
layers 4-5 come from the frozen v1 leaf map (LEAF-MAP-FWD still collecting; GG-2010 / GG-2022), so it is narrowed to GG-2022's open
question, and the v1-vs-v2 choice goes to "Needs your decision". 139.1 no longer assumes Kalshi carries tip times (it doesn't), no longer
routes around ESPN's block (operator decision below), covers every ESPN consumer (Hard Rule 13) and doesn't assert a cause for C2 / S.
139.3 works from what mem_sample already logs.

**Why these blocks / what they move:**
- 139.1 (B-150): the three silent NBA arms, plus the props engine's box-score inputs. Data integrity first.
- 139.2 (B-151): D6. Whether the leaf-map export drops held-out games it has (GG-2022), the one layer-5 fix that doesn't touch the
  frozen map.
- 139.3 (B-149 batch 2): GREEN, measured, not guessed.
- 139.4 (B-153): the whole project as a living tree at the bottom of the Visual Dashboard; drill-down from roots to every cell.

**Left out:** switch-ons (B-141), NBA props layer 2 (B-148), Muse vendoring (B-134). **Surface:** 0 every block. **Dependencies: none.**

**File owners (no overlap):**
- **139.1:** `scripts/run_nba_engine_props_shadow.py`, `scripts/nba_combo_shadow.py`, `scripts/combo_rfq_demo.py`, the ESPN consumers in
  `src/prediction_market_bot/c1_signal_ingestion/` (nba_ingest.py, nba_player_ingest.py, nfl_injury_snapshot.py),
  `scripts/run_nfl_inplay_shadow.py`, `scripts/box_tasks.py` (one read-only task), new `data/static/nba_schedule_2026_27.*` if used.
- **139.2:** the leaf-map export (`export_leaf_map` and its module) and new `12_EXPLORATORY/leaf_map_export/`. Read only:
  `decision_trees/leaf_map.json` (frozen v1), `decision_trees/coverage.py` (the D6 definition), `scripts/d6_read.py`.
- **139.3:** `scripts/mem_sample.py`, `scripts/mem_sample_read.py`, the processes it names except any file 139.1 or 139.4 owns and anything
  under `decision_trees/`, `tests/ledger_read_allowlist.txt` (shrink-only, shared).
- **139.4:** `scripts/build_visual_dashboard_html.py`, `04_EXECUTION/visual_dashboard/`, its new tests. Read only: `scripts/web_dashboard.py`,
  `decision_trees/leaf_map.json`, the box result files.

**Wave 139 common rules:** the Wave 138 rules hold: read COMMON_RULES_W130 and these; start immediately; flags off; nothing installed;
no frozen PREREG / population / parameter change; never "no edge"; Kelly 0; claims read fresh or marked unverified. Box tasks: 139.1
and 139.3 file read-only tasks, one per push; 139.2 files none. Only 139.1 may add one new read-only task to box_tasks.py.

### W139.1 — DATA: EVERY ESPN CONSUMER AFTER THE 403, AND NBA TIP TIMES FROM A SOURCE WE MAY USE (GG-2033, B-150)

```
W139.1 - DATA INTEGRITY - site.api.espn.com AND cdn.nba.com RETURN 403 TO THE BOX SINCE 12-02 ~03:41Z. MAP EVERY CONSUMER AND WHAT IS
STALE, RESTORE NBA TIP TIMES (12-03 13:40Z: EXP-047 main and combo RFQ are now silent too, five NBA arms in all, and they block the five approved installs) WITHOUT ROUTING AROUND ESPN'S BLOCK, AND FIND WHY PROPS CHALLENGERS C2 / S STOPPED AT 16:39Z - MODEL: Sonnet
PURPOSE: BREADTH B1 / B4 (the NBA combo shadow and two props challengers are silent) + input integrity. GG-2033.
OPERATOR RULE (12-02): do NOT switch to another ESPN host or any other route around a site's block of the box. The classifier refused
that twice and the choice is the operator's; it is a "Needs your decision" line.

0. Session start per CLAUDE.md. Read GG-2033 in full, results/20261203T054846Z_silent_arms_read.md, and every file that calls
   site.api.espn.com or cdn.nba.com (grep src/ scripts/; at least run_nba_engine_props_shadow.py, nba_combo_shadow.py,
   c1_signal_ingestion/nba_ingest.py, nba_player_ingest.py, nfl_injury_snapshot.py, scripts/run_nfl_inplay_shadow.py).
1. Inventory (one read-only box task you add): per consumer, its last successful fetch, what it feeds (shadow / engine inputs / NFL
   in-play), and what is stale now. NFL's next game is 12-04 01:15Z: say plainly which NFL paths will fail on it.
2. NBA tip times without ESPN: the regular-season schedule is fixed in advance. Vendor it as a static file in the repo from a source
   the terminal may use (cite source and terms), loaded point in time (a later reschedule is only applied from the time it was known).
   Kalshi carries no start time (archive_dense_capture.py:17, nba_forecaster.py:63), so don't use it. Wire tips.json to fall back to it.
   No new cron / service.
3. C2 / S stopped at 16:39Z, 13 h after the block, while EXP-047 kept writing: find the actual cause from their logs and code (silent_arms
   calls that pattern "the challenger itself failed"). Fix it if it is in your files.
4. Box scores and every other ESPN consumer: register each one that has no permitted source as a GG (what it feeds, how stale it may go
   before a frozen input drifts). Don't fix them by switching hosts.
5. Tests; merge on green; deploy_truth_read. Handoff: inventory table, the schedule source, what resumes and when, the C2 / S cause, the
   GGs, what you did NOT verify.
END OF BLOCK W139.1
```

### W139.2 — D6: DOES THE LEAF-MAP EXPORT DROP HELD-OUT GAMES IT HAS? (GG-2022, B-151)

```
W139.2 - D6 - GG-2022'S OPEN QUESTION: DOES export_leaf_map DROP HELD-OUT GAMES THAT results.json HAS, LEAVING test: None ON THE T1
LEAVES OF NBA_SPREAD, NBA_TEAM_TOTAL, NHL_GAME_TOTAL? ANSWER IT AND FIX THE EXPORT ONLY IF EVERY ROUTED ARM STAYS BYTE-IDENTICAL -
MODEL: Sonnet
PURPOSE: DEPTH D6 layer 5 (the audit: only NBA_SPREAD|T1 and NHL_GAME_TOTAL|T1 are one layer short). Layers 4-5 come from the
frozen v1 decision_trees/leaf_map.json (LEAF-MAP-FWD still collecting); changing the map itself is the operator's call (GG-2010 v2-or-wait).

0. Session start per CLAUDE.md. Read GG-2010, GG-2022, HYPOTHESIS_DOCTRINE's LEAF-MAP-FWD row, coverage.d6_layers (layers 4-5 rules),
   export_leaf_map and its inputs (results.json). READ ONLY: leaf_map.json, coverage.py, d6_read.py.
1. Count: per leaf of those T1 cells, held-out games in results.json vs games the export put in `test`. Same for the moneyline leaves
   (fit {}).
2. If the export drops games it has: fix the export so a NEW export would carry them, prove every route row's arm is byte-identical on
   a fixed fixture, and do NOT regenerate or replace the frozen leaf_map.json (that is GG-2010's decision). Show the D6 count a
   regenerated map would give, as a what-if.
3. If it doesn't: say so with the numbers, and close GG-2022's question.
4. Tests; merge on green. Handoff: the counts, the fix or the answer, the what-if D6, and a one-paragraph v1-vs-v2 brief for the
   operator's GG-2010 decision. Never edit the D6 definition (coverage.py rules).
END OF BLOCK W139.2
```

### W139.3 — BOX: NAME AND FIX WHAT DRAINS MEMORY EACH HOUR (B-149, BATCH 2)

```
W139.3 - BOX ROOT CAUSE - mem_sample NAMES THE REAL SCRIPT (NOT "python") FOR EVERY HOUR, AND EVERY HOURLY MINIMUM UNDER 250 MB SINCE
12-03 05:12Z GETS ITS PROCESS FIXED (STREAM / BOUND / STAGGER), OUTPUT BYTE-IDENTICAL - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14), B-149: the box GREEN read gates five approved installs and every switch-on. 138.5 took recurring
whole-log readers 30 → 16, all JSON. What is left is whatever the hourly minima name.

0. Session start per CLAUDE.md. Read ADR-0079, GG-2014, GG-2030, the W138.4 and W138.5 handoffs, 12_EXPLORATORY/box_memory/
   BURN_DOWN.md and the newest results/*_mem_sample_read.md.
1. mem_sample.py already logs the script name; what still reads "python" is jobs started with `python -m` (e.g. the nba_engine.live_v*
   crons). Log the module name for -m jobs. Test it. Merge; deploy_truth_read confirms the box HEAD (one push).
2. mem_sample_read (one push): its box task's --since is fixed at 12-01 (box_tasks.py is 139.1's), so filter its output to hours after
   12-03 05:12Z. For every such hour under 250 MB, name the process and its RSS. Where it still says "python", match the minute to
   deploy/cron.conf and label it a match, not a reading.
3. Fix each named recurring process (stream / bound / lazy import), or, where two heavy jobs land in the same minutes, prepare a cron.conf
   stagger and name the existing install / reinstall task that would apply it: crontab changes reach the box only through an install the
   operator approves by name, so don't file it; write it as a "Needs your decision" line in the handoff. Output byte-identical on a
   fixed fixture. Prune the allowlist where a reader is fixed.
4. Tests; merge on green; deploy_truth_read. Update BURN_DOWN.md (what is left).
5. Handoff: hourly minima before, the named processes, what you fixed, what is left, what you did NOT verify. Don't call it GREEN; the
   window does that read.
END OF BLOCK W139.3
```

### W139.4 — THE PROJECT AS A LIVING TREE, AT THE BOTTOM OF THE VISUAL DASHBOARD (B-153)

```
W139.4 - DASHBOARD - A BOTANICAL, ANIMATED, DRILL-DOWN TREE OF THE WHOLE BOT AT THE BOTTOM OF THE VISUAL DASHBOARD (/visual): ROOTS =
DATA SOURCES, TRUNK = THE SEVEN D6 LAYERS, LIMBS = SPORTS, BRANCHES = FAMILIES, TWIGS = BANDS, LEAVES = CELLS, FRUIT = CELLS THAT WIN,
BUILT FROM LIVE FILES - MODEL: Sonnet (operator 12-03 16:42 PT: "set up the block for a terminal -- lets do it")
PURPOSE: PLUMBING (dashboards) serving every pillar: the operator sees the whole project, and anything broken in it, at a glance.
He approved a sample in the window on 12-03 ("beautiful"). Design bar: 04_EXECUTION/OPERATOR_DIRECTIVES.md dashboard lines plus the
sample's rules below. He doesn't design; you deliver the finished thing.

0. Session start per CLAUDE.md. Read scripts/build_visual_dashboard_html.py (render, cells), 04_EXECUTION/visual_dashboard/ (head.html,
   body.html, script.js), scripts/web_dashboard.py's /visual handler (cache + background refresh), the newest
   04_EXECUTION/BOX_TASKS/results/*_{d6_read,silent_arms_read,fill_join_read,capacity_read,mem_sample_read}.md, decision_trees/
   leaf_map.json, RUNTIME_REGISTRY.toml and HYPOTHESIS_DOCTRINE.md's registry.
1. Data, new tree_data() in build_visual_dashboard_html.py: one JSON document, no whole-log reads (the ledger-read allowlist may not grow;
   CI enforces it). It reads only the registry, the newest result files above and small JSON / TOML. Per node:
   - ROOTS: each data source (Kalshi markets, NBA / NHL / NFL stores, PAM, Muse archive, ESPN, others found in RUNTIME_REGISTRY):
     status feeding / dormant / cut, last delivery, and which limbs it feeds. ESPN is cut (GG-2033); Muse is dormant until 12-07.
   - TRUNK: the seven D6 layers as rings, cells passing each (d6_read per_layer).
   - LIMBS / BRANCHES / TWIGS / LEAVES: every registered cell, all 129, all bands and T4 sub-bands. Status logging / active / blocked
     / dark / bud (registered, not built) / silent (from silent_arms). Its deepest D6 layer, the arm per router leaf (leaf_map), net
     per filled contract with interval and n (fill join / capacity, only with its judged-n flag), next look and pre-registered modal
     outcome (HYPOTHESIS_DOCTRINE).
   - FRUIT: only a cell whose pre-registered test says it wins. Today none. Green appears nowhere else on the tree (operator 10-19:
     "I want green to mean it wins").
   Every number carries its source file and date.
2. Render, at the bottom of /visual, desktop-first:
   - A real tree growing up from a ground line: roots below, bark-colored trunk and limbs tapering, organic seeded curves (stable between
     loads), leaves as small leaf shapes colored by status, buds as rings.
   - Motion that means something: sap flows from live roots up the trunk to the limbs whose arms are writing rows. A silent arm's sap
     stops and its leaves droop and fade. A cut root is drawn severed. A gentle sway on the whole tree. Nothing moves that isn't data.
   - Drill-down: tap a root and it highlights what it feeds and dims the rest. Tap the trunk and it opens into its seven rings. Tap a limb
     and the camera moves to that sport, families spread out. Tap a branch and its band twigs and router leaves show. Tap a leaf and its
     card opens: layers passed, current arm, net per fill [interval], fills vs target, next look. Breadcrumb (Bot > NBA > Props > T2) and
     tap-empty-space to pull back, animated.
   - Zoom and pan, search a cell by name, a legend.
   - Fits the page's existing look; works in Safari. Use a library only if head.html already loads it; else plain SVG / JS.
3. Box safety: the /visual build runs on the 1 GB box. Measure tree_data()'s peak RSS on real-size inputs locally (state it). It must
   not add more than ~30 MB, and it is built in /visual's existing background refresh, not per request. No new service or cron.
4. Tests: tree_data() on fixtures (every registered cell appears exactly once; green only on fruit; a silent arm and a cut root render
   as such); the page builds; Safari-safe JS (no unsupported syntax). Merge on green. One deploy_truth_read confirms the box pulled it.
5. Handoff: what each level shows and its sources, the measured memory, a screenshot or description of the rendered page from a local
   build, what you did NOT verify.
END OF BLOCK W139.4
```

---

## Needs your decision

> **Decided 12-03 16:33 PT** (operator: "proceed w recommendations for these operator decisions"; DECISION_LOG SW-10 D1-D4):
> 1. ESPN (GG-2033): no routing around the block; tips from a vendored schedule (W139.1); other ESPN consumers get permitted sources or GGs.
> 2. Leaf map (GG-2010): v1 stays frozen until LEAF-MAP-FWD's judged n; v2 is a pre-registered shadow challenger after W139.2's brief.
> 3. NFL per-leaf withholding: stays on until Look 2 (12-08 10:00Z), switched off in the first wave after.
> 4. Pot-of-gold weekly: `evidence_weekly_install` with PM_POT_OF_GOLD_ARM=1, approved; filed by the window once the budget is GREEN.

> **W139.1 (12-04), one line to confirm:** the vendored NBA tip times come from the `sportsdataverse-data` GitHub release (MIT; ESPN's schedule republished there, which the box already reads for its event store), not from an ESPN or NBA host. If you want a league-published file instead, say so and only the by-hand builder changes (GG-2040). The two ESPN hosts that still answer the box (`site.web.api.espn.com`, `sports.core.api.espn.com`) were NOT used. NFL kicked off 12-04 01:15Z with no injury snapshot and no in-play feed (GG-2037); nothing can recover that game.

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

