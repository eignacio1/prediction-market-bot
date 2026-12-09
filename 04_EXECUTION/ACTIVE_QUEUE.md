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

## ▶ NOW — WAVE 154 · SW-11 · four Sonnet blocks, 154.1-154.4 (operator 12-08 21:37 PT: "proceed with next wave, 4 for the next one")

**Wave 153 close (verified on GitHub and the box, 12-09 ~06:00Z).** All six blocks merged and their handoffs are on main; #760 and #758 landed too.
- 153.1 #765: cancel sweeper 162.7 -> 37.7 MB; live_v2 103.1 -> 91.5 MB (Mac fixtures; the 90 MB target missed by 1.5 MB).
- 153.2 #766 / #767: order_attribution_read built and run. The fill stall is not code, placement, lifetime or mix.
- 153.3 #763: RUNNING is a number. distance_read 20261209T055813Z: R1 161 of 282 running, 33 with no readback, 80 OFF in R2;
  38 of 39 Muse groups have no consumer.
- 153.4 #764: PAM WR split +2.6c [-0.2, +5.5] vs a detectable 4.3c. Under-powered; nothing wired.
- 153.5 #762: none of Muse's 6 snapshot families reached the box. NHL goalie rows are now readable there (0 -> 590). PR #769 (pin bump) is
  green; the window holds it for your yes (Needs your decision).
- 153.6 #768: shot zones -2.5c [-3.8, -1.2] on 294 held-out games, detectable 1.7c: hypothesis closed (H-DEPTH-ARCH-2, parked for R&D).
- #759: the PR is still open as a draft; its hypothesis is closed (H-DEPTH-NHL-XG-1, parked for R&D). 154.3 lands it.

The window's own reads:
- **fill_cause_read 05:39Z:** 389 of 400 sampled unfilled NBA orders saw no demo trade print at or through their price in the 60 s they rested,
  even 1-3 ticks inside. The fills that do happen land in ~0.5 s or not at all.
- **mem_sample_read 05:57Z:** the 12-08 evening held >= 250 MB (lowest 252 MB at 04Z), before #760 / #765 deployed. One evening clears the
  250 MB floor; none clears the 280 MB logging bar yet. At that 04Z low, run_t4_mlb_live.py held 133 MB, with MLB idle.
- **deploy_truth 05:38Z:** the box runs main.

**Pillars: 3 + 1 PLUMBING.**
- 154.1 EXECUTION, post-incident: what filled us, and why did it stop?
- 154.2 RUNNING (PLUMBING, B-203): built -> running.
- 154.3 DEPTH: Muse's output gets consumers, and #759 lands.
- 154.4 PROOF: the first pooled forward test (B-198(b)), settlement first.

**Pushback (window).**
- **Fills will not come back by waiting.** If our demo fills came from one source that stopped on 12-02 (a demo market maker, or our own
  orders crossing), then resting-order execution can't be measured on demo, and H-EXEC-4 Look 3 (12-15) reads on about Look 2's n.
  That is your decision, framed now (Needs your decision) so it is settled before 12-15.
- **The depth leads failed for the right reasons.** Shot zones and the earned-leaf replication were adequately powered and still lost; only
  PAM WR was short of n. A noisier-than-needed measure is not the problem. The next forward test pools across leaves to get the n (154.4).
  Closing-line value is not the shortcut: H-MEAS-1 licensed it in 1 of 50 families (MLB F3) and found it miscalibrated in NBA / NHL /
  NFL families. So settlement stays primary; CLV is an early warning only.
- **Built is outrunning running.** 38 of 39 Muse groups feed nothing; 33 components have no evidence path. 154.2 / 154.3 attack that gap,
  the window's goal. A consumer map is not running: it only names what must be built, and only a box readback moves R1.
- **What's not here:** memory round 4 (the window reads two evenings first; GG-2060 closes on box evidence), the NFL ARITH flips and NHL
  in-play install (wait on memory), and props demo orders (B-148 / B-193, memory).

**Surface:** 0 new crons, services or switch-ons. 154.2 removes one box-task key (arm_orders_read: the box fell to 27 MB free at 12-08 10:27Z).
**Box reads:** blocks build and fixture-test; they do not file heavy reads (rule 6). **Done = built, tested on fixtures, TO RUN filed;
the window runs the read after 04Z and posts the number.**
**Audited** (independent read-only auditor, 12-08 ~22:25 PT): READY WITH FIXES; all 9 must-fixes applied. They were:
- 154.4 put settlement first, per H-MEAS-1.
- 154.4 reads only pre-11-12 rows and pools per family x arm.
- 154.1 now leads with demo-side tests, because demo and production are separate books.
- Gap ids corrected (GG-2068 belongs to 154.2).
- 154.2 uses the existing R1, and the silent-runner count is 4, not 7.
- 154.2 retires the arm_orders_read key only, because frozen readers import the module.
- #759 moved to 154.3, with its GG-2065 renumbered.
- Done conditions were stated as above.

**Dependencies:** none between blocks (154.1 / 154.2 share distance_to_optimum.py by section).
**Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W154.md`.

### W154.1 — POST-INCIDENT: WHAT FILLED US, AND WHY DID IT STOP ON 12-02?

```
W154.1 - EXECUTION (E1 / E3; DOCTRINE §1a post-incident; B-204) - MODEL: Sonnet
PURPOSE: demo fills went from 53 of 657 orders (12-01) to ~0 a day (12-04..12-08) with the same placement, lifetime and mix (W153.2).
The window's fill_cause_read (20261209T053826Z) shows almost no demo trade prints at our price across the whole epoch, and the fills that
did happen landed within ~0.5 s. So the question is what was on the other side of those fast fills, and why it stopped.

READ FIRST: COMMON_RULES_W154.md. SESSION_HANDOFF_20261209T0530Z_W153_2.md, the fill_cause_read result above, GG-2067,
src/prediction_market_bot/c5_execution/placement/fill_cause.py (how it samples the demo tape; copy the method, do not edit it).

1. Demo side first, 11-29..12-08, per day:
   - from the demo fills endpoint, the share of our fills where we were the taker (`is_taker`);
   - demo /markets/trades around each fill;
   - our own orders on the opposite side of the same ticker within ±2 s (self-cross);
   - demo trade prints per day across all our tickers. This tests "the demo venue's flow dried up" directly.
   Name the counterparty pattern: a demo market maker, our own crossing orders, or real flow.
2. Production tape as context only: for a sample, production prints on the same ticker in the same minute. Report the ticker-match rate and
   the gap between the demo and production touch. Demo and production are separate exchanges with separate books: **production prints are
   counterfactual, not execution evidence (GG-527); they enter no E1-E3 and no H-EXEC-4 row.**
3. Counts only: join no settlement, outcome or P&L (rule 3). Do not change Look 3 or its code (rule 2). Open a new GG for the fill-stall cause
   with what you found, and state GG-2067's Look 3 population split in words (11-18..11-28 late cancels vs 11-29+ on time).
4. Build the reader as one allowlisted read-only box task (streams, peak <= 60 MB, fixture tests). Do not file it yourself: TO RUN.
5. Handoff (10 min): what the fast fills were, the per-day demo flow, what it means for Look 3's n, and "not verified".
END OF BLOCK
```

### W154.2 — RUNNING: TURN BUILT INTO RUNNING (evidence paths, the 4 silent ARITH cells, one box key retired)

```
W154.2 - PLUMBING (RUNNING R1 / R2, B-203; operator 12-07 21:32 PT) - MODEL: Sonnet
PURPOSE: distance_read 20261209T055813Z puts R1 at 161 of 282 built components running; 33 have no evidence path, so they can never
count as running; 80 are OFF in R2. Give the 33 a readback, name every OFF item's gate, and remove the reader that nearly took the box down.

READ FIRST: COMMON_RULES_W154.md. SESSION_HANDOFF_20261209T0400Z_W153_3.md (findings, and decisions it asks the window to confirm),
scripts/running_inventory.py, CLAUDE.md "RUNNING", distance_read 20261209T055813Z (B1H: 4 T4NFL-ARITH cells stale).

1. Before number: distance_read 055813Z (R1 161 / 282). No new box task for R1.
2. The 33 no-readback items: give each an evidence path (a file it writes, a dated log line, a status the box can read), or list it in R2 as
   "no evidence path - cannot count as running" with a GG number. Never count a registry status as running (GG-2013).
3. B1H stale cells: the 4 T4NFL-ARITH cells. Name each one's gate (memory, per this wave). The 2 blocked MLB props cells and the dark NBA
   points cell are off by design, not silent. Turn nothing on (rule 5).
4. scripts/box_tasks.py: delete only the `arm_orders_read` allowlist key (ten readers import scripts/arm_orders_read.py, including the
   frozen look_3_cut.py and exec_fills_export.py: do not edit or delete the module), and remove the duplicate `order_attribution_read` key.
   Close GG-2068 with that evidence.
5. The W153.3 decisions it asked the window to confirm: list each with your recommendation in the handoff; change none of them yourself.
6. Handoff (10 min): R1 per kind and the R2 list, before -> after (the after is computed from the inventory; the window confirms it on the box),
   TO RUN lines, "not verified".
END OF BLOCK
```

### W154.3 — DEPTH: LAND #759, THEN GIVE MUSE'S OUTPUT CONSUMERS (38 of 39 groups feed nothing)

```
W154.3 - DEPTH (D1 / D5b; Muse is the qualitative factor class) - MODEL: Sonnet
PURPOSE: Muse's archive runs clean on its new schedule, but 38 of its 39 groups have no consumer in the bot. A factor is applied only when
it is a tested split (DOCTRINE §1), so each group needs a named path: a seat and a split candidate, a reader, or "R&D, no consumer planned".

READ FIRST: COMMON_RULES_W154.md. running_inventory output for muse_intake, SESSION_HANDOFF_20261209T0500Z_W153_5.md,
12_EXPLORATORY/muse_snapshot_intake/README.md, GG-2070, GG-2071, 02_ARCHITECTURE_DESIGN/SEATS/<sport>.toml, archive_intake/, PR #759.

0. Land PR #759 (W152.3 NHL xG; hypothesis closed, built OFF). Its branch carries old pre-squash commits: cherry-pick only its five own
   commits (f373c3ae0, c30b1f674, 68ab8d35f, 99b973103, 732bbaf7f; not the merge 366cb49b8) onto a new branch from main. Resolve DECISION_LOG by
   keeping both rows. **#759 adds a GG-2065, but main already has a different GG-2065: renumber #759's to the next free id (GG-2072 or later) everywhere it
   appears, then regenerate GOVERNANCE_GAP_ARM_INDEX (never merge it by hand).** Run tests/test_nhl_archive_xg.py, open a PR, merge on
   green, and close #759 pointing to it. Never force-push #759's branch. Its ASSET_REGISTRY rows give 3 Muse groups consumers: re-count after.
1. MUSE_CONSUMERS.toml: one row per archive group: sport, what it holds, point-in-time (yes / no / unknown), the seat it fills (or none),
   the split it would be tested as, status (consumer exists / reader built OFF / R&D). Read the archive through the contents API at a
   pinned SHA only (rule 10). This is a mapping count, not a running count: say so in the file.
2. Readers default-OFF only where the files can reach the box and something will call the reader. Name the caller. NBA / NHL refs are not on
   the box (GG-2071), and filter_supply belongs to no block this wave: for those, write the reader spec and the caller change as a
   proposal. Do not build an orphan.
3. NHL goalies (vendoring on since 12-09): the vendored files are pinned to ab9951c (11-25) until #769 lands, so a count of goalie values on new
   NHL shadow rows is expected to be 0. Write the count as TO RUN, not a finding.
4. No held-out scoring here. List the 2-3 best split candidates with their priced-game counts for a later PROOF block (rule 12: count first).
5. Handoff (10 min): consumers before -> after (mapping), what is built OFF and who calls it, the switch-on each needs (Earl's, after memory).
END OF BLOCK
```

### W154.4 — PROOF: THE FIRST POOLED FORWARD TEST (B-198(b)), SETTLEMENT FIRST; CLV AS AN EARLY WARNING

```
W154.4 - PROOF (P3; B-198(b), B-190) - MODEL: Sonnet
PURPOSE: Earl ruled (12-08) that new forward tests run at the split / mechanism level, pooled across leaves and monitored sequentially,
with the detectable effect and the decision date stated up front. Draft the first one. Settlement net after costs, held out, per arm, is
the verdict (DOCTRINE §1). Closing-line value rides beside it as a secondary early warning, and becomes primary only in a family H-MEAS-1
licenses: today only MLB F3, out of season.

READ FIRST: COMMON_RULES_W154.md (rule 3 especially), DOCTRINE §1 unit-of-testing bullet, HYPOTHESIS_DOCTRINE I.6 and the H-MEAS-1 row,
12_EXPLORATORY/edge_location/meas_close/RESULT.md and results.json, STEPBACK_W150_1 (power convention), scripts/closing_line_read.py and
quant/closing_line.py (W147.3), the v1 LEAF_MAP PREREG (its fit used the earliest 70% of games).

1. Pick the mechanism to pool. Name it, and say why it beats the alternatives. Candidates: an applied factor split pooled across
   families x arms, or an arm rule pooled across leaves. For each: the sd from committed results, the games per week in season, and the
   detectable net per contract at 80% power by each sequential look and by the decision date this season.
2. PREREG_DRAFT_POOLED_1.md:
   - primary measure net after costs (settlement), held out, per arm;
   - looks and an alpha-spending rule;
   - decision date;
   - modal expected outcome;
   - CLV as a pre-registered secondary measure, citing H-MEAS-1's licence status per family.
   DRAFT for Earl: do not freeze it, and do not log a forward row against it.
3. CLV reader (secondary): extend closing_line_read to every family x arm (pool per family x arm, not per leaf). **Rows before 2026-11-12
   only (invert `is_forward`: the existing reader keeps forward rows, which rule 3 forbids).** Label each row in-sample or held-out to the
   v1 map's fit. closing_line_read's own output must stay byte-identical (test it). Streams, peak <= 60 MB. TO RUN on the box.
4. Handoff (10 min): the chosen mechanism and its power table, the draft's decision date, the CLV reader's coverage on fixtures, and
   "not verified".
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

