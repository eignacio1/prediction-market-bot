# Active queue — the only prompt file to read

> **SW-11. Wave 153 out 12-08 ~20:10 PT: six blocks, 153.1-153.6, below (152 closed; the earned leaf did not replicate). Decide B-198 (unit of testing) and B-134 in "Needs your decision". Memory NOT green. Muse on budget.**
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
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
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

**Verified against:** `origin/main` at ebadc90 (2026-12-08 ~04:20Z, SW-11), GitHub REST, and the box bridge (`deploy_truth_read`
20261208T005759Z: box HEAD 4ee4dd5d; `disk_retention_readback` 20261208T010207Z; `mem_sample_read` 20261208T004448Z; `exec_fills_count_read`
20261208T041036Z).

| Fact | Value |
|---|---|
| Highest GG / ADR | **GG-2064** · **ADR-0079** (T and EXP ids: assign at push time, never pre-assigned here) |
| Gap log | **166 OPEN** (0 CRITICAL · 8 HIGH · 78 MEDIUM · 79 LOW · 1 unlabelled), live grep 04:20Z |
| Registry | **129 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 49 not built** (CLAUDE.md Right-now, generated 12-08) |
| Surface (ADR-0074) | 103 registry-live · 0 unreviewed · 9 no-alarm · **red: memory** (12-07 18Z evening minimum 155 MB) |
| Disk | 68.1% used, 7.9 GB free; retention cron live |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072) |
| Look 2 (due 10:00Z 12-08) | export 301 rows, 31,386 bytes: fits the 52,000-byte cap, 1 page, plan_sha f5d4430137c7c57e (counts only) |
| Open PRs | Wave 151: #751 (151.3, draft) · #752 (151.4, draft) · #753 (151.2) · #754 (151.5, draft) · 151.1 none yet · #686 parked |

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
| POWER (new, W151.3) | **13 of 34 open tests can decide this season** · NFL 5/12 · NBA 7/14 · NHL 1/2 · MLB 0/2 · cross-sport 0/4 | box `distance_read` 20261208T050921Z |
| OPEN gaps | 166 (GG max GG-2064) | 214 peak 12-04 |
| Surface | 103 live · 0 unreviewed · 9 no alarm · **red: memory** (12-07 18Z 155 MB) | `runtime_registry.py surface`; `mem_sample_read` 12-08 00:44Z |
| Disk | **68.1% used, 7.9 GB free** (was 75% on 12-04); retention cron live, compressing daily, 0 errors | SW-11 box `disk_retention_readback` 20261208T010207Z. The "~80% by 12-14" projection is superseded |

*SW-11 Wave 151 close, 12-08 05:30Z: recomputed from box `distance_read` 20261208T050921Z. B1 77/129, B1H 65, B2-B4, D6 (box d6_read 12-04), E1-E3 (fill join 12-03) and P1-P3 are unchanged; the POWER row is new. The measures that move next are E (Look 2, 10:10Z; the earned-leaf flip) and B1H (memory-gated flips once 151.1 + 152.1 deploy).*

---

## ▶ NOW — WAVE 153 · SW-11 · six Sonnet blocks, 153.1-153.6 (operator 12-08 19:27 PT: "give me 6 to send right now for the next wave")

**Wave 152 close (verified on GitHub 12-09 ~03:40Z).** 152.2 #761 MERGED, handoff on main: **the earned leaf did not replicate**: its exact rule
made -0.4c [-3.6, +2.5] on 196 independent 2025 NFL games (detectable >= 4.8c); the price-move condition added nothing (H-LEAF-REPL-1, closed,
parked for R&D). **Not closed:** 152.1 #760 (NHL runner 194 -> 76.5 MB without pandas; live_v2 103.5 MB) and 152.4 #758 (taker fills on their
own row) are green-in-design but now CONFLICT with main; 152.3 #759 (NHL xG: no leaf-arm above zero after costs on 1,309 games, closed, parked)
is a draft. All three went red only because the window's D13 flip broke four guard tests on main (W97; fixed on main f8dae38). 153.1 and
153.2 land #760 and #758 as their first step. **#759 NOT landed (04:20Z 12-09):** CI green at its head but the PR is a draft and conflicts with main (its branch carries old pre-squash commits; the real conflict is one DECISION_LOG row). The window's rebase passed 114 tests locally, but the force-push to the terminal's branch was denied and not worked around; its handoff (SESSION_HANDOFF_20261209T0210Z_W152_3.md) is not on main yet. Landing needs a terminal session (rebase its own 5 commits onto main, mark ready, merge) or Earl's OK to force-push.

**Pillars: 4 + 2 PLUMBING** (exception to the one-plumbing cap, stated: 153.3 is the operator-requested RUNNING measure, B-203, and the fill stall means
the demo arm path is effectively down). 153.1 PLUMBING (memory) · 153.2 EXECUTION, post-incident (the fill stall, B-204) · 153.3 MEASURE
(PLUMBING: RUNNING R1/R2 per phase, B-203) · 153.4 DEPTH, rule-25 connector (PAM NFL archetypes on independent 2025 NFL spreads) · 153.5 DEPTH (Muse's
daily snapshots actually reach the bot) · 153.6 PROOF (the one depth lead, NBA shot zones, re-scored on 2025-26 spreads, ~3x the games).

**Pushback (window).**
- **The earned leaf is most likely a false positive.** One BH rejection in 83 leaf tests is about what q = 0.10 lets through under a global
  null (the audit said so), and it failed on independent data. It stays live in demo (Kelly 0) because it is the only path that exercises
  taker execution end to end, but it is no longer evidence that leaf-level routing finds money. That makes your unit-of-testing decision
  (B-198) more urgent, not less: it is in "Needs your decision" with my recommendation.
- **Post-incident first (DOCTRINE §1a).** The fill sample stalled for five days and the reader that should show it times out on the box.
  153.2 is the most important block in this wave.
- **What's not here:** NFL in-play flips and the NHL in-play install still wait on two green evenings (153.1); B-148 / B-193 props demo orders
  need props_arm_orders_install after memory; a second NHL goalie connector would duplicate H-DEPTH-NHL-1 (collecting).
- **Session ends were too slow** (152.2 took an hour; part of that was fixing my W97 break). Common rule 11 now caps the handoff at 10 minutes,
  written as you go, with no CI wait for a docs-only handoff.

**Surface:** 0 new crons, services or switch-ons. **Audited** (independent read-only auditor, 12-08 ~20:05 PT): READY WITH FIXES; all 6 must-fixes
applied (152.2's price caches are gitignored: blocks re-fetch into their own folders, staggered; #758 must not change Look 3's output; 153.6 scores
only games after W151.4's training window, with a committed spec first; 153.5 never switches on; two PLUMBING blocks stated; 153.2 joins no outcome).
**Dependencies:** none between blocks. **Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W153.md`.

### W153.1 — MEMORY ROUND 3: LAND #760, THEN THE CANCEL SWEEPER AND live_v2 (GG-2060)

```
W153.1 - PLUMBING (the memory gate: every evening hourly minimum >= 250 MB, >= 280 MB for logging keys; it gates +8 B1H cells, nhl_inplay_install
and the B-141 switch-ons) - MODEL: Sonnet
PURPOSE: the evening dips are three processes: run_nhl_shadow_staked (fixed in #760, not yet landed), nba_engine.live_v2 (103.5 MB after
#760) and demo_cancel_sweeper (110-139 MB, GG-2060). Land the first, cut the other two.

READ FIRST: 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W153.md. PR #760 and 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261208T0600Z_W152_1.md;
GG-2060; mem_sample_read 20261208T004448Z (the per-process dips).

1. Land #760: check out its branch, rebase onto main (it conflicts since #755 merged as a squash and main's guard tests changed, f8dae38),
   resolve keeping main's tests, re-run its equality gates (order replay byte-identical, precomputed == computed), push, get CI green, merge
   it. Its single-instance lock for the NHL staked T1/T2 runs comes with it; confirm it is in.
2. demo_cancel_sweeper (GG-2060): find what it holds (it is in the order path: cancels resting demo orders). Cut its peak at the cause with
   an equality gate: the same cancels in the same order on a fixture. Look 2 is read, so its closure is no longer frozen; Look 3 (12-15) uses
   look_3_cut only: do not touch look_3_cut*.py or ab_read.py.
3. live_v2: the remaining 103.5 MB (its handoff names what is left). Same rule: output rows identical.
4. Handoff (10 minutes, rule 11): before -> after per process on the box-sized fixture; "TO RUN: mem_sample_read after two evening slates
   (window)". Not verified: box evening minima.
END OF BLOCK
```

### W153.2 — POST-INCIDENT: WHY THE DEMO FILLS STOPPED, AND A READER THAT FITS THE BOX (land #758, B-204)

```
W153.2 - EXECUTION (E1 / E2 / E3; DOCTRINE §1a post-incident) - MODEL: Sonnet
PURPOSE: H-EXEC-4 Look 2 (12-08, LOOK_2.md): 296 forward fills in the 13 days to 12-03, then 5 in the next 5 days. Orders are still SENT in
volume (arm_funnel_read 20261208T103537Z) but barely fill; NBA team totals 102 games sent / 0 filled, NHL totals 128 / 1. arm_orders_read now
times out on the box (exit 124 at 900 s), so nobody could see it. Find the cause, and make the post-incident read standing.

READ FIRST: COMMON_RULES_W153.md. LOOK_2.md, the arm_funnel_read result, PR #758 and its description, GG-2064 / GG-2061, B-204 in
ROLLING_BACKLOG.md, DOCTRINE §1a.

1. Land #758 first: rebase onto main, resolve (main's guard tests changed, f8dae38), its fixture tests green. **Look 3 guard:** look_3_cut.py
   imports fill_join (and #758 edits fill_join.py, fill_model.py, join.py). Before merging, run look_3_cut on the Look 2 export at main and at
   #758 and show byte-identical output in the PR. If it differs, do NOT merge: write "HOLD FOR WINDOW - changes Look 3" and the window decides.
   Merge #758 before you push any distance_to_optimum.py change (153.3 edits the same file: #758 first, then rebase).
2. A streaming reader that fits the bridge: new scripts/order_attribution_read.py + an allowlisted read-only box task: per day x sport x family
   x arm x placement: orders sent, filled, cancelled, expired, and for non-fills the distance from the touch and the order's lifetime. Counts
   and descriptives only. **It joins no settlement, close, markout or won field for any order after 2026-12-03** (H-EXEC-4 Look 3 is 12-15).
   Peak <= 60 MB, runtime < 5 min on the box.
3. Diagnose the stall with it (file the task yourself: it is light by design; if it is not, write TO RUN): what changed on or after 12-03 -
   placement prices, lifetimes, the cancel sweeper, a code change (git log of c5_execution/, decision_trees/ from 12-01 to 12-08), the NBA
   settlement path, or the market. Name the cause with the evidence, or the two best candidates and how to separate them.
4. Fix it only if the cause is a defect in a demo path and the fix is small and gated by a test; anything that changes what H-EXEC-4
   measures (placement policy, lifetimes) is a proposal for Earl, not a code change. If the cause is in demo_cancel_sweeper, 153.1 owns that
   file: write the fix as a proposal in your handoff (153.1 or the window applies it). Log any fix that restores fills with its UTC time in
   DECISION_LOG, so Look 3 can split its population before and after.
5. Handoff (10 minutes): the cause, the per-day table, the fix or the proposal.
END OF BLOCK
```

### W153.3 — THE RUNNING MEASURE: BUILT vs RUNNING, PER PHASE (R1 / R2, B-203)

```
W153.3 - MEASURE (RUNNING R1 / R2, CLAUDE.md north star, operator 12-07 21:32 PT; DOCTRINE §1a phases) - MODEL: Sonnet
PURPOSE: make "how much of what is built actually runs" a number at every close, so "built OFF" can never again pass as progress.

READ FIRST: COMMON_RULES_W153.md. CLAUDE.md "RUNNING - built vs running" (the binding definition: running = a box readback shows rows newer than
B1H's grace window; registry status is never evidence, GG-2013; reported per component kind, never pooled), DOCTRINE §1a, scripts/
distance_to_optimum.py (B1H's row check), 02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml, ASSET_REGISTRY.toml.

1. Inventory (new scripts/running_inventory.py): every built component by kind (cell runner, engine / model, tree split, logging key, order
   path, box install, Muse intake) with its phase (preparation / incident / post-incident) and its candidate evidence path (which rows on the
   box prove it runs). Sources: RUNTIME_REGISTRY.toml, ASSET_REGISTRY.toml, the default-OFF PM_* switch keys (find them by reading code,
   not by name: list which are on/off switches), market_type_registry. Commit the inventory as data.
2. R1 / R2 in distance_to_optimum.py (its own section; the file is shared with 153.2's E rows: rebase at push): per phase x kind, running /
   built; R2 = every OFF or not-writing item with its gate (memory, approval by name, a look, a switch, a defect) and its age in days.
3. Run it on the box with distance_read (light enough? if not, write TO RUN) and put the first R1 / R2 table in the handoff.
4. Handoff (10 minutes): the table, the ten oldest R2 items.
END OF BLOCK
```

### W153.4 — CONNECTOR: PAM NFL ARCHETYPES ON INDEPENDENT 2025 NFL SPREADS (rule 25)

```
W153.4 - DEPTH (D5b NFL; PAM "unbelievably valuable", operator 11-24; a PAM asset reaching an NFL tree, scored with power) - MODEL: Sonnet
PURPOSE: 152.2 found that Kalshi's free public history lists KXNFLSPREAD for the whole 2025 season (285 games, 1-minute candles): the first
priced NFL corpus that no frozen test owns. PAM's NFL archetypes reach no NFL tree. Score them there.

READ FIRST: COMMON_RULES_W153.md (rule 3: no NFL row from 2026-11-12; H-DEPTH-PAM-WR-1 is FROZEN forward on 2026 team totals: read-only, never
scored here). 12_EXPLORATORY/earned_leaf/replication/ (fetch_lists.py, fetch_candles.py, RESULT_W152_2.md: the 2025 corpus and the bot grid
T2 / T3 emulation). **152.2's caches are gitignored and NOT on main:** copy the fetchers into your own folder and re-fetch there;
re-derive game starts from Kalshi milestones. The public endpoint is rate-capped: fetch NFL spreads only (153.6 fetches NBA), 12_EXPLORATORY/pam_nfl/ and nfl_pam_wr_splits/, ASSET_REGISTRY.toml PAM NFL rows, DOCTRINE §1.

1. Coverage: which PAM NFL archetype tables exist point-in-time for the 2025 season (WR mass, QB, others), per team-week. If none is
   point-in-time for 2025, say so and stop at the coverage table and the power arithmetic.
2. Split: team archetype mix x opponent's pass defence (the PAM-WR-1 idea on a new season and a new market: spreads, not team totals). POOLED
   first, then per leaf per arm (ride / fade / no bet), T3 snapshot, net after the taker fee, time-split held out, game-clustered, power beside
   every number (detectable ~ 2.5 x sd / sqrt(games)). Backward, exploratory row in HYPOTHESIS_DOCTRINE (own id).
3. Wire it as a split behind a default-OFF key (new decision_trees/filters/nfl_pam_split.py) ONLY if the pooled result clears its own
   detectable effect; otherwise write the result and wire nothing (another OFF item counts against R1). Do not touch
   decision_trees/nfl_pam_wr_splits.py (PAM-WR-1, frozen). ASSET_REGISTRY consumer rows only for what you wire.
4. Handoff (10 minutes): coverage, n, pooled and per-leaf result with power, the routing in words. Never "no edge".
END OF BLOCK
```

### W153.5 — MUSE'S DAILY SNAPSHOTS ACTUALLY REACH THE BOT (goalies, refs, lineups, closes; B-134 path)

```
W153.5 - DEPTH (Muse families reaching a live tree; RUNNING R1 for Muse intake) - MODEL: Sonnet
PURPOSE: Muse now spends ~42 of its 83 weekly runs on daily snapshots (NHL closes 09:00, NBA / NHL refs 10:00, NHL goalies 14:00, NBA lineups
16:00 and 18:45 PT, NFL inactives). Verify, end to end, which of them reach the box in time for a pre-game decision, and close the gap.

READ FIRST: COMMON_RULES_W153.md (rule 10: Muse's archive read-only, contents API, pinned SHA; never call ensure_clone). archive_intake/,
filters/nba_depth.py and nhl_depth.py (they read Muse snapshots), scripts/nhl_muse_fetch* and its RUNTIME_REGISTRY entry, B-134 in
ROLLING_BACKLOG.md, Muse's snapshot paths in the archive (snapshots/<date>/...).

1. Trace, per snapshot family: Muse writes at time X -> what on the box fetches it and when -> which filter reads it -> which cell / band
   decides after it. Measure the latency on the last three days from file timestamps and box logs (light reads). Table: family, written,
   on box, read by, decision time, "in time? Y/N".
2. Fix what is broken in a fetch that already exists (small, tested). For a family with no path to the box, build the vendoring path
   (B-134's recommended option) behind a default-OFF key in ALL cases: switching it on is a separate step Earl approves by exact name, after
   memory is green, and a pin bump is his PREREG amendment (nhl_depth feeds H-DEPTH-NHL-1, frozen). Do not edit filters/nhl_depth.py until
   153.1 has merged #760 (it edits that file); rebase first.
3. ASSET_REGISTRY consumer rows for what you prove (own rows). Handoff (10 minutes): the table and what changed.
END OF BLOCK
```

### W153.6 — THE ONE DEPTH LEAD, RE-SCORED WITH ~3x THE GAMES: NBA SHOT ZONES ON 2025-26 SPREADS AND TOTALS

```
W153.6 - PROOF (P2: the Muse shot-zone split, H-DEPTH from W151.4, pooled +4.1c [-0.4, +8.3] on 199 held-out moneyline games, detectable 5.5c)
- MODEL: Sonnet
PURPOSE: the only depth split this window with a positive pooled lead was scored on 397 priced moneyline games. 152.2 found 2025-26 NBA spread
history in Kalshi's public candles (a 1-in-3 sample of 442 games). Re-score the same split, unchanged, on more data.

READ FIRST: COMMON_RULES_W153.md (rule 3: no NBA row from the 2026-27 season). 12_EXPLORATORY/archive_nba_split/ (COVERAGE.md, RESULT.md,
score.py: the split, its leaves and its 2024-25 profiles are FIXED; do not re-cut leaves after seeing data), 12_EXPLORATORY/earned_leaf/
replication/ fetch scripts (NBA transfer used them), RESULT_W110_2.md.

0. **Before fetching any price:** commit 12_EXPLORATORY/archive_nba_split/SPEC_W153_6.md defining the arms for spreads and totals (W151.4's
   FADE is the W109.1 moneyline tree; a total has no favourite: say what ride / fade mean there) and the held-out set: **only games dated
   after the last game W151.4 used for training** (its terciles and arms were fit on the first 198 2025-26 games by date, RESULT.md ~lines
   4-5). Anything earlier is in-sample and is not scored.
1. Data: 2025-26 KXNBASPREAD and KXNBATOTAL from public candles at the bot's grid, fetched into your own folder (152.2's caches are
   gitignored and not on main; the endpoint is rate-capped; 153.4 fetches NFL only). Count games.
2. Score the split as W151.4 defined it (same leaves, same 2024-25 profiles; arms per SPEC_W153_6.md) on the held-out games only: pooled first, per leaf per arm, net after
   the taker fee, time-split held out, game-clustered, power beside every number. Report moneyline, spread and total separately and pooled.
3. Update the W151.4 HYPOTHESIS_DOCTRINE row (H-DEPTH-ARCH-2) with the result. If it holds, write what a pooled forward test would look like as a
   PROPOSAL for Earl's B-198 decision (not a PREREG).
4. Handoff (10 minutes): one sentence (the split made X on N games, detectable >= Y), the table, the routing in words.
END OF BLOCK
```

---

## Needs your decision
> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse:** the 12-07 message was applied 05:00Z (16 jobs, 83 runs/week, STATUS 1.32 MB -> 0.33 MB). **Reply to send now** (in chat and below): IG unfollow watch stays off this week (your call: say the word to turn it on); feed-pulse jobs: does it cost usage; claim order C-5889 then the 61 cut-off chunks; usage % in HEARTBEAT.
> **RULED 2026-12-08 19:44 PT (operator: "Proceed with recommendations for those decisions"): (a)+(b) now, (c) after W153.2; DOCTRINE §1 + HYPOTHESIS_DOCTRINE I.6.** Was: Unit of testing (B-198) - the window recommends (a)+(b): 152.2 showed the one earned leaf does not replicate on independent data (-0.4c on 196 games), and 1 BH pass in 83 leaf looks is weak evidence on its own. (a) **No new 15-game leaf tests**; existing frozen ones run to their looks. (b) **New forward tests at the split / mechanism level, pooled across leaves, with sequential monitoring** (e.g. the NBA shot-zone split if 153.6 holds), each with power and a decision date this season stated up front. (c) **Fill-based execution tests** once 153.2 restores fills. Your call: (a)+(b) now, (c) after 153.2; or something else.
> **RULED 2026-12-08 19:44 PT: vendor.** Was: B-134 - Muse snapshot files on the box: the window recommends **vendor** the small daily snapshot files into the bot repo at a pinned archive SHA (the box already pulls the repo; no token on the box). 153.5 builds that path OFF either way; switching it on is a separate step you approve by name once memory is green (and a pin bump is a PREREG amendment, yours).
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

