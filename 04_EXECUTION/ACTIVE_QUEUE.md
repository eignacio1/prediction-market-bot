# Active queue — the only prompt file to read

> **SW-11 (from 12-07). Wave 151 out 12-07 ~18:00 PT: five blocks, 151.1-151.5, below. Look 2 Tue 12-08 10:00Z (window runs it 10:10Z), then the earned-leaf flip (10:50Z). Memory NOT green. Muse message goes tonight after 20:52 PT (text in "Needs your decision" and in chat).**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **166 (2026-12-07; 214 on 12-05) → under 100**, closures with per-gap evidence only (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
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


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-11 from Wave 151, 2026-12-07 →**; SW-10 ran Waves 131 → 150. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-10 handoff, 2026-12-07, Wave 150 CLOSED.** The previous sitrep (last recomputed at the W133/134 close) is archived in
ACTIVE_QUEUE_ARCHIVE.md; it was not recomputed at closes 135-150 (SW-10 audit). SW-11 recomputes at every close.*

### 📏 DISTANCE TO OPTIMUM — SW-10 handoff 12-07 (box `distance_read` 20261206T2055Z; D6 box d6_read 12-04 23:07Z)

| Measure | Value | Source / note |
|---|---|---|
| B1 · B1H | 77 / 129 · **65 writing** | B1H counts only cells writing rows (4 stale, 4 FLOW identity copies, 4 MLB out of season) |
| B2 · B3 · B4 | 22 / 26 · 5 of 5 bands · 6 props families, 1 parlay/combo family | |
| D1 | NFL {matchup, personnel, team, weather} on main (148.3); box read still shows team only | |
| D6 | **1-14 / 129** (strict 1 · loose 14, interim) · loose NBA 5 · NFL 2 · NHL 7 | range per D10; loose count winner's-curse prone (W145.1) |
| E1 · E2 · E3 | 6.5% of 6,931 demo orders filled · +$0.049 / filled contract after fees (451 settled) · fills 52.1% vs non-fills 48.4% | E2 interval at Look 1 spans 0 |
| P1 · P2 · P3 | 25 / 49 · 25 verdicts (12 hypotheses parked) · no first-look date | flat all of SW-10 |
| OPEN gaps | 166 (GG max GG-2064) | 214 peak 12-04 |
| Surface | 103 live · 0 unreviewed · 9 no alarm · **red: memory** (12-07 18Z 155 MB) | `runtime_registry.py surface`; `mem_sample_read` 12-08 00:44Z |
| Disk | **68.1% used, 7.9 GB free** (was 75% on 12-04); retention cron live, compressing daily, 0 errors | SW-11 box `disk_retention_readback` 20261208T010207Z. The "~80% by 12-14" projection is superseded |

*SW-11, 12-08 01:05Z: box HEAD 4ee4dd5d (`deploy_truth_read` 20261208T005759Z), with W150.3's paged twin and count read. The table above is SW-10's handoff figures except Disk; SW-11 recomputes it at the Wave 151 close.*

---

## ▶ NOW — WAVE 151 · SW-11 · five Sonnet blocks, 151.1-151.5 (operator 12-07 17:05 PT: "set up the Active Queue and give me 5 blocks to fire off")

**State at draft (12-07 ~17:45 PT, origin/main after 0a8c140; box HEAD 4ee4dd5d at 00:58Z).** Wave 150 closed, every block merged; the only
open PR is #686 (parked draft, untouched). Look 2 is due 10:00Z Tue 12-08 and its import closure stays frozen until then; the window runs
Look 2 (10:10Z), the markout retire and the earned-leaf flip (10:50Z) itself. Disk 68.1% (retention cron working). **Memory is red**
(evening minimum 155 MB on 12-07 18Z).

**Pillars: 4 + 1 plumbing.** 151.1 PLUMBING (the memory gate on +8 B1H cells, the NHL in-play install and the B-141 switch-ons) · 151.2 PROOF
(Look 3 can be scored) · 151.3 PROOF (power and throughput beside every test, standing) · 151.4 DEPTH, the rule-25 connector (a Muse archive
family reaches an NBA tree, scored) · 151.5 DEPTH (PAM into the NBA engine, scored).

**Pushback (window).**
- You asked for the step-back before Wave 151. These five blocks don't presuppose its answer: **none adds a forward leaf test** (common rule 4),
  and 151.3 builds the table the unit-of-testing decision (B-198) needs. The decision comes to you right after Look 2.
- **The non-obvious read:** most of what is already built is waiting on the box's evening memory, not on more building: the NFL T5 / ARITH
  flips (+8 B1H), the NHL in-play install you approved 11-25 (the step-back's #1: "start the clocks that are not running"), and every B-141
  switch-on. So 151.1 is the critical path. It's the one plumbing block, and it's sized to finish.
- No block ships "built OFF" as progress. 151.4 and 151.5 are done only when they have a held-out per-arm number with its power. If the data
  can't produce one, the deliverable is the reason, in numbers.
- **No EXECUTION block, on purpose.** Fill-based tests are the ones that can decide this season, but every execution file is in Look 2's
  frozen closure until 10:00Z, and how they're tested is part of B-198. They come in the first wave after your answer.
- **Left out on purpose:** the NHL staked overlap fix and demo_cancel_sweeper (GG-2060) are order-path changes; the window does them after
  Look 2. Also skipped from the top of the backlog: B-148 / B-193 props layers (they need `props_arm_orders_install`, which is memory-gated,
  and `arm_orders.py` / `row_sizing.py` are in Look 2's closure), B-194 (same closure files), B-190 CLV (it touches the earned-leaf watch
  while the W147.3 amendment is still yours), GG-2061 / GG-2064 (`join.py` is in the closure), MLB 2027 (B-187: only 2 OPEN MLB gaps; it
  goes in a wave before February), and dashboards.
- **Audited** (independent read-only auditor, 12-07 ~18:15 PT): READY WITH FIXES. All six must-fixes are applied: 151.5 no longer edits the
  pre-registered engine v4; 151.4 and 151.5 score only seasons up to 2025-26, so the forward data of ARCH-1, PAM-7 and NBAMATCHUP-001 is
  never touched; 151.4's premise was corrected (one Muse family is already wired, as H-DEPTH-ARCH-1); the registry files are shared;
  151.2 has one box task per page; 151.1's merge is held until Look 2 is recorded. The auditor computed Look 2's transitive closure
  (53 files): no file a block owns is in it.

**Surface:** 0 new crons, services, installs or switches. New read-only box tasks at most (151.1, 151.2). **Dependencies:** none between blocks.
**Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W151.md` (file ownership, Look 2 freeze, no peeking, no new running component,
delivery). The gap burner runs alongside; GG-2060 is class W.

### W151.1 — BOX MEMORY: THE GATE ON EVERYTHING ALREADY BUILT (NHL staked runner on the box, NBA live_v2)

```
W151.1 - PLUMBING (the memory gate: every evening hourly MemAvailable minimum >= 250 MB, >= 280 MB for the logging keys; it gates +8 B1H
cells, nhl_inplay_install and the B-141 switch-ons) - MODEL: Sonnet
PURPOSE: cut the two evening peaks that keep the box red, at their cause, so the window can switch on what is already built.

READ FIRST: 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W151.md (binding). Session start per CLAUDE.md; draft PR in 30 minutes.

THE EVIDENCE (box mem_sample_read 20261208T004448Z, 04_EXECUTION/BOX_TASKS/results/): evening hourly minima 12-07 17Z 249, 18Z 155,
19Z 240, 20Z 237 MB. run_nhl_shadow_staked measures 126-299 MB on the box (about 290 MB at its 14:01Z daily run; W148.2 measured 31 MB on
its fixture), and at 20Z two of it ran at once (179 + 132 MB); nba_engine.live_v2 147-162 MB; demo_cancel_sweeper 110-139 MB (GG-2060,
NOT this block).
MERGE IS HELD: run_nhl_shadow_staked writes rows H-EXEC-4 Look 2 reads, and the box pulls main every ~5 minutes. This block ends at
"PR green, proof attached"; THE WINDOW merges it after Look 2 is recorded (12-08 ~10:30Z). Do not merge it yourself.
NEVER EDIT (Look 2 closure, transitively): io_jsonl.py, atomic_io.py, c5_execution/shadow_flat_stake.py, decision_trees/__init__.py, or
any file in common rule 2.

1. Why the box is 4-8x the fixture. W148.2's fixture was small; the box's stores are not. Get the real sizes: run the light box task
   state_sizes_read (and deploy_truth_read) yourself; read scripts/run_nhl_shadow_staked.py, scripts/nhl_shadow_eval.py and every file
   they read. Build tests/fixtures/mem_w151_1/ sized like the box (row counts and file sizes from state_sizes_read, synthetic values) and
   measure peak RSS per phase (import, load, evaluate, write) with tracemalloc + resource.getrusage. Name the read that scales with data.
2. Fix it at the cause: stream or column-project that read, drop whole-file loads, defer heavy imports. Read paths only: the order
   decision functions and everything they import stay byte-identical (nhl_shadow_eval is imported by the order runner: change only its
   read paths). Gate: an order replay on the fixture produces byte-identical order rows before and after (write the test). Do NOT add a lock or touch any crontab or deploy/cron.* file (the window does the overlap fix after
   Look 2). Target: peak <= 60 MB on the box-sized fixture.
3. Same for src/prediction_market_bot/nba_engine/live_v2.py (147-162 MB): find what it holds, cut it, prove its output rows identical on a
   fixture. Target: peak <= 90 MB. live_v3.py imports live_v2 (line ~28): enumerate every consumer (grep) and re-verify each (GG-072).
4. Remove the lines your fix retires from tests/ledger_read_allowlist.txt (B-149 burn-down measure: report the count before -> after).
5. Check rule 2 of the common rules (no Look 2 closure file changed, directly or by import) and say so in the PR. Get CI green, then STOP:
   write "READY FOR WINDOW MERGE AFTER LOOK 2" in the PR description and push your handoff to main (docs-only).
6. Handoff: before/after peak per process on the box-sized fixture, the cause in one sentence each, allowlist count, and
   "TO RUN: mem_sample_read after one full evening slate (window)". Not verified: box evening minima (only the window's read can say).
END OF BLOCK
```

### W151.2 — LOOK 3 CAN BE SCORED: PAGED CUT FOR look_3_cut (B-201, Look 3 is 12-15)

```
W151.2 - PROOF P3 (H-EXEC-4 Look 3 on 2026-12-15 is scorable: its cut is projected ~62 KB, over the bridge's 52,000-byte cap, and a cut
export must never be scored) - MODEL: Sonnet
PURPOSE: give look_3_cut what W150.3 gave Look 2 - a paged twin and a count-only read - proved row-for-row, before ~12-13.

READ FIRST: 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W151.md. Then 12_EXPLORATORY/edge_location/exec_fills/B196_W150_3.md (what W150.3 built
for Look 2: scripts/exec_fills_export_paged.py and scripts/exec_fills_count_read.py are your templates), scripts/look_3_cut.py (line ~41:
fits_bridge_cap = row_bytes < 52_000), src/prediction_market_bot/c5_execution/placement/ab_read.py (look_3_cut), the D14 amendment
(AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md: Look 3 drops placement="earned_leaf_taker" and counts them).

1. New scripts/look_3_count_read.py: rows, row_bytes, pages needed, the earned_leaf_taker exclusion count - COUNTS AND BYTES ONLY, no
   outcome, fill-price or P&L column ever printed. Add it to scripts/box_tasks.py as a read-only task with a test.
2. New scripts/look_3_cut_paged.py: look_3_cut's exact rows, split into pages each under the cap, each page carrying page i / N, the row range
   and a sha256 of its rows, plus a manifest. The rows come from the same function look_3_cut uses (import it; do not re-implement the cut).
   THE BOX BRIDGE TAKES NO ARGUMENTS (B196_W150_3.md, box_tasks.py ~line 76): add one allowlisted read-only task per page
   (look_3_cut_paged_p1 .. _p4, one more than the ~62 KB projection needs), each printing its page plus the plan's plan_sha and total_rows.
   Each run pulls fresh, so the scorer accepts pages only if every page reports the same plan_sha and total_rows; otherwise it refuses.
3. Proof, on a fixture large enough to need >= 3 pages: concatenating the pages reproduces look_3_cut's unpaged output byte for byte; the
   D14 exclusion count is identical; a missing or truncated page makes the scorer refuse (write that refusal into look_3_cut's reader path
   or a wrapper you own - never a silent partial score).
4. scripts/look_3_cut.py may change only to expose its row function for import and to print which export (single or paged) the look must use.
   Nothing in Look 2's closure changes (common rule 2).
5. Write 12_EXPLORATORY/edge_location/exec_fills/B201_W151_2.md (what was built, the proof, how the 12-15 look uses it). Update B-201's
   HYPOTHESIS_DOCTRINE / H-EXEC-4 row only if it names the export. Merge on green CI.
6. Handoff: "TO RUN: look_3_count_read after 2026-12-13 (window)". Not verified: Look 3's real size (only the box can say).
END OF BLOCK
```

### W151.3 — POWER AND THROUGHPUT, STANDING: EVERY TEST SHOWS WHAT IT CAN SEE AND WHEN IT CAN DECIDE (B-200, B-191)

```
W151.3 - PROOF P3 (every open test's earliest decision date and detectable effect, recomputed at every close; the evidence for Earl's
unit-of-testing decision, B-198) - MODEL: Sonnet
PURPOSE: STEPBACK_W150_1 answered "which tests can decide this season" once, by hand-run script. Make it standing: in the distance table and
beside every look's output, so no look reads "earned" or "closed" without saying what its n could see.

READ FIRST: COMMON_RULES_W151.md (rule 3 no peeking binds you hardest). 12_EXPLORATORY/edge_location/power_ledger/ (STEPBACK_W150_1.md,
its script stepback_w150_1.py, POWER_LEDGER.md, variance_measurements.json), scripts/distance_to_optimum.py, scripts/proof_calendar.py,
04_EXECUTION/PROOF_CALENDAR.md, the latest box distance_read (results/20261206T2055Z_distance_read.md: "THRU STALE (source ran
2026-11-05, 31 d old)").

1. Find why THRU's source is 31 days old and fix it at the source, so distance_read's throughput line is fresh every run. Likely cause:
   result-stem selection still picks 20261105T0200Z_w1002d_proof_calendar_read.md; the 12-05 read (20261205T222021Z) is committed, so
   regenerate with proof_calendar.py --input from it (no box run needed) and make the selector take the newest stem.
2. distance_to_optimum.py gains a PROOF block: per sport, judged tests per week (last 4 weeks), and per open test: unit, judged n, n now
   (counts only), accrual per week, earliest decision date, "this season Y/N", and the smallest |net| per contract its judged n can detect
   (common rule 4's formula; sd from the PREREG or the published measurement, never from forward rows). It reuses stepback_w150_1.py's
   functions (import, don't copy). One line per sport in the sitrep form: "NFL: 3 of 10 open tests decide this season; first 12-14".
3. New scripts/look_power_note.py: given a committed look artifact, write a "power" note per leaf / cell: n, sd used, detectable |net|,
   and the words "this n can only show |net| >= X". It reads n and sd only. It never edits a frozen scorer, a PREREG, LOOKS.json or a look's
   verdict. Notes go under 12_EXPLORATORY/edge_location/power_ledger/look_notes/ (never beside the artifact). Inventory to cover:
   12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md and look_1_result.json, LEAF_MAP_FORWARD_LOOKS.json, LEAF_MAP_V2_FWD_LOOKS.json, and any
   other committed look file you find (list them). Commit the notes (B-200, STEPBACK rec 3).
4. Regenerate PROOF_CALENDAR.md with proof_calendar.py (never by hand). Tests for every new function; merge on green CI.
5. Handoff: the per-sport lines from step 2 verbatim, and how many committed looks now carry a power note. "TO RUN: distance_read (window)".
END OF BLOCK
```

### W151.4 — CONNECTOR: A SECOND MUSE FAMILY (NBA TEAM SHOT ZONES) REACHES THE NBA TREES, SCORED HELD-OUT (rule 25; fills GG-2016)

```
W151.4 - DEPTH (D5b: a factor class APPLIED = a tested split, scored per leaf, net after costs, held out, per arm; Muse families reaching a
tree: 1 -> 2) - MODEL: Sonnet
PURPOSE: one Muse family already reaches a tree (H-DEPTH-ARCH-1: defense tiers, decision_trees/archive_splits.py, vendored at archive SHA
eb2b3e69, PM_ARCHIVE_SPLITS OFF), but the registry doesn't know it. Fix that drift, then wire the next family: NBA team shot zones (own and
opponent shooting by zone). It is the matchup data Earl's own example asks for, and engine v4 today only proxies zones (GG-2016).

READ FIRST: COMMON_RULES_W151.md. Rule 3 also covers H-DEPTH-ARCH-1, H-DEPTH-PAM-7 and EXP-NBAMATCHUP-001 for this block: their forward
data is every NBA game from Oct 2026 on, so you touch NO 2026-27 rows. Rule 10: Muse's archive is read-only, at a pinned SHA; use the git
trees API (gh api repos/eignacio1/sports-intel-archive/git/trees/<sha>?recursive=1) plus the contents API per file. The contents API lists
only 1,000 entries per directory. Do NOT call archive_intake/fetch.py's ensure_clone (it clones). Then decision_trees/archive_splits.py (the
pattern; do not edit it - ARCH-1 is pre-registered), filter_supply.py, 02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml (consumers live here),
tests/asset_orphan_allowlist.txt, 12_EXPLORATORY/nba_applied_w110/RESULT_W110_2.md (line 22: priced NBA history = KXNBAGAME moneyline
2025-26 only, n = 397).

0. Registry drift: ASSET_REGISTRY.toml's muse_nba_defense_tracking_hustle lists consumers = []. Add archive_splits.py with evidence (the
   import path and the vendored SHA). Own rows only (shared file). This is a correction, not the connector's count.
1. Coverage at one pinned archive SHA: shot-zone season-total chunks (C-5800..C-6129, plus as_of re-records C-6130 and later) by season x
   team. Write 12_EXPLORATORY/archive_nba_split/COVERAGE.md. Exclusions: SUPERSEDED chunks only. C-5875 is verified MIA data (its claim-line
   prose was wrong, not the file); C-5846 and C-5882 have correct values (ids only): include all three, keyed by QUEUE team and season.
2. The score needs 2024-25 profiles for 2025-26 games (prior season only: point-in-time). If 2024-25 has fewer than 30 teams DONE, stop the
   score there: the deliverable is the coverage table, the power at the n you would have, and the exact chunk list Muse must finish (the
   window puts it in Muse's claim order). Do not substitute same-season totals.
3. If coverage holds: derive a small table (team, season, rim / mid / three shares and opponent-allowed shares) in 12_EXPLORATORY/
   archive_nba_split/. Score the split on the 397 priced 2025-26 moneyline games: POOLED first (does the split change the arm, net after
   costs, across all games), then per leaf per arm (ride / fade / momentum / no bet), time-split held out, game-clustered, with power beside
   every number (common rule 4). Backward look-back, not a forward PREREG. Register an exploratory row in HYPOTHESIS_DOCTRINE (own id).
4. Wire it: new decision_trees/filters/nba_archive.py exposes the split behind a default-OFF key (built OFF: memory is red). Vendoring the
   derived table follows ARCH-1's precedent (pinned SHA), but putting it on the box is Earl's call (B-134): say so. Add the consumer to
   ASSET_REGISTRY.toml (own rows) and update tests/asset_orphan_allowlist.txt only for your rows; `scripts/asset_registry.py check` passes.
5. Merge on green CI. Handoff: coverage table, n, the pooled and per-leaf results with power, the routing they imply in words, and the
   registry line before -> after. Never "no edge".
END OF BLOCK
```

### W151.5 — PAM INTO THE NBA ENGINE: ARCHETYPES AS ENGINE INPUTS, SCORED HELD-OUT ON 2025-26 (B-014)

```
W151.5 - DEPTH (D1 NBA: personnel / PAM conditioned inside the engine, not only as a tree split; D5b; PAM is "unbelievably valuable ... not
even 1/4 built out yet", operator 11-24) - MODEL: Sonnet
PURPOSE: PAM reaches NBA trees as a split (H-DEPTH-PAM-7, decision_trees/pam_splits.py) and the props shadow, but the game engine prices
every NBA game without it. Put PAM inside the engine and measure, held out, whether it changes the arm the tree picks.

READ FIRST: COMMON_RULES_W151.md. FROZEN / PRE-REGISTERED, read-only, never edited or scored here: H-DEPTH-PAM-5
(12_EXPLORATORY/pam_archetype/), H-DEPTH-PAM-7, and EXP-NBAMATCHUP-001, which is engine v4 itself (HYPOTHESIS_DOCTRINE ~line 155,
PM_NBA_V4 OFF). So engine_v4.py is NOT edited: you write a new engine file that imports v4 unchanged. No 2026-27 rows (they are those tests'
forward data). Then decision_trees/nba_pam_inputs.py (it already builds point-in-time rotation -> PAM ids: reuse it, don't rebuild it),
nba_engine/engine_v4.py, 12_EXPLORATORY/pam_state/ and nba_pam_mass_tier/, ASSET_REGISTRY.toml rows pam_nba_pit_archetypes and
pam_nba_mass_tier (the latter is on tests/asset_orphan_allowlist.txt), RESULT_W110_2.md line 22 (priced NBA history: KXNBAGAME moneyline
2025-26, n = 397), DOCTRINE §1 (the engine's probability is ONE input to the tree, never the bet).

1. New src/prediction_market_bot/nba_engine/engine_v4_pam.py: engine v4 plus each team's rotation archetype mix from nba_pam_inputs (nothing
   later than the game; prove it with a test that shuffles future rows and gets identical inputs). Wire pam_nba_mass_tier if it fits; if it
   doesn't, write why. Default OFF key (built OFF: v4 itself waits on memory, B-141; say so).
2. Held-out score on 2025-26 only (time split): v4 vs v4 + PAM. In this order: (a) POOLED over the 397 priced moneyline games: does PAM
   change the arm the tree picks, and the net after costs of those changed decisions; (b) per leaf per arm of the existing NBA game tree;
   (c) last, the engine's log loss / calibration, never the verdict. Power beside every number (common rule 4: at n = 397 and sd 0.30 the
   pooled detectable |net| is ~0.04 per contract; per leaf it is much larger - say so plainly).
3. Register an exploratory row in HYPOTHESIS_DOCTRINE (own id; not a forward PREREG). ASSET_REGISTRY.toml / tests/asset_orphan_allowlist.txt:
   your rows only; `scripts/asset_registry.py check` passes. Merge on green CI.
4. Handoff: the held-out table, what it routes ("PAM moves N decisions from ride to no bet, net +X at detectable >= Y" or "changes nothing
   at this n"), registry consumers before -> after for both PAM assets. Never "no edge"; a calibration gain is not money.
END OF BLOCK
```

---

## Needs your decision
> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse message (send after 20:52 PT tonight):** in chat and in `04_EXECUTION/MUSE_MONDAY_2026-12-07_DRAFT.md`. It stops every job first, then sets ~75 runs a week, with daily caps (5 queue, 14 total) and per-slot snapshot de-duplication, and ends the charter fetch at the start of every run. All 7 open items plus C-5882 are ruled; the rulings run in Tuesday's ticket run, not tonight. I check Muse at 21:40 PT tonight and 09:00 PT Tuesday.
> **151.4 and B-134:** once the archive split is scored, putting its small derived table on the box is your open B-134 call (vendor at a pinned SHA, recommended). Nothing reaches the box until you say yes.

> **SW-10 handoff (12-07) — open for Earl, one line each, SW-11 owns them:**
> **Unit of testing (SW-10 audit, B-198):** coarser leaves / pooled-sequential / fill-based tests, vs ~one earned leaf a year. Recommended: no new 15-game leaf test until you answer; brief `12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md`.
> **Step-back** (your 12-05 ask): after Look 2, using the brief above.
> **GG-2054:** move the stale Mac root checkout (your machine). Recommended: yes.
> **B-134:** Muse token vs vendoring. Open.
> **Class-O gaps:** GG-1254 (pre-register a forward window for the 11 W89.2 survivors: yes, when ride is next scheduled); GG-416 (re-derive Gate 2/G7 on the tick grid before any gate cites it: yes); GG-408 (EXP-027 NFL incumbent has no artifact: retire the head-to-head recommended).
> **Hard Rule 9** band clause vs ADR-0068 horizon bands: your call (open since 11-30).
> **DECIDED 2026-12-06 14:36 PT (D15, operator: "No don't land the batch"):** #737 batch 2 (79 gaps archived unfixed) is not landed; #737 closed by the window (batch 1 already on main via #743). 150.2 does the evidence version and comments its closures on #737.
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

