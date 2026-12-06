# Active queue — the only prompt file to read

> **SW-10 · Wave 150 (12-06 14:50 PT), SW-10's last wave: three Sonnet blocks, 150.1-150.3, all independent, all finish today. Wave 149 closed (all merged). Look 2 Tue 12-08 10:00Z, then the earned-leaf flip (D13). Handoff to the next window after 150.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **214 (2026-12-05) → under 100** (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the 2 CRITICAL (GG-166, GG-170: MLB 2026 resolution; the season is over) and the 13 HIGH, then the 101 MEDIUM, then the 97 LOW.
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
If you stall, report the count per class so the window can route the rest.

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

## ▶ NOW — WAVE 150 · SW-10 (last wave) · three Sonnet blocks, 150.1-150.3 (operator 12-06 14:22 PT: "let's just do 3 this time. This will be your last wave ... ensure the last wave is material that can actually get taken care of NOW")

**State at draft (12-06 14:30 PT, origin/main b016e6f):** Wave 149 closed, every block merged: 149.1 landed 147.1 (#735) and 147.4 (#733);
149.2 PM_NFL_PER_LEAF_SCOPE (#745, OFF; earned_leaf releases only the leaf's RIDE row and only with the taker on); 149.3 descriptive readers
on own arm (#746; cause read waits for 04Z); 149.4 ARITH on API-Sports runner switch (#744, OFF); 149.5 gaps 182 -> 173 (#743). Still
open: #737 batch 2 (79 gaps moved to the archive "grouped, not fixed", held for Earl), #686 (parked draft). Look 2 Tue 12-08 10:00Z,
then the scheduled 11:40Z run flips the earned leaf (D13) and needs B-196 (D14) before Look 3 (12-15).

**Every block here finishes in one session, today, merged.** No block waits for a box window, a memory gate or an operator answer.

**Purpose and measure per block:** 150.1 PROOF (P3: earliest decision date per open test, and what pooled / sequential designs buy; the
step-back brief) · 150.2 PLUMBING (OPEN gaps 173 -> under 150 with per-gap evidence; the wave's one plumbing block) · 150.3 PROOF /
EXECUTION (Look 2 and Look 3 can be scored: D14 proved end to end, Look 2's export fits or pages).

**Pushback (window):** three blocks, as asked; no connector block this wave (rule 25 waived for a closing wave: nothing here builds a
new tree asset). The NFL T5 / ARITH flips and the 04Z reads are window actions, not blocks. **Surface:** 0 new crons, services or switches.
**Dependencies:** none between blocks. 150.2 must not touch GG-2037, GG-2057, GG-2059..2063, GG-2060 or any gap 150.3 registers.

**File ownership:**
- **150.1:** `12_EXPLORATORY/edge_location/power_ledger/` (extend POWER_LEDGER.md and its script with pooled / sequential columns;
  new `STEPBACK_W150_1.md`), `04_EXECUTION/PROOF_CALENDAR.md` (regenerated by `proof_calendar.py --input`, never hand-edited).
  Read-only on `scripts/distance_to_optimum.py`, every PREREG, LOOKS.json, frozen artifact, ledger.
- **150.2:** status lines of existing gaps in `GOVERNANCE_GAP_LOG.md`, `GOVERNANCE_GAP_LOG_ARCHIVE.md`, `GOVERNANCE_GAP_ARM_INDEX.md`,
  `GG_BURNDOWN.md`; a comment on #737 (never closing it).
- **150.3:** tests for `scripts/look_3_cut.py`; new `scripts/exec_fills_export_paged.py` (imports `exec_fills_export.export_rows`
  unchanged); `scripts/box_tasks.py` (two read-only tasks); the amendment's "Implementation" section; new
  `12_EXPLORATORY/edge_location/exec_fills/B196_W150_3.md`. **Not** `exec_fills.py`, `join.py`, `fill_join.py`, `exec_fills_export.py`,
  `look_1_run.py`, `PREREG.md`, `LOOK_1*`, or anything else in Look 2's closure.

**Wave 150 common rules:** the Wave 146 rules hold (`COMMON_RULES_W146.md`). Kelly 0. Never "no edge". D1. **Nothing merged to main
changes what H-EXEC-4 Look 2 reads before 2026-12-08 10:00Z** (exec_fills.py, look_1_run.py, exec_fills_export.py, fill_join.py,
join.py, c5_execution/demo_fill_policy.py, scripts/arm_orders_read.py, quant/inference.py, _fence.py, demo_fill_forward_report.py,
demo_fill_markout_collector.py and their imports). No peeking at frozen forward tests: 150.1 reads n, dates and variances, never a
mean, CI or verdict of a test not yet at its look. Every new read streams, peak <= 60 MB. **Push and open the PR within 30 minutes and after
every step. You are done when your PR is merged and your handoff is on origin/main.**

### W150.1 — STEP-BACK BRIEF: WHEN EACH OPEN TEST CAN DECIDE, AND WHAT POOLED / SEQUENTIAL DESIGNS WOULD BUY

```
W150.1 - PROOF P3 - W148.3 PUT NFL v3's WEATHER / MATCHUP SPLITS AT A JUDGED n OF 387-1,718 GAMES PER LEAF; THE EARLIEST LEAF IS JUDGED
AT THE END OF THE 2030 SEASON. THE ROUTER v2 POWER CALENDAR DATES ITS FIRST EARNED ARM TO 2027; ROUTER v2 HOLDS 0 ARMED LEAVES (W149.3).
LEAF-MAP-V2-FWD 0 / 442 AT n. ONE LEAF EARNED IN THREE MONTHS. THE OPERATOR'S STEP-BACK AFTER LOOK 2 NEEDS ONE PAGE: WHICH TESTS CAN
DECIDE THIS SEASON, AND WHICH DESIGNS WOULD MAKE MORE OF THEM DECIDE - MODEL: Sonnet
PURPOSE: PROOF (P3: next look and its date, for every open test). Feeds the step-back; changes no test. Extends the existing
12_EXPLORATORY/edge_location/power_ledger/ (POWER_LEDGER.md, 11-23: n needed, accrual, judgeable date, best tool) - do not start a new one.
NO PEEKING: variances and effects come only from each PREREG's stated values, look artifacts committed before today (e.g. LOOK_1.md),
power_ledger/variance_measurements.json, and pre-cut or look-back corpora. Never compute a mean, variance or posterior from forward rows of
a test not yet at its look; never re-run decision_trees/evidence/calendar.py with a current posterior mean (use the stated effects,
+0.02 / +0.05 per contract, 12_EXPLORATORY/evidence_design/RESULT.md ~31-35 and power_calendar.json).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read HYPOTHESIS_DOCTRINE.md (registry), the generated PROOF_CALENDAR and
   the box proof_calendar_read of 2026-12-05T22:20Z (04_EXECUTION/BOX_TASKS/results/), router v2's power calendar, the PREREGs of
   H-EXEC-4, LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-DEPTH-NFL-V3-1, EXP-NFLINPLAY-002 / -003, the earned-leaf watch, profit
   bands (D8 / D10), DOCTRINE §1 and §7.
1. One table, every open pre-registered test: unit of n (games), judged n and where it comes from (variance, effect, alpha), current
   accrual per week (games / week in season, from schedules and counts, never outcomes), earliest decision date, and whether it falls
   this season. Regenerate 04_EXECUTION/PROOF_CALENDAR.md with proof_calendar.py --input from
   results/20261205T222021Z_proof_calendar_read.md (an --emit blob) so THRU stops reading STALE.
2. For the tests that cannot decide this season: what each of three designs buys, with arithmetic, not prose: (a) partial pooling across
   leaves / cells / sports (router v2 and H-EXEC-4 already pool: say how much), (b) sequential always-valid tests (e.g. mixture SPRT /
   e-values) instead of fixed-n looks (H-EXEC-4 is already group-sequential, Lan-DeMets O'Brien-Fleming, look_1_run.py ~20-21; a switch on
   a running test applies only to data after a dated amendment), (c) a coarser leaf (fewer splits) or a larger effect the test is powered for. For each: new
   earliest date, what it costs (false-positive control, what "earned" would then mean), and which PREREGs it would touch.
3. STEPBACK_W150_1.md: one page Earl can read in 3 minutes (the table's headline, three designs, the window's recommendation as
   options, not decisions), then the full table. No PREREG, LOOKS.json or frozen file edited; nothing pre-registered.
4. Tests for the script on fixtures; merge on green. Handoff: the headline numbers, what you did NOT verify.
END OF BLOCK W150.1
```

### W150.2 — GAP BURN WITH EVIDENCE: THE 79 IN #737 BATCH 2, ONE BY ONE

```
W150.2 - PLUMBING - OPEN gaps on main 173 (live grep, 12-06 14:25 PT). #737's batch 2 moved 79 OPEN gaps to the archive "grouped, not
fixed"; W149.5 held it (the brief bars closing by rewording). Earl is asked separately whether to land that grouping; THIS BLOCK DOES
THE EVIDENCE VERSION, WHICH IS RIGHT UNDER EITHER ANSWER - MODEL: Sonnet
PURPOSE: PLUMBING (evidenced closures; live OPEN count before / after; no count target). The wave's one plumbing block.

0. Session start per CLAUDE.md. Read the W149.5 and W147.5 handoffs, #737's batch-2 diff (the 79 ids and its grouping), the /gap-agent
   evidence classes, GG_BURN_PLAN_2026-12-05.md.
1. For each of the 79, in #737's groups (skip the 13 W149.5 already re-read and kept OPEN - GG-275, 177, 257, 279, 2008, 2045, 1291,
   133, 971, 1231, 885, 299, 529 - unless there is new evidence): a true duplicate (class B: `**Status:** RESOLVED`, severity unchanged,
   first body line `Resolved by reference: duplicate of GG-x (surviving)`; GG-x gets `See also GG-y (merged here, W150.2)`) / resolved by later work (the merged PR / commit / box result, cited) / stale (the condition no longer
   exists: the check, run, pasted) / still real (stays OPEN; add a backlog id if it has none). No new status token, no rewording.
2. Never touch: GG-2037, GG-2057, GG-2059..2063, GG-2060, any gap 150.3 registers, Bucket 5 (class O:
   pre-registration, Kelly, G6, operator calls - one line each for Earl in the handoff).
3. Push every 10 closures (scripts/retire_resolved_gaps.py, generate_gap_arm_index.py, gg_id_uniqueness_check each batch). Do NOT close
   #737: comment on it listing the ids closed here with evidence; Earl's answer decides #737. Leave #686 alone. Stop at 60% context with
   the remainder listed by #737 group.
4. Handoff: count before / after from the live grep, closures by class, the gaps that stay OPEN with their reason, what you did NOT verify.
END OF BLOCK W150.2
```

### W150.3 — LOOK 2 AND LOOK 3 CAN BE SCORED: D14 PROVED END TO END, AND LOOK 2'S EXPORT FITS OR PAGES

```
W150.3 - PROOF / EXECUTION - TWO RISKS TO THE ONE EXECUTION TEST WE RUN. (1) D14 (OPERATOR 12-06 13:29 PT): EARNED-LEAF TAKER ORDERS OUT OF
H-EXEC-4 FROM LOOK 3. LOOK 3's POPULATION IS BUILT BY scripts/look_3_cut.py -> ab_read.look_3_cut (W145.2 HANDOFF ~29), WHICH ALREADY DROPS
AND COUNTS THEM (ab_read.py ~124-129, header dropped_earned_leaf_taker; tests/test_w148_1_earned_leaf_taker.py ~200-215); exec_fills.py
NEVER SEES placement (exec_fills_export.py COLS ~27). SO D14 NEEDS PROOF, NOT A NEW FILTER. (2) exec_fills_export.py ~63 TREATS
row_bytes >= 52,000 AS CUT ("a cut export must not be scored"); LOOK 1 WAS 296 ROWS / 30,899 B (~104 B / row); LOOK 2 ~420 ROWS / ~44 KB AT
LOOK 1's RATE, BUT PROPS ARM ORDERS INSTALLED 12-04 ADD FILLS AND THERE IS NO PAGED FALLBACK; NO EXPORT HAS RUN SINCE 12-03 - MODEL: Sonnet
PURPOSE: PROOF (H-EXEC-4 Look 2 on 12-08 and Look 3 on 12-15 can be scored as pre-registered). Nothing in Look 2's closure is edited.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the amendment, PREREG.md s1, scripts/look_3_cut.py, ab_read.py,
   exec_fills_export.py (~27, ~63), look_1_run.py, LOOK_1.md, SCHEDULE.md, GG-2061, the W145.2 / W148.1 / W149.2 handoffs.
1. D14 end to end: run look_3_cut.main with fj.run monkeypatched to fixture records plus 6 taker orders; assert the header's
   dropped_earned_leaf_taker == 6 and the rows byte-identical to the no-taker run. Write in B196_W150_3.md and the amendment's
   "Implementation" section (not PREREG.md) that the judged population is cut in look_3_cut; B-196 closes on this proof.
2. Look 2 size: a count-only box read (rows and bytes of the export, no outcome columns; outside 16Z-04Z, or report it as pending) and a
   paged twin, scripts/exec_fills_export_paged.py: imports exec_fills_export.export_rows UNCHANGED, splits by fill_ts into pages under the
   cap, and a test proves the concatenated pages equal one uncapped export on a fixture. Two read-only allowlisted box tasks. Say in
   B196_W150_3.md which the 12-08 run should use, and how it decides (the header's row_bytes).
3. GG-072 enumeration: list the readers that will pool taker fills into RIDE NFL cells after the 12-08 flip (join.per_arm via
   arm_orders_read.py ~258; fill_model.cell_key via placement_fill_read.py ~67 and arm_orders_read.py ~262). Descriptive, in Look 2's
   closure: register ONE GG, edit nothing. GG-2061 (join cancel label) stays OPEN, LOW: model.same_cancel_rule only applies inside
   rest_touch / rest_inside filters (model.py ~199-222), so no reader's output changes today; say so in the GG.
4. Proof Look 2 is untouched: tests/test_w145_2_ab_read.py::test_look_2_output_is_byte_identical_and_the_cut_with_no_switch_matches_the_export
   passes with tests/fixtures/w145_2_look2_golden.json not regenerated, and `git diff origin/main --stat` lists no file in the closure.
   Tests; merge on green today; deploy_truth_read. Handoff: the proofs, the export size, what you did NOT verify. surface_delta: +2
   read-only box tasks.
END OF BLOCK W150.3
```

**Audit (independent, 12-06 14:45 PT): SEND WITH FIXES, 8 must-fix applied** (150.3 rebuilt: Look 3's cut already drops taker orders, so D14 needs an end-to-end proof, not a filter in the frozen scorer; join.py dropped, nothing in Look 2's closure edited, merges today; Look 2's export size cap and a paged twin added; 150.2 class-B duplicate format, #737 not closed, no count target; 150.1 no-peeking sources and the existing power ledger extended).

---

## Needs your decision
> **W150 (12-06 14:50 PT), #737 batch 2:** it moved 79 OPEN gaps to the archive "grouped, not fixed". Landing it takes OPEN to ~94 and fixes nothing. Window recommends **no** (a relabel, not a fix); 150.2 does the evidence version, which stands under either answer. Say yes / no.
> **DECIDED 2026-12-06 13:29 PT (D13, operator: "I accept both recommendations"):** the withholding lifts for **the earned leaf only** (taker orders); every other NFL per-leaf leaf stays withheld. The 12-08 11:40Z scheduled run does it with W149.2's switch.
> **DECIDED 2026-12-06 13:29 PT (D14):** earned-leaf taker orders are **excluded** from H-EXEC-4's judged population from Look 3 (dated amendment `12_EXPLORATORY/edge_location/exec_fills/AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md`); Look 3's cut (look_3_cut -> ab_read) already drops them; 150.3 proves it end to end (B-196).
> **W148 (12-05 14:30 PT), FYI not a decision:** the API-Sports in-play source feeds only the 4 NFL last-quarter (T5) cells. The window flips those itself once 148.5's dry run shows rows, calls under budget and a memory figure the box can carry. The 4 full-game ARITH cells need a pre-registration amendment to run on API-Sports; 148.5 writes that decision for you.
> **DECIDED 2026-12-06 (operator: "proceed with the recommendation") — W148.5, the 4 full-game ARITH cells on API-Sports:** yes, as EXP-NFLINPLAY-003 (dated addendum, own id, 6-minute cadence, drive term off; 001 untouched and BLIND). Pre-registration committed, no code or env yet. Next: a block builds the runner change behind a default-OFF flag, then the window switches it on with the T5 flip. Arithmetic: `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md`.
> **W147.3 (12-05), the earned leaf's closing line:** amend the frozen decay-watch PREREG (PREREG_DECAY_WATCH_W146_1 s.2) so CLV is measured against the last archive mid before kickoff (covers 95.7% of rows; the old definition can never be measured for this leaf). Window recommends yes, as a dated amendment. Say yes / no.


> **DRAFT 12-05, your call (W146.1):** the first earned leaf's demo-fill qualification (`12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`).
> (1) Placement: **taker variant for this leaf only (recommended)**, or leave RIDE resting. (2) Lift the NFL withholding for **this leaf only
> (recommended)**, or for all NFL per-leaf leaves as D3 reads today. Accepting changes nothing by itself: the build (a leaf-scoped crossing rule,
> an order tag the placement A/B excludes) is its own block, Kelly stays 0, and it qualifies a leaf, not the NFL book or G6.

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **Decided 12-04 15:35 PT (D8, D9):** D6 profit is to be "regression backed against quant mechanics based on the type of bet that's being
> made, market, size etc etc" (B-179, next wave); interim counts reported as both numbers. NFL engine v3: "yes - switch NFL on" (ON).
> **Decided 12-04 15:39 PT (D10):** "our ACCEPTANCE for "profitability" can be banded ... we can proceed with a range". D6 is reported as a
> range (today 1-14 cells, interim); B-179 pre-registers the band edges on the regression-backed estimate.

> **Decided 12-05 10:07 PT (D11, D12):** retire the markout collector ("Yep go ahead and retire it"; the window files it after Look 2 on
> 12-08); the earned leaf's qualification PREREG accepted ("also yes put the demo orders on the leaf"), placement B (taker), in force from
> D3's lift after Look 2 once B-195 builds the taker variant.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **Decided 12-03 16:33 PT** (operator: "proceed w recommendations for these operator decisions"; DECISION_LOG SW-10 D1-D4):
> 1. ESPN (GG-2033): no routing around the block; tips from a vendored schedule (W139.1); other ESPN consumers get permitted sources or GGs.
> 2. Leaf map (GG-2010): v1 stays frozen until LEAF-MAP-FWD's judged n; v2 is a pre-registered shadow challenger after W139.2's brief.
> 3. NFL per-leaf withholding: stays on until Look 2 (12-08 10:00Z), switched off in the first wave after.
> 4. Pot-of-gold weekly: `evidence_weekly_install` with PM_POT_OF_GOLD_ARM=1, approved; filed by the window once the budget is GREEN.

> **W139.1 (12-04), one line to confirm:** the vendored NBA tip times come from the `sportsdataverse-data` GitHub release (MIT; ESPN's schedule republished there, which the box already reads for its event store), not from an ESPN or NBA host. If you want a league-published file instead, say so and only the by-hand builder changes (GG-2040). The two ESPN hosts that still answer the box (`site.web.api.espn.com`, `sports.core.api.espn.com`) were NOT used. NFL kicked off 12-04 01:15Z with no injury snapshot and no in-play feed (GG-2037); nothing can recover that game.

> **W140.1 (12-04), a source decision for the NFL in-play pricer (GG-2037):** it is installed and live (your 11-25 approval), but it cannot see which game is live: its game list is the ESPN scoreboard (`site.api.espn.com`), which 403s the box. It now logs BLIND instead of IDLE. No permitted source for a live NFL game list exists in the repo (nflverse is post-game only). Two ESPN hosts still answer the box and were NOT used under your 12-03 rule: `site.web.api.espn.com` (scoreboard) and `sports.core.api.espn.com` (the plays feed it already reads once it has a game id). Choose: **(a)** permit one of them for the in-play pricer's game list only; **(b)** the window finds a non-ESPN free live feed (none known); **(c)** leave it BLIND until ESPN lets the box back. Under (b) or (c) the ~12-15 EXP-NFLINPLAY-001 forward look cannot reach its n (>= 40 games) this season. The injury snapshot and the position resolver no longer need ESPN (nflverse injuries / schedule; Kalshi settlement).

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
> - **Markout collector cron minute (W145.5, 12-05):** `deploy/cron.demo_fill_markout` runs `4-54/10`, so :14 :24 :44 :54 land on the same minute as `nba_player_points_t3`
>   (`14,24,44,54`). The memory cut makes the overlap cheap (peak ~52 MB on the fixture vs 266), so this is tidiness, not urgency. Candidate: `9,29,49 * * * *` (every 20 min; the only
>   other jobs on :29 / :49 are the daily 13Z `nhl_event_store_refresh` and the 13:49 job). A 20-min cadence delays a +30 min markout by under 10 min. There is no install task for this
>   cron yet; it needs a `demo_fill_markout_cron_install` box task built first, then your approval of that name. **Also yours:** the job has written 0 new rows since 11-19 06:24Z
>   (no shadow orders logged after 11-18 00:51Z); retire it or keep it for when shadow orders return.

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

