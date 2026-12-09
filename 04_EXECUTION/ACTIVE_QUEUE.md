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

## ▶ NOW — WAVE 156 · SW-11 · five Sonnet blocks, 156.1-156.5 (operator 12-09 13:02 PT: "I better start seeing our waves being directed towards result development. Quant, execution, breadth, depth")

**Wave 155 close (verified on GitHub, 12-09 ~21:40Z).** Four PRs merged; the window is landing #779.
- 155.1 #776: **demo fills were production-priced buys crossing resting demo asks.** Why that liquidity left is unknown until
  demo_liquidity_read runs (built; the window runs it after 04Z).
- 155.2 #777: production counterfactual fill read built, labelled outside E1-E3. Not run yet.
- 155.3 #778: **H-POOLED-1 audited and frozen** (F 2026-12-14, decision about 2027-01-26).
- 155.4 #771 / #773 / #780: the Muse map is merged (run-time consumers 1 -> 5). The MLB park x total split stopped at its SPEC (detectable 4.5-11c).
- 155.5 #779: t4-mlb is paused, and every restart path and the health check read the pause. The window fixed a merge entry and a
  ledger-read guard; CI is re-running.

**The window runs after 04Z, one request per push:** demo_liquidity_read, prod_counterfactual_fill_read, activation_read,
t4_mlb_stop (after #779), clv_family_read, pooled_1 counts, and mem_sample_read for tonight. The switch-on runbook is the window's own job (below).

**Where results stand (plain):**
- **PROOF:** one powered forward test is live (H-POOLED-1). LEAF-MAP-FWD's pending leaves and H-EXEC-4 Look 3 (12-15) are frozen. The
  depth splits tested in the last four waves were all closed held-out.
- **EXECUTION:** demo can no longer measure fills.
- **BREADTH:** 76 shadow cells log; the waiting switch-ons and the NFL / MULTIGAME unbuilt cells are where the board grows.
- **DEPTH:** factor classes are built, but none is applied as a passing split.

**Results-first. Pillars: 5 of 5.**
- 156.1 EXECUTION: placement variants on the production counterfactual. Built now, run after Look 3.
- 156.2 PROOF: H-POOLED-1's sd fix (GG-2076, before 12-14), then an H-POOLED-2 candidate table. Expect a stop.
- 156.3 BREADTH: restore the 8 NFL in-play shadow cells silent since 12-04 (GG-2037), before 01-10.
- 156.4 BREADTH / POT OF GOLD: NFL-only and NHL-only multigame combos (W144.4's method extended).
- 156.5 BREADTH / DEPTH: why prop order rows earn no layer-2 price credit (B-148).

**Window decisions under Earl's 12-08 22:14 PT delegation (DECISION_LOG row "Wave 156 window decisions"):**
- **Switch-ons and installs on demo / shadow are the window's**, one per green evening (every hour 00Z-07Z >= 280 MB), each with a box readback,
  rolled back on the first red evening, one DECISION_LOG row per named `*_install`.
- **Order** (NFL first: the season ends 01-10):
  1. NFL T5, EXP-NFLINPLAY-002 (`PM_NFL_INPLAY_SOURCE=apisports`, `PM_NFL_INPLAY_TIMER`), the window's call per the 12-05 note;
  2. NFL ARITH on API-Sports, EXP-NFLINPLAY-003 (Earl ruled 12-06; `PM_NFL_INPLAY_ARITH_SOURCE=apisports`);
  3. NFL combo (`nfl_combo_shadow_install`);
  4. NHL FLOW (`PM_NHL_INPLAY_FLOW`);
  5. NBA multigame combo (`PM_MULTIGAME_COMBO`). Its PREREG judges at 250 rows a leaf, a leaf-level n, which conflicts with B-198(a): the
     window amends it to pooled before switching it on;
  6. NBA engine v4;
  7. PAM / archive split logging.
  NFL engine v3, props demo orders and the NHL in-play install are already live (since 12-04).
- **GG-2075 ruled (156.2 only):** a game is admissible for a backward table only if it started, and every row of it was written, before the
  earliest forward start of any test reading any family of that sport; labelled in-sample / held-out to any fit that used it.
- **H-POOLED-2 is not frozen in-block.** The block commits a draft and its audit, and the window approves by name.
- **Still Earl's:** real capital, the demo order-path price source (his 12-09 ruling: keep production pricing through Look 3), and any change to a
  frozen test's population or measure.

**Pushback (window).**
- **156.2 will probably stop.** NBA / NHL backward rows are almost all inside forward populations, and the totals / moneyline candidates
  are weak or already closed (H-EDGE-5). That is still a result: it says the second powered verdict this season has to come from rows we
  are logging now. That is why 156.3-156.5 put more of the board on the log.
- **156.1 builds a second read before the first (155.2) has a number.** It is kept because Look 3 is 12-15, and the post-Look-3 review needs it ready.
- **What's not here:** memory round 4. Tonight's evening, with t4-mlb paused, decides whether it is needed; the window says so at close.

**Surface:** no switch-on or install from a block (rule 5); the window runs the order above and owns the switch-on runbook. **Box reads:** TO RUN, window, after 04Z.
**Dependencies:** none between blocks. 156.3 and 156.4 edit different rows of market_type_registry.py (rebase at push).
**Audited twice** (independent read-only auditors, 12-09 ~13:40 and ~14:05 PT). Both drafts were NOT READY. All 14 must-fixes are applied: the second
audit replaced 156.3 (no NFL cell needed building), retargeted 156.4 / 156.5 to what is actually unbuilt, and fixed GG-2076's data source.
First audit's fixes:
- 156.4 replaced: its 8 cells were relabelled copies, already built, or blocked;
- 156.5 retargeted to market state;
- the stale switch-on list fixed;
- 156.1 no longer re-asks a ruled question, and runs after Look 3;
- 156.2 limited to admissible rows, with GG-2075 ruled;
- no in-block freeze;
- rule 3 gains the props tests.

**Addendums (operator 12-09 13:35 PT: the blocks were too thin):** each block carries an addendum (156.1-A to 156.5-A) after its own steps;
same terminal, same rules, same handoff. Strategic audit 12-09 ~13:55 PT: SEND WITH CHANGES, all 6 applied (156.1-A now the
liquidity investigation Earl asked for; 156.3-A de-duplicated; 156.5's addendum runs first; one pooled multigame PREREG; 156.2 reordered). **Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W156.md`.

### W156.1 — EXECUTION: PLACEMENT VARIANTS ON THE PRODUCTION COUNTERFACTUAL (built now, run after Look 3)

```
W156.1 - EXECUTION (counterfactual beside E1-E3; GG-527; H-EXEC-5 question) - MODEL: Sonnet
PURPOSE: the placement rule we will use when real execution starts (G6) can only be measured on a real book. Extend 155.2's production
counterfactual read to placement variants, so the post-Look-3 review (after 12-15) has the numbers ready. It runs after Look 3: per-arm
markouts on H-EXEC-4's order stream sit too close to its measure to read before then (rule 3).

READ FIRST: COMMON_RULES_W156.md (rules 3, 12). SESSION_HANDOFF_20261209T1800Z_W155_2.md, scripts/prod_counterfactual_fill_read.py
(its stratified sampler), SESSION_HANDOFF_20261209T1800Z_W155_1.md, GG-527, GG-2073, the 12-09 DECISION_LOG ruling on production pricing.

1. Extend prod_counterfactual_fill_read with placement variants per sampled order: (a) cross at the production touch; (b) rest at the touch
   for 20 s, 60 s, 300 s; (c) 1 tick inside for 60 s. For resting variants at the touch, a fill counts strictly-through prints only (queue
   priority), with at-price prints beside them. For the 1-tick-inside variant we would be alone at the price, so at-price prints are its main number. Price vs production mid at submit; markouts at +1 min and +5 min from production 1-minute
   candles (public, $0). No candle means the order is counted, not filled in. 155.2's existing outputs stay byte-identical (test).
2. Sampling: reuse 155.2's stratified sampler. About 15k orders since 11-06 will not fit a 60 MB / 780 s box task; size the sample to fit, and
   state its n per family x arm.
3. Report per family x arm x variant: n, counterfactual fill rate, cost vs mid, markouts, with game-clustered 95% intervals. Counts, prices and
   markouts only: no settlement, outcome or P&L.
4. INPUTS_POST_LOOK3.md: the variant table's layout, and what each number would tell the review. Cite the 12-09 ruling; no new option set.
5. Box task, read-only, TO RUN after 2026-12-15 Look 3 is published. Fixture tests only before then.
6. Handoff (10 min): what was built, the sample design, and "not verified".
END OF BLOCK
```


**ADDENDUM 156.1-A: WHY "RESTING" ORDERS FILLED AS TAKER, AND WHETHER THE VENUE LEFT OR WE USED IT UP (Earl's 12-09 investigation)**
```
Earl asked on 12-09 for a dedicated investigation (DECISION_LOG ~l.3939), and his ruling (~l.3946) makes any demo-priced arm depend on
demo_liquidity_read. The window files demo_liquidity_read after 04Z (one request per push). Use its result if it is on main when you reach this
addendum; otherwise work from 154.1's demo_fill_counterparty_read result and fixtures, and say which.
1. Explain the mechanism: orders sent as "resting" carried a production-touch limit that crossed the demo book, so they filled as taker. Show it on
   the order rows (limit vs the demo book at submit, from the authenticated demo trade tape).
2. Venue withdrawal vs our consumption: demo prints on tickers we never traded, and our taker fills as a share of all demo prints per ticker,
   per day 11-25..12-08.
3. If we used it up, or crossing persists: PREREG_DRAFT_DEMO_PRICED_ARM.md (pooled, B-198; DRAFT for the window and Earl). Build no order path;
   demo_fill_policy and kalshi_client stay untouched through Look 3 (Earl's ruling). Counts and prices only (rule 3).
```

### W156.2 — PROOF: H-POOLED-1's SD FIX (GG-2076, before 12-14), THEN THE H-POOLED-2 CANDIDATE TABLE

```
W156.2 - PROOF (P3; B-198(b); GG-2076, GG-2075) - MODEL: Sonnet
PURPOSE: H-POOLED-1 starts counting on 12-14, and GG-2076 (its equal-weight sd) must be settled before then. Then find out, honestly,
whether totals and moneylines can carry a second powered forward test this season, from admissible rows only.

READ FIRST: COMMON_RULES_W156.md (rules 3, 4), GG-2075 (window ruling in DECISION_LOG "Wave 156 window decisions"), GG-2076,
12_EXPLORATORY/pooled_forward_1/ (PREREG_POOLED_1.md frozen, POWER_TABLE.md, power_table.py), HYPOTHESIS_DOCTRINE I.6, H-EDGE-5,
LEAF-KEY-FAV-FWD, H-MEAS-1.

1. GG-2076 first: retro_route/results.json holds family means only, no per-game means. Build a streaming read-only box read (per-game means of
   pre-cut held-out games, equal-weight sd, implied n_max), filed as TO RUN. The window runs it by 12-12 and rules on any n_max addendum, logged,
   before 12-14. Do not edit the frozen PREREG.
2. H-POOLED-2 candidate table from admissible rows only (the GG-2075 ruling: rows before the earliest forward start of every test reading that
   family, labelled in-sample / held-out). NFL / NBA / NHL totals and moneylines. Per arm rule: sd, backward net, games a week, games to see
   +0.03, overlap with closed or live hypotheses (H-EDGE-5's RIDE favourite, LEAF-KEY-FAV-FWD, H-POOLED-1's families). H-POOLED-1's alpha is frozen, so the family-wise
   alpha binds H-POOLED-2 only: say so.
3. If no candidate has a measured sd and a backward effect the test could see: write the table and stop. That is a valid result.
4. If one qualifies: PREREG_DRAFT_POOLED_2.md plus one independent read-only audit, applied. **Do not freeze**: the window approves by name.
5. Handoff (10 min): GG-2076's number and impact, the table, draft or stop, and "not verified".
END OF BLOCK
```


**ADDENDUM 156.2-A: THE POWER LEDGER, REFRESHED (which verdicts arrive this season). Order for 156.2: GG-2076 (step 1), then this addendum, then
the H-POOLED-2 table (steps 2-3) using the ledger's "pooled family it could join". If time runs short, step 4 moves to a follow-on block; GG-2076 does not.**
```
STEPBACK_W150_1 counted 13 of 34 open tests that can decide this season; that was 12-06's count. Refresh it with H-POOLED-1 in it, from counts
only (rows / games so far, never a mean or a verdict: rule 3).
1. Extend 12_EXPLORATORY/edge_location/power_ledger/power_ledger.py: for every live forward test (PREREG on main), its judged n, forward
   counts so far, rate per week in season, projected date of each look, and power at the season's end. Flag each test that cannot reach
   its judged n this season, and name the pooled family it could join (B-198).
2. POWER_LEDGER.md regenerated with its source and date; the "decides this season" count before -> after.
3. Box counts as a read-only task (streaming, peak <= 60 MB), TO RUN after 04Z. Fixture tests.
```

### W156.3 — BREADTH: RESTORE THE 8 NFL IN-PLAY SHADOW CELLS SILENT SINCE 12-04 (GG-2037), BEFORE 01-10

```
W156.3 - BREADTH (B1H: 8 NFL T4NFL-ARITH / FLOW shadow cells stale) - MODEL: Sonnet
PURPOSE: the 8 NFL T4NFL-ARITH / FLOW shadow cells have logged nothing since 12-04, because the ESPN scoreboard became unreadable (GG-2037).
The regular season ends 01-10. Restore a permitted free source, or register the gap. Never route around a site that blocks the box
(DATA_SOURCES.toml, D1).

READ FIRST: COMMON_RULES_W156.md (rules 3, 5), GG-2037, 02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml, the NFL in-play runners and their source
adapters, EXP-NFLINPLAY-001 / 002 / 003 (sources each PREREG allows), the 12-05 note and Earl's 12-06 ruling on API-Sports.

1. Diagnose: what the runners call, what the box gets back (error, empty, changed schema), and since when. Use the cells' last rows and logs
   as readbacks.
2. If a permitted free source the PREREGs allow (e.g. API-Sports per the 12-06 ruling) covers what the ARITH / FLOW cells need: wire it behind
   the existing source switch, with fixture tests and golden rows. Switch nothing on (rule 5); the window flips it.
3. If no permitted source fits: register the gap with what each cell loses, and stop.
4. Handoff (10 min): cause, fix or gap, the switch the window flips, its readback, and "not verified".
END OF BLOCK
```


**ADDENDUM 156.3-A: A SOURCE FOR THE 4 FLOW CELLS, AND THE T5 TIMER UNIT**
```
API-Sports gives score, quarter and a minute timer; it has no down, distance or possession, so it cannot restore the 4 T4NFL-FLOW cells (say
that up front in 156.3). Its call budget is already measured (W142.6: 56 of 100 calls on a 13-game Sunday; W148.5: 60 a day with T5).
1. FLOW: search DATA_SOURCES.toml and the free web for a permitted, free in-play play-by-play source with down / distance / possession that the box
   can read (never route around a site that blocks it, D1). Found: wire it behind a default-OFF switch with fixture tests and its PREREG
   question named. Not found: a registered gap per FLOW cell, with what each loses.
2. T5 timer unit (PREREG ~line 38: null on the one finished game read): fetch an in-progress payload if the free plan allows it; otherwise encode the
   PREREG's own exclusion (an unparsed Q4 timer is excluded) as a fixture test. Switch nothing on.
```

### W156.4 — BREADTH / POT OF GOLD: NFL-ONLY AND NHL-ONLY MULTIGAME COMBOS (W144.4 EXTENDED)

```
W156.4 - BREADTH / POT OF GOLD (B4; DOCTRINE §6) - MODEL: Sonnet
PURPOSE: NBA multigame combos already have a shadow pricer (W144.4, scripts/nba_combo_shadow.py, EXP-NBAMULTI-001, PM_MULTIGAME_COMBO OFF).
The open esports-mixed series can't be priced, but NFL-only and NHL-only multigame combos exist in KXMVECROSSCATEGORY. Extend W144.4's method to
them, so the pot-of-gold arm covers the two other sports in season.

READ FIRST: COMMON_RULES_W156.md (rules 3, 5, 12), scripts/nba_combo_shadow.py (read-only), 12_EXPLORATORY/pot_of_gold/MULTIGAME_PREREG.md,
the W110 same-game correlation, the NFL and NHL engines (how their draws / probabilities are exposed), DOCTRINE §6, DECISION_LOG ~l.1961 (10-08
standing authority for new pre-registered shadow arms).

1. Count first: open NFL-only and NHL-only multigame combos in KXMVECROSSCATEGORY-R per day, leg counts, and the share the engines can price.
2. New files with their own ledger and MODEL_ID; nba_combo_shadow.py stays read-only. Joint price from the engines' leg probabilities
   (independent across games). A combo with an unpriced leg is logged "unpriced".
3. One pooled multigame PREREG for the new arm and the NBA amendment together (156.4-A): slate-day unit, per sport, pooled across sports if
   the pricing rule is shared, with power and decision date. Both DRAFT, approved together by the window; no rows exist yet, so no frozen
   population changes. RUNTIME_REGISTRY entry off; memory cost on fixtures in the PR.
4. Cut any sport whose engine does not expose per-game leg probabilities the way NBA's does; NFL first.
5. Switch nothing on (rule 5). Handoff (10 min): counts, share priced, the PREREG's power and date, memory, and "not verified".
END OF BLOCK
```


**ADDENDUM 156.4-A: AMEND THE NBA MULTIGAME PREREG TO POOLED (window switch-on item 5)**
```
12_EXPLORATORY/pot_of_gold/MULTIGAME_PREREG.md judges at 250 scored rows per leaf from >= 40 slate-days (lines ~46-50): a leaf-level n, against
B-198(a) (DOCTRINE §1). PM_MULTIGAME_COMBO stays OFF until it is pooled.
1. Written as part of 156.4's one pooled PREREG draft: pooled scoring per sport (and NBA + NFL + NHL together if 156.4's pricer shares the rule). Unit = slate-day,
   sequential looks on the first Tuesday 10:00Z on or after each n, detectable effect and decision date, with the sd from committed numbers or
   "unmeasured" said plainly. No row of the existing ledger is scored (rule 3).
2. DRAFT: the window approves it by name, then switches PM_MULTIGAME_COMBO on per the switch-on order.
```

### W156.5 — BREADTH / DEPTH: WHY PROP ORDER ROWS EARN NO LAYER-2 PRICE CREDIT (B-148)

```
W156.5 - PLUMBING for D6 credit (B-148), after its addendum 156.5-A, which is the result item and runs FIRST - MODEL: Sonnet
PURPOSE: prop shadow rows already log yes_bid / yes_ask / mid / half_spread (pregame_shadow/runner.py ~118), and size_for is already on prop
order rows (W147.4). But D6 credits layer 2 only from prop order rows that carry price_yes (coverage.price_evidence). On 12-05 that was 1,252
order rows and no credit. Find out why, and fix it if the cause is a missing field on the order row.

READ FIRST: COMMON_RULES_W156.md (rules 3, 5), B-148, d6_read 20261205T074557Z and the newest d6_read (the window files a fresh one
after 04Z; if it lands mid-block, use it), decision_trees/coverage.py (price_evidence), props_arm_orders.py, props_arm_orders_read, EXP-NBAPROPS-001 / 002 (their rows are not scored).

1. If the newest d6_read still shows props_credit [], trace one prop order row end to end: what props_arm_orders writes, and what
   coverage.price_evidence reads. Name the gap.
2. If the order row lacks price_yes (or the field name differs), add it at write time in props_arm_orders.py, with a test and a golden row.
   No change to what is ordered, sized or priced. If the gap is in coverage.py's reading, fix it there with a test.
3. Counts only: no arm scoring (rule 3).
4. Handoff (10 min): the cause, the file(s) touched, the expected d6 layer after the next rows (labelled projected), and "not verified".
END OF BLOCK
```



**ADDENDUM 156.5-A: E1 FOR PROPS - ARE PROP DEMO ORDERS FILLING, AND AT WHOSE PRICE?**
```
Props demo orders (run_props_arm_orders.py, EXP-NBAPROPS-002) are registered live in RUNTIME_REGISTRY; a registry status is not evidence
of running (GG-2013). Nobody has reported whether they write rows, whether they fill, or whether they hit the same production-priced crossing
155.1 found for game markets.
1. scripts/props_arm_orders_read.py as an allowlisted read-only box task (streaming, peak <= 60 MB): placed / filled / cancelled per day per prop
   cell since 12-04, taker share of fills, and the price source of each order (production touch via an unauthenticated getter, T-114, or demo).
   Counts and prices only: no settlement or P&L (rule 3: EXP-NBAPROPS-001 / 002 rows are not scored).
2. If prop orders are production-priced too, add them to 155.1's GG-2073 list (a line, not a fix: the order path is Earl's call).
3. TO RUN after 04Z. Handoff lines added to 156.5's.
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

