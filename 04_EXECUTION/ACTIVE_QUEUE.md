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

## ▶ NOW — WAVE 155 · SW-11 · five Sonnet blocks, 155.1-155.5 (operator 12-09 08:56 PT: "give me 5 for the next wave")

**Wave 154 close (verified on GitHub, 12-09 ~17:20Z).**
- 154.1 #772: **the fill stall's cause is the demo book, not us.** Our fills were 99% TAKER on 11-29 (we hit resting demo orders). The share of
  sampled orders that saw a demo print at or through their price fell from 15% to ~0 by 12-02, with no self-cross. **The window's 12-09 claim
  that "the demo book prints almost nothing" was read off a production tape** (GG-2073, W101); corrected here.
- 154.2 #774: 15 of 34 no-readback items got an evidence path; 19 have none (GG-2074); the 4 NFL ARITH cells wait on memory; the arm_orders_read
  key is retired (GG-2068 closed).
- 154.3: the Muse consumer map counts 39 groups, with run-time consumers 1 -> 5, 4 of them once #771 lands. #771 (the #759 re-land) and the map #773 are
  NOT merged: #771 conflicts with main after #775, and #773 is a draft. 155.4 lands both.
- 154.4 #775, merged: H-POOLED-1 drafted. MODEL_FADE pooled across NFL spread, NBA spread and NHL puck line; 587 games to see +0.03 net per
  contract; decision 2027-01-22; held-out pooled backward +0.023 on 161 games, mostly NHL puck line. CLV reader built, not run.
- Memory: the 12-09 04Z low was 252 MB, with run_t4_mlb_live.py at 133 MB and run_nhl_shadow_staked.py still at 165-206 MB after #760. So it is not shown that
  the memory fixes are active in the running processes (155.5).

**Window decisions under Earl's 12-08 22:14 PT delegation (DECISION_LOG row 2026-12-09, "Wave 155 window decisions"):**
- **H-POOLED-1 is approved for freezing** as drafted: +0.03 at 587 games; F = 2026-12-14 if frozen on main before then; NHL puck line stays in the pool (it re-tests a hypothesis closed at
  LEAF-MAP-FWD look 1). CLV stays secondary (GG-2075 ruled: no CLV boundary). 155.3 freezes only after an in-block independent audit finds nothing blocking.
- **Execution measurement:** the window applies ruling (2)(b) because demo liquidity at our prices stopped (whether it was one source is
  155.1's question). 155.2 builds the production counterfactual read, labelled, outside E1-E3 and H-EXEC-4.

**Pillars: 4 + 1 PLUMBING.**
- 155.1 EXECUTION: who was the demo liquidity, and did we eat it? (Earl asked for a full investigation)
- 155.2 EXECUTION: would production have filled us?
- 155.3 PROOF: freeze H-POOLED-1 and build its look scorer.
- 155.4 DEPTH: land #771 / #773, then score the best Muse split held-out.
- 155.5 RUNNING (PLUMBING): stop the idle MLB service, verify the memory fixes are live, close GG-2074 items.

**Pushback (window).**
- **Look 3 (12-15) is now mostly a read of 11-29..12-01.** About 200 of Look 2's 301 forward fills are on-time-cancel orders from three days, and the stall adds
  almost nothing after. Look 3 runs unchanged (rule 2). Its verdict is about a book that no longer exists; read it that way.
- **The auditor found the likely mechanism:** demo arm orders appear to be priced off the PRODUCTION book (`get_market_book` uses an
  unauthenticated call, which routes to production; T-114). Production prices crossing a separate demo book fits the 99% taker share. 155.1 confirms and
  proposes; changing the order path changes H-EXEC-4's population, so that fix is Earl's call, not a block's.
- **If 155.1 finds we consumed the demo liquidity ourselves,** E1 cannot be rebuilt on demo at all. The production counterfactual (155.2) becomes the only
  forward execution read until G6, and it is not execution evidence (GG-527). Say that plainly in every report that uses it.
- **H-POOLED-1 is a selection.** Its families were picked from held-out leads, and NHL carries the backward number. The modal outcome is "no boundary
  crossed" (about 6 in 10). The value is a powered answer by 01-22, not a win.
- **What's not here:** memory round 4 (tonight's evening decides), NFL ARITH flips and NHL in-play install (memory), props demo orders (memory).

**Surface:** 0 new crons, services or switch-ons. 155.5 **stops** one service: t4-mlb, operator-approved 12-08 22:14 PT, until MLB spring
training. **Box reads:** blocks build and fixture-test; heavy reads are TO RUN for the window after 04Z (rule 6).
**Dependencies:** 155.5 edits running_inventory only after 155.4 merges #771 (which touches it), then rebases. 155.1 fixes the getter only in
`fill_cause.py` and readers; 155.2 uses the explicit production getter named in GG-2073. #773 also conflicts with main.
**Audited** (independent read-only auditor, 12-09 ~09:50 PT): READY WITH FIXES; all 12 must-fixes and the should-fixes applied. **Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W155.md`.

### W155.1 — EXECUTION: WHO WAS THE DEMO LIQUIDITY, AND DID WE EAT IT? (the full investigation)

```
W155.1 - EXECUTION (E1; DOCTRINE §1a post-incident; GG-2073) - MODEL: Sonnet
PURPOSE: Earl wants the demo liquidity loss fully investigated. W154.1 showed our fills came from us TAKING resting demo orders, and that
demo prints at our prices went to ~0 by 12-02. Name who posted that liquidity and why it stopped, and whether our ~450 orders a day
placed at the (production) touch used it up. Also fix the measuring error everywhere it lives.

READ FIRST: COMMON_RULES_W155.md. SESSION_HANDOFF_20261209T1620Z_W154_1.md, GG-2073 (incl. the RESULT), the box result
04_EXECUTION/BOX_TASKS/results/20261209T1615Z_demo_fill_counterparty_read.md, scripts/demo_fill_counterparty_read.py, KalshiMarketClient._get (T-114).

0. Confirm the arm-order price source: demo_fill_policy.decide calls client.get_market_book (kalshi_client.py ~1214), an unauthenticated
   _get that routes to PRODUCTION (T-114). Test "production-priced orders crossed the demo book until that liquidity left" against "we depleted it".
   Do NOT change demo_fill_policy or kalshi_client: that is the order path and H-EXEC-4's population, Earl's call. Report and propose only.
1. Hard Rule 13 sweep first: every call that measures the DEMO venue through an unauthenticated getter, which routes to production. Fix
   fill_cause.fetch_trades, list every other hit with file:line, and fix the ones in this block's scope. Corrections are new rows only (DECISION_LOG
   is append-only) plus the H-EXEC-5 row; list the affected published numbers (W133.2 11-29, 20261209T053826Z) in the GG-2073 update.
2. Demo book: authenticated snapshots NOW only (Kalshi keeps no historical book; order age and owner are not exposed: do not infer them),
   for tickers we traded heavily, tickers we never traded in the same families, and new tickers listed after 12-02. Back in time: the
   authenticated demo trades tape (all prints, taker_side).
3. Consumption: our taker fills as a share of all demo prints per ticker, 11-25..12-02, and prints on tickers we never traded (a venue-wide
   change shows there too). Check Kalshi's public changelog / status pages for demo changes around 11-30..12-02 (WebFetch, cite, $0).
4. Name the cause, with its evidence and its strength: production-priced crossing / venue-wide withdrawal / we depleted it / unknown. Write the GG-2073
   update. Counts only: no settlement, outcome or P&L (rule 3).
5. Reader as one allowlisted read-only box task, peak <= 60 MB, fixture tests. TO RUN; do not file it.
6. Handoff (10 min): the cause and its strength, the sweep list, the corrections made, and "not verified".
END OF BLOCK
```

### W155.2 — EXECUTION: WOULD PRODUCTION HAVE FILLED US? (labelled counterfactual, outside E1-E3)

```
W155.2 - EXECUTION (counterfactual read beside E1; ruling 12-08 22:14 PT (2)(b); GG-527) - MODEL: Sonnet
PURPOSE: the window applies ruling (2)(b) under the delegation because demo liquidity at our prices stopped. The demo book can no longer tell us whether our orders would fill at prices that keep the edge. Production can, as a
counterfactual: for each demo arm order, did the production book trade at or through our price on the same ticker while it would have
rested? This is not execution evidence (GG-527). It enters no E1-E3 and no H-EXEC-4 row, and every output says so in its first line.

READ FIRST: COMMON_RULES_W155.md. GG-527, GG-2073 (the production getter it names), SESSION_HANDOFF_20261209T1620Z_W154_1.md,
scripts/thin_market_depth_capture.py (an existing production depth capture), src/.../placement/*.

1. Match rate first. For a stratified sample of demo arm orders 11-18..12-08, report the share whose ticker exists on production with a
   book. Below 50% for a family: report that family as "no counterfactual".
2. For matched orders: during the order's actual rest (submit to cancel, as logged), production prints at or through our limit; the production
   touch vs our limit; and a counterfactual fill flag under two rules: (a) any print through our price; (b) print size >= our size.
   Report per family x arm x day, n and 95% interval. Production prints only, through the explicitly named production getter.
   Our limit was the production touch at submit (if 155.1 confirms), so measure touch vs limit over the rest, not at submit. Reuse
   thin_market_depth_capture books where they cover the ticker; do not build a second capture.
3. Adverse selection, counterfactual: markout from production 1-minute candlesticks (public, $0), the minute close after +60 s, labelled;
   where there is no candle the order is counted, not filled in. Per family x arm. Counts and
   markouts only: no settlement, outcome or P&L (rule 3).
4. A new, labelled COUNTERFACTUAL section in distance_to_optimum.py, outside E1-E3, with its source and date. Fixture tests that the
   label prints first.
5. Reader as one allowlisted read-only box task (streams, peak <= 60 MB). TO RUN.
6. Handoff (10 min): match rate per family, the counterfactual fill rate under both rules, markout, and "not verified".
END OF BLOCK
```

### W155.3 — PROOF: FREEZE H-POOLED-1 AND BUILD ITS LOOK SCORER

```
W155.3 - PROOF (P3; B-198(b), HYPOTHESIS_DOCTRINE I.6) - MODEL: Sonnet
PURPOSE: the first pooled, split-level, sequential forward test. The window approved the draft under Earl's 12-08 delegation: +0.03 at 587
games; F = 2026-12-14; NHL puck line kept in the pool, with its overlap with LEAF-MAP-FWD's family lead disclosed. Freeze it before F so no row is
scored that was seen first, and build the scorer that reads each look exactly once.

READ FIRST: COMMON_RULES_W155.md (rule 3), 12_EXPLORATORY/pooled_forward_1/PREREG_DRAFT_POOLED_1.md, POWER_TABLE.md, power_table.py,
SESSION_HANDOFF_20261209T1700Z_W154_4.md, retro_route.arm_nets / retro_route.dedupe, HYPOTHESIS_DOCTRINE I.6 and the H-MEAS-1 row.

1. Independent audit before freezing: spawn one read-only auditor on the draft. Check that the boundaries match the spending function, that
   arm_nets uses the exact fee and the taker touch, the dedupe, that n counts games with a position, the overlap disclosure, and that no
   row from 11-12 to F is read. Apply its fixes. If it finds something blocking, stop and say so in the handoff; do not freeze.
2. Commit PREREG_POOLED_1.md, frozen, with the approval line (window, under operator delegation 12-08 22:14 PT, DECISION_LOG), F = 2026-12-14,
   and the five look dates as rules (first Tuesday 10:00 UTC on or after n is reached), not as guesses. Update the HYPOTHESIS_DOCTRINE row.
   **This block overrides COMMON_RULES rule 4 in words:** the window approved H-POOLED-1 under the 12-08 22:14 PT delegation (DECISION_LOG
   row 2026-12-09 "Wave 155 window decisions"); a new test, no frozen test's population or measure changes.
   **F guard:** F = 2026-12-14 only if the frozen PREREG is on origin/main before 2026-12-14T00:00Z; otherwise F = the first Monday after the
   merge, and every look moves with it. **Dates:** decision = look 5 by rule (first Tuesday 10:00Z on or after 587 games with a position),
   expected about 2027-01-26, latest 2027-04-13; drop the hard dates 01-06 / 01-13 / 01-22 from the PREREG and the HYPOTHESIS_DOCTRINE row.
   **Overlap:** it re-tests a hypothesis closed at LEAF-MAP-FWD look 1 (12-05, spans 0) inside a pool under its own PREREG. Looks print the
   pooled MODEL_FADE statistic and counts only: nothing per leaf and no RIDE / FADE / MOMENTUM nets until LEAF-MAP-FWD's pending leaves are scored.
   **CLV:** secondary early warning, never a boundary (GG-2075, ruled by the window).
3. scripts/pooled_1_look.py: filters start_time >= F before it parses anything else; reads the settled shadow ledgers, streaming. It refuses to print any statistic unless today >= the look's date AND
   n >= the look's n, and writes each look once (a second run of the same look exits non-zero). Before each look it prints counts only
   (games, positions per family). Fixture tests for: the refusal, the boundaries, the per-game statistic, and the dedupe.
4. An allowlisted read-only box task for the counts mode only (safe any time); the look mode runs only as a window task on a look date. TO RUN.
5. Handoff (10 min): the audit's findings and fixes, the freeze commit, look-1 expectations (date and n), and "not verified".
END OF BLOCK
```

### W155.4 — DEPTH: LAND #771 AND #773, THEN SCORE THE BEST MUSE SPLIT HELD-OUT

```
W155.4 - DEPTH (D1 / D5b; Muse is the qualitative factor class) - MODEL: Sonnet
PURPOSE: 154.3 mapped Muse's 39 groups and named split candidates, but its two PRs are not merged. Land them. Then do what the map exists
for: take the best point-in-time Muse group and test it as a split, held out, per arm, net after costs, with power beside it.

READ FIRST: COMMON_RULES_W155.md (rules 3, 4, 10, 12). SESSION_HANDOFF_20261209T1655Z_W154_3.md, PRs #771 and #773,
02_ARCHITECTURE_DESIGN/MUSE_CONSUMERS.toml (on #773's branch), 12_EXPLORATORY/muse_consumer_map/, STEPBACK_W150_1.

0. #771: merge main into its branch (never rebase or force-push someone else's branch). Resolve DECISION_LOG / GG log by keeping both rows,
   regenerate GOVERNANCE_GAP_ARM_INDEX, and merge on green. Then #773: merge main in, mark it ready, merge on green. Re-count consumers after.
1. Pick ONE candidate from #773's list: point-in-time yes, the most priced games outside every rule-3 population, and a seat in
   SEATS/<sport>.toml. Write SPEC.md first: the split rule, the arm(s), the rows (dates, families) with counts, and the detectable effect at 80%
   power from the per-game sd. If the detectable effect exceeds 4c, or the two merges took more than 60 minutes, stop at the SPEC and say so: do not score an under-powered split.
2. If powered, score held out: a fit window and a later held-out window, per arm, net after costs, game-clustered interval, with the
   detectable effect beside it. Pass or fail, write the HYPOTHESIS_DOCTRINE row (a loss reads "hypothesis closed (id, parked for R&D)").
3. Nothing is wired or switched on. A pass gets a proposed forward test (pooled where possible, B-198), as a DRAFT.
4. Handoff (10 min): consumers after the merges, the SPEC's power, the result if scored, and "not verified".
END OF BLOCK
```

### W155.5 — RUNNING: STOP THE IDLE MLB SERVICE, PROVE THE MEMORY FIXES ARE LIVE, CLOSE GG-2074 ITEMS

```
W155.5 - PLUMBING (RUNNING R1 / R2, memory gate GG-2060; operator-approved stop 12-08 22:14 PT) - MODEL: Sonnet
PURPOSE: memory is the gate in front of the NFL ARITH cells, the NHL in-play install, props demo orders and Muse logging keys. Two cheap
levers: stop t4-mlb until MLB spring training (133 MB at the evening's lowest hour, MLB idle), and prove whether #760 / #765 are actually
running. run_nhl_shadow_staked.py still showed 165-206 MB after #760 merged, and a merge is not a deploy or an activation.

READ FIRST: COMMON_RULES_W155.md. 04_EXECUTION/BOX_TASKS/results/20261209T1609Z_mem_sample_read.md, SESSION_HANDOFF_20261209T0400Z_W153_1.md,
the t4-mlb entry in RUNTIME_REGISTRY.toml, GG-2074, SESSION_HANDOFF_20261209T1620Z_W154_2.md, merge-deploy-activation notes in DEPLOY docs.

0. Guard tests (W97): before changing any registry status, env file or service, grep tests/ for t4-mlb / run_t4_mlb_live and run them.
1. Activation check: run_nhl_shadow_staked.py and demo_cancel_sweeper.py are CRONS (each run starts on the box's current code). For crons:
   the commit each run is on, and whether #760's precomputed filter file exists and is the path taken (the 206 MB reading at 02:27Z was
   before #760 merged at 04:23Z; the only reading after is 165 MB at 14:03Z). For services: start time vs merge time. Read-only task; TO RUN.
2. t4-mlb stop: it will not stay stopped unless every restart path knows. vps_deploy.sh retry_pending_t4, deploy_restart_policy.py and
   deploy.yml restart it when a push touches its imports; healthcheck.sh fails on "t4-mlb is not active"; deploy_truth.DEFAULT_SERVICES lists
   it. Make each read the paused status (skip, print PAUSED), run tests/test_deploy_truth.py, test_deploy_restart_policy.py, test_box_tasks.py.
   Then one allowlisted box task (`t4_mlb_stop`) that stops and disables the service and prints its state. Set the registry status to a
   dated paused status with reason "MLB off-season, operator-approved 12-08 22:14 PT; restart before spring training", re-render
   RUNTIME_MAP, and add a backlog line for the spring restart. Do not file the task: the window files it after merge.
3. GG-2074's 19 items: light items only (an evidence path that needs no new code path). In R2, count t4-mlb as built-OFF, gate "season".
4. R1 after: compute it from the inventory, by kind. The window confirms it on the box.
5. Handoff (10 min): activation per process, the stop task, R1 before -> after, and "not verified".
END OF BLOCK
```


## Needs your decision
> **RULED 2026-12-08 22:14 PT (operator: "Yes you have my approval for the recommendations regarding operator decisions"): all three as recommended.** (1) vendor switch stays on; #769 rebased as #770 and merged by the window. (2) wait for 154.1, then decide (b) as a labeled secondary read. (3) stop t4-mlb until MLB spring training: the window adds a stop task after 154.2 lands (154.2 owns box_tasks.py this wave), registry status in the same PR. Was: SW-11, Wave 153 close - three for the morning:
> **1. Muse NHL snapshots: confirm your yes.** The 153.5 terminal recorded your approval as "Continue -- you have my approvals" and switched
> `PM_MUSE_SNAPSHOT_VENDOR=on` on the box; PR #769 (pin bump to 8243720d) is green. The window did not see that approval, and it is not in
> DECISION_LOG. Your 19:44 ruling said switch-on after memory is green. **Recommended: keep it on and merge #769** (read-only small files;
> NHL goalie rows reached the bot for the first time, 0 -> 590). The window holds #769 until you say yes.
> **2. Execution measurement if the demo book is dead (decide before Look 3, 12-15; 154.1 brings the facts).** (a) Taker orders on demo
> for chosen arms: always fill, but they only measure the cost to cross a thin demo book. (b) Measure execution against the production
> venue's public tape as a labeled counterfactual beside E1. Doctrine says that is not execution evidence (GG-527), so it would need your
> amendment. (c) Accept that real execution evidence waits for G6. **Recommended: wait for 154.1;** if the fast fills were one source that stopped,
> then (b) as a labeled secondary read plus settlement-first pooled tests (154.4), with no change to H-EXEC-4.
> **3. Idle MLB service holds memory.** `run_t4_mlb_live.py` (t4-mlb, the one ACTIVE cell) held 133 MB at the 12-08 evening's lowest
> hour with MLB idle until 2027. Stopping it until spring frees the most memory of any single change, and memory gates the NFL ARITH flips and the
> NHL in-play install. **Recommended: stop t4-mlb until MLB spring training** (no real capital involved; restart is one line). Your call by name.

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

