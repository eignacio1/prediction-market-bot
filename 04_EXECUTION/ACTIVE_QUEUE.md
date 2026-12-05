# Active queue — the only prompt file to read

> **SW-10 · Wave 145 (12-05 01:00 PT): five Sonnet blocks, 145.1-145.5, four pillar + one plumbing, all independent, all runnable now. Wave 144 closed: NFL coverage split, slate gap (GG-2031 resolved: nothing lost), placement A/B, multi-game parlays, props-ledger rotation (all switches OFF). Box memory not GREEN (markout collector). Muse dark to 12-07.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **212 (2026-12-05) → under 100** (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; 00:26 PT: "It needs direction"). Inflow is ~2-3 a day from the waves.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - 212 OPEN -> UNDER 100, AT LEAST -60 THIS SESSION, FROM A PRE-BUCKETED PLAN - MODEL: Sonnet
PURPOSE: PLUMBING, scored: OPEN gaps before -> after, every batch.

0. Session start per CLAUDE.md (own worktree, claim). Read from origin/main: .claude/commands/gap-agent.md (its never-list and classes
   bind; its "about 15 per tick" pace does NOT: this block's pace replaces it), 03_DECISIONS/GG_BURN_PLAN_2026-12-05.md (the window's
   pre-bucketed list of all 212), the NOW wave's file-owner list (a gap whose fix is in a file a block owns is class W: skip it).
1. WORK THE PLAN IN ORDER, IN BATCHES OF 20 GAPS PER COMMIT. For each gap: open its entry, check the named files / scripts / PRs at
   origin/main by script (exists? merged? renamed? an ancestor of box HEAD for anything that runs?), decide the class, write ONE
   evidence line under its Status line, set the status. A bucket is a hint, never a verdict: "probably" closes nothing.
   - Bucket 1 (text says fixed / superseded / duplicate, 21): verify the fix at HEAD -> RESOLVED (A), or name the surviving gap /
     superseding ADR -> resolved by reference (B).
   - Bucket 2 (names files gone from main, 8): find the rename first (git log --follow / grep). Gone with its premise -> D.
   - Bucket 3 (MLB 2026, 41): the season ended 10-29. A defect in 2026 data or a 2026 run -> D ("season passed; 2026 rows are the
     look-back corpus"). A defect in code that runs again in 2027 -> B, by reference to backlog B-187 (MLB 2027 readiness), adding the
     GG id to B-187's list in ROLLING_BACKLOG.json. CRITICAL GG-166 / GG-170 first: confirm the 2026 resolution path's state, then A, B or D.
   - Bucket 4 (superseded source or host, 18): ESPN / cdn.nba.com / nba_api / the old VPS / Polymarket. Superseded by SW-10 D1 and
     DATA_SOURCES.toml (API-NBA, nflverse, vendored schedule, Kalshi result), ADR-0002 (Polymarket), the box -> B by reference, unless
     the gap is about a consumer still reading the dead source (then it stays, with the consumer named).
   - Bucket 5 (operator-shaped, 18): never decide. One line each with a recommendation in GG_BURNDOWN.md "Operator lines"; the window
     routes them to Earl in one batch. Closing them is not this block's job.
   - Bucket 6 (no hint, 106): CRITICAL / HIGH first, then oldest. A, B, D as above; C (<= 20 min safe fix, no wave-owned file, nothing on
     the never-list) up to 10 this session; L (large) goes on "Large (for waves)" with a size, never started.
2. PACE: one batch of 20 roughly every 30 minutes. Do not stop on a slow batch; skip a gap that needs more than 5 minutes of digging
   (mark it "deferred: <why>") and move on. Do not stop before -60 unless every bucket is worked.
3. EVERY COMMIT: `git pull --rebase` right before the push; scripts/lib/gg_id_uniqueness_check.py; header / status parity
   (CLAUDE.md Step 3); scripts/generate_gap_arm_index.py; GG_BURNDOWN.md per-batch totals (OPEN before -> after, closed by class).
   Never rewrite another session's text.
4. HANDOFF: OPEN before -> after, closed by class and bucket, the Operator lines, the Large list, the deferred list, what you did NOT verify.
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

## ▶ NOW — WAVE 145 · SW-10 · five Sonnet blocks, 145.1-145.5 (operator 12-04 23:45 PT: "144 is done - confirm receipt then give me 5 on the next wave")

**Pillar count (W81): four pillar (145.1 PROOF D6, 145.2 EXECUTION, 145.3 DEPTH connector, 145.4 PROOF first look), one plumbing (145.5).**

**Wave 144 result (verified on GitHub and the box 12-05 07:46Z; the box had pulled W144.5: its dry run shows the rotation):**
- 144.1 (#715): NFL coverage / pressure x protection candidate splits from the weekly Sharp captures, PREREG + look-back, behind
  `PM_NFL_COVERAGE_SPLITS` (OFF). D1 / D5(b) move only once rows log and are judged.
- 144.2 (#712): the slate-gap reader. **Window read 12-05: GG-2031 RESOLVED.** The "quarter of the slate" was the 11-06..11-12 window before
  the arm-order log existed (NBA 47/47, NFL 14/14, NHL 37/39 per family). Since 11-12 the router sees every game with a shadow row but 2 NHL.
- 144.3 (#711): placement A/B by game parity, rest keeps 60 s, built OFF. Not yet: the Look 3 runner's cut at the switch, and an A/B reader.
- 144.4 (#714): NBA multi-game parlays pre-registered (EXP-NBAMULTI-001), own ledger, behind `PM_MULTIGAME_COMBO` (OFF). At least 29,414
  open NBA-only multi-game combos in one fetch; capped at 1 MB/day.
- 144.5 (#713): props ledgers rotate closed days into compressed segments in the daily retention run; box tasks wait for memory (live:
  "[mem-wait] waited 0s"). **Box dry run: ~1.59 GB to compress + ~0.75 GB to rotate.** Projected rate ~0.33 → ~0.02 %/day.
- **Window 12-04 / 12-05:** NBA box scores back (API-NBA: box.json 0 missed games since 12-02); evidence weekly installed with the
  pot-of-gold flag; NHL T5 cells SHADOW (every band now has a logging cell); NFL v3 on for Sunday (D9); doctrine audited and pushed.
- **Box memory still not GREEN:** hours under 250 MB in the last 24 h: 18Z (238), 19Z (160), 23Z (149), 06Z (230). **The markout collector
  (122-165 MB) is in all four**, beside the cancel sweeper, the silent-arms probe or the points shadow. Five built depth / breadth switches
  wait on this (S7, PAM, archive, NFL coverage, multi-game).
- No silent arm. D6 (box 07:46Z): 14 cells on the point estimate, 1 on the lower bound (interim, D8 / D10).

**Pre-flight (WINDOW_RULES 26 + strategic audit 12-05 08:40Z: "send with fixes", 15 must-fixes acted on).**
- 145.1 would have peeked at two frozen tests (LEAF-MAP-FWD's forward rows, H-EXEC-4's post-cut fills): now pre-11-12 rows and scheduled
  look outputs only, built on router v2's pooled model, with D10's bands anchored on constants already pre-registered.
- 145.2 reads the order log for the A/B fields (the fills export has none) and refuses to pool A/B orders into Look 3.
- 145.3: the WR records carry archetype weights, not a "tier mass"; team membership from a point-in-time roster.
- 145.5: the collector's real memory is every demo fill since the epoch (~50k) held on every run, not its done-set.

**Why these blocks / what they move:**
- 145.1 (B-179): PROOF / D6. Your 12-04 decisions D8 and D10: profit regression-backed on the bet's mechanics, acceptance banded.
- 145.2 (B-173b): EXECUTION E1 / E3. The two pieces 144.3 left: the Look 3 runner's cut at T_switch and an A/B reader by `ab_arm`, so
  the placement switch can be your call right after Look 2 (Tue 12-08).
- 145.3 (B-180): DEPTH D5(b) NFL, rule-25 connector with PAM. The NFL WR mass-tier archetypes (2023-2025, `consumers = []`) into the
  NFL passing-yards and team-total trees as a logged split. Sunday is the next slate.
- 145.4 (B-182): PROOF P1 / P2. LEAF-MAP-FWD (frozen 11-12) has no forward scorer. Its pooled-per-sport (60 games) and family-lead
  (40 games) tests have likely reached judged n: the first verdicts of the wave plan's "first scored looks", which slipped from W144.
- 145.5 (B-149): PLUMBING. The markout collector's peak, the one process in every red hour. The gate on five switches.

**Pushback:** 145.1 changes how D6 is counted, not what any arm does; 145.3 logs nothing until memory allows its switch, which is why 145.5
is the plumbing slot over B-177. NHL FLOW (B-181) moved to next: the auditor's swap for a look that can issue verdicts. Moving the markout
collector's minute is a cron change, so it is your call (below), not the block's.
**Surface:** 0 new crons / services. **Dependencies: none** (the window pre-committed `PM_NFL_PAM_WR_SPLITS`). A block that adds a box task or a 12_EXPLORATORY script
confirms the box HEAD contains its merge before claiming a read ran (the deploy gate pulls only when a cron / service file changes).

**File owners (no overlap):**
- **145.1:** new `decision_trees/evidence/profit_bands.py`, `decision_trees/coverage.py` (layer 5 reporting only, lazy import), `scripts/d6_read.py`
  (band counts only), `scripts/distance_to_optimum.py` (D6 row), new `scripts/profit_bands_read.py`, new `12_EXPLORATORY/profit_bands/`.
- **145.2:** new `12_EXPLORATORY/edge_location/exec_fills/look_3_cut.py` and `ab_read.py`, new `scripts/ab_read.py`. **Not** anything Look 2
  imports: `exec_fills.py`, `look_1_run.py`, `exec_fills_export.py`, `fill_join.py`, `scripts/arm_orders_read.py`, `quant/inference.py`, `_fence.py`.
- **145.3:** new `decision_trees/filters/nfl_pam_wr.py`, `decision_trees/filter_supply.py` (NFL adapter only), `scripts/passyds_prekickoff_snapshot.py`
  and the NFL team-total runner (their `load_logging_switches()` call only), `02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml` (pam_nfl_wr_mass_tier
  entry only), new `12_EXPLORATORY/nfl_pam_wr_split/`.
- **145.4:** new `quant/leaf_map_forward.py`, new `scripts/leaf_map_forward_read.py`, new `12_EXPLORATORY/retro_route/forward/`. **Not**
  `leaf_map.json`, `retro_route.py` (read-only use), the PREREG.
- **145.5:** `scripts/demo_fill_markout_collector.py` and its own helpers, new `12_EXPLORATORY/box_memory/`. **Not** `deploy/cron.demo_fill_markout`.
- **Shared, own line each, rebase:** `scripts/box_tasks.py` (145.1, 145.2, 145.4 each add one allowlist line), `HYPOTHESIS_DOCTRINE.md`
  (own rows only).

**Wave 145 common rules:** the Wave 144 rules hold. Pre-registration before any scored row. Kelly 0. Never "no edge". D1. Switch lines
ship OFF; the window turns them on. **Nothing changes what H-EXEC-4 Look 2 reads before 12-08 10:00Z.** No step needs future time
("TO RUN" in the handoff). **Push your branch and open the PR within your first 30 minutes and after every step.** Docs Guard green on
your merge commit. Needs-your-decision lines go in handoffs.

### W145.1 — PROFIT, REGRESSION-BACKED AND BANDED, ON ROUTER V2'S MODEL (SW-10 D8, D10; B-179)

```
W145.1 - PROOF / D6 LAYER 5 - OPERATOR 12-04 15:35 PT: "Profit needs to be regression backed against quant mechanics based on the type of
bet that's being made, market, size etc etc." 15:39 PT (DECISION_LOG SW-10 D10, ~line 3855): "our ACCEPTANCE for "profitability" can be
banded. We don't have enough here yet to definitively base it on one metric - so we can proceed with a range". BUILD IT ON ROUTER V2'S
POOLED MODEL (decision_trees/evidence/model.py: net per arm over sport > family > band > price bin), WITHOUT PEEKING AT A FROZEN TEST - MODEL: Sonnet
PURPOSE: PROOF. Every "profitable" claim rests on a model of the bet's mechanics; acceptance says how far the evidence reaches.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read DECISION_LOG SW-10 D6 / D8 / D10, DOCTRINE §7, coverage.py (layer 5,
   MIN_HELD_GAMES), decision_trees/evidence/ (model, sequential, pipeline, weekly), decision_trees/leaf_map.json + 12_EXPLORATORY/retro_route/
   (v1's fit / held-out split, retro_route.side_net), LEAF-MAP-FWD's PREREG, H-EXEC-4's PREREG (12_EXPLORATORY/edge_location/exec_fills/),
   fill_join.py, arm_orders.py (book_at_submit.spread).
1. Data, no peeking: shadow rows with start_time_utc before 2026-11-12T00:25Z only (v1's corpus); a forward row counts only for a leaf
   LEAF-MAP-FWD has already judged; other forward evidence comes from router v2's always-valid weekly state (exp_output/EVIDENCE_WEEKLY/).
   Realised net only from H-EXEC-4 look outputs (look_1_result.json now, Look 2 after 12-08); pre-cut fills are descriptive. Nothing
   computes an interval on post-cut fills outside a scheduled look.
2. Mechanics: basis (theoretical vs realised) is a factor; arm, family, band / hours to start, price, spread at decision on every row;
   size and placement (maker / taker) fitted on the fill subset only (shadow rows are 1 contract at the taker touch); spread for fills joined
   from logs/arm_orders by order_id inside the new module (fill_join.py not edited). Game-clustered.
3. Bands, anchored on constants already pre-registered (PREREG before any read): loose = held-out mean > 0 on >= 10 games (MIN_HELD_GAMES,
   today's rule); middle = router v2's P(net > 0) >= 0.90 (pipeline.py); strict = BH q 0.10 with lower bound > 0 on >= 15 held-out games
   (retro_route's draft rule) or a LEAF-MAP-FWD judged leaf. The cost of a wrong accept is N/A until G6 (Kelly 0). No edge set by hand.
4. Output: a separate allowlisted read (scripts/profit_bands_read.py, <= 200 MB, per-leaf results in its own result file); d6_read prints
   only the band counts; D6 reports the range, the old count beside it for one wave. coverage.py imports the new module lazily inside the
   D6 function (test: importing shadow_route does not load it). GG-072 consumers re-verified: shadow_route, arm_orders, pregame_shadow/runner,
   web_dashboard, state_of_the_bot, d6_trace_read, distance_to_optimum, d6_read. No arm, order or switch changes.
5. Tests; merge on green; deploy_truth_read (box HEAD contains the merge). Handoff: the bands, today's range, what you did NOT verify.
END OF BLOCK W145.1
```

### W145.2 — PLACEMENT A/B: THE LOOK 3 CUT AND THE A/B READER (B-173b)

```
W145.2 - EXECUTION E1 / E3 - 144.3 BUILT THE GAME-PARITY A/B (OFF) AND LEFT TWO THINGS: THE LOOK 3 RUNNER MUST DROP ORDERS PLACED FROM
T_switch ON (PREREG_W144_3_AB.md), AND NOTHING READS RESULTS BY ab_arm. BUILD BOTH WITHOUT TOUCHING ANYTHING LOOK 2 IMPORTS - MODEL: Sonnet
PURPOSE: EXECUTION. So the placement switch is a clean call right after Look 2 (Tue 12-08 10:00Z), not a wave later.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the W144.3 handoff, PREREG_W144_3_AB.md (§2), the brief's "How Look 2 stays
   clean", 12_EXPLORATORY/edge_location/exec_fills/ (PREREG, SCHEDULE, exec_fills.py, look_1_run.py), exec_fills_export.py, fill_join.py,
   placement_branch.py (T_switch, ab_arm on orders).
1. Both run on the box over fill_join.run records plus their own read of logs/arm_orders/orders.jsonl by order_id for ab_arm / T_switch /
   ab_game (the fills export has no order ts, no ab fields, no unfilled orders). Nothing Look 2 imports is edited; Look 2's output on a
   fixture byte-identical before / after (test).
2. look_3_cut: T_switch from the orders' own field and the recorded switch request; if any order carries ab_arm or T_switch and none is
   given, or the sources disagree, refuse with a non-zero exit.
3. ab_read implements PREREG_W144_3_AB.md §2 exactly: FADE and MODEL_FADE are the comparison, RIDE / MOMENTUM / POT_OF_GOLD an invariance
   check; Primary 1 and 2, delta 0.02, BH q 0.10; prints "unjudged" below 2,108 orders (fill rate) and 15,462 filled contracts (net) per arm;
   the NBA MODEL_FADE 2-6 h candidate judged only at 310 filled contracts in the branch half and >= 30 games. A fixture with a known split
   is recovered. One allowlisted read-only box task.
4. Tests; merge on green; deploy_truth_read. Handoff: the switch request text for Earl after Look 2, what you did NOT verify.
END OF BLOCK W145.2
```

### W145.3 — CONNECTOR: PAM'S NFL WR ARCHETYPES INTO THE PASSING-YARDS AND TEAM-TOTAL TREES (B-180)

```
W145.3 - DEPTH D5(b) NFL, RULE-25 CONNECTOR - THE NFL WR PAM RECORDS (W75.1; qualitative_data/pam/nfl/records.jsonl, taxonomy.json: archetype
weights over WR-VOL / WR-MID / WR-VERT / WR-YAC per player, seasons 2023-2025) HAVE NO CONSUMER (ASSET_REGISTRY pam_nfl_wr_mass_tier).
WIRE THEM INTO THE NFL PASSING-YARDS T1 AND TEAM-TOTAL TREES AS A PRE-REGISTERED LOGGED SPLIT BEHIND PM_NFL_PAM_WR_SPLITS (PRE-COMMITTED,
OFF) - MODEL: Sonnet
PURPOSE: DEPTH. PAM is the operator's "literal inception" of the granularity index and "not even 1/4 built out yet" (11-24).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the records, taxonomy and NFL_WR_MASS_REPORT.txt, SEATS/nfl.toml,
   filters/nfl_splits.py and the W144.1 nflcov module and PREREG (the pattern, incl. router v2 pooling PM_SPLIT_POOLING), filter_supply.py's
   NFL adapter, scripts/passyds_prekickoff_snapshot.py and deploy/cron.passyds_prekickoff (does not source demo_fill.env), the passing-yards
   T1 PREREG (W142.1), DOCTRINE §1, D1.
1. Point-in-time: team membership from a free point-in-time source (nflverse weekly rosters or depth charts as of before kickoff; permitted
   under D1); weights from prior targets only; a record counts from its effective date (2023 season -> 2024-03-01, 2024 -> 2025-03-01,
   2025 -> 2026-03-01). A 2025-season look-back uses the 2024-season records. A receiver with no record is its own leaf.
2. The split: the team's target-share-weighted WR archetype mix x the opposing pass defence, a few leaves. PREREG (incl. the pooling path
   that lets it ever be judged) and a HYPOTHESIS_DOCTRINE row before any row.
3. Logged on passing-yards and team-total rows when the key is on (the runners call load_logging_switches(); cron files not edited); cannot
   change an arm; rows byte-identical with it off (fixture proof). Memory delta on a real slate <= 10 MB.
4. Look-back (descriptive, excluded from verdicts). ASSET_REGISTRY: consumer, layer 2. Tests; merge on green; deploy_truth_read. Handoff:
   leaves, PREREG, the switch line, what you did NOT verify.
END OF BLOCK W145.3
```

### W145.4 — LEAF-MAP-FWD: THE FORWARD SCORER AND ITS FIRST LOOK (B-182)

```
W145.4 - PROOF P1 / P2 - LEAF-MAP-FWD (12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md, frozen 11-12 00:25Z) HAS
NO FORWARD SCORER: NOTHING HAS EVER COUNTED ITS FORWARD GAMES. BUILD THE SCORER EXACTLY AS PRE-REGISTERED AND RUN THE FIRST LOOK ON EVERY
TEST THAT HAS REACHED ITS JUDGED n (LEAF 15 GAMES, FAMILY LEAD 40, POOLED PER SPORT 60) - MODEL: Sonnet
PURPOSE: PROOF. The first verdicts the trees can earn; the strict end of D10's bands.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the PREREG word for word (forward rows, scoring rule, judged n, "scored
   once per test when its n is reached", BH q 0.10 across tests that reach n, reading the result), quant/retro_route.py (dedupe, side_net),
   decision_trees/leaf_map.json (sha in the PREREG), the shadow ledgers and their settled files, HYPOTHESIS_DOCTRINE's LEAF-MAP-FWD row.
1. The scorer: forward rows (start_time_utc >= the freeze), deduped and settled as retro_route does, each placed in its v1 leaf; counts of
   forward games per leaf, family lead and sport. Verify the map's sha first; a mismatch stops the block.
2. A tests-reached table first (counts only, no interval for a test below n). Then the first look on every test at n: mean net, 90%
   game-clustered bootstrap interval, BH across those tests, read as the PREREG says (a routing result; "hypothesis closed (parked for R&D)"
   for an arm that loses; never "no edge"). A test scored now is never re-scored without a new pre-registration.
3. A read-only box task (scripts/leaf_map_forward_read.py, streaming, <= 200 MB). HYPOTHESIS_DOCTRINE row updated with the look.
4. Tests; merge on green; deploy_truth_read (box HEAD contains the merge), run the read. Handoff: tests reached, verdicts, P1 / P2 change,
   the next look date per test, what you did NOT verify.
END OF BLOCK W145.4
```

### W145.5 — BOX MEMORY: THE MARKOUT COLLECTOR HOLDS EVERY DEMO FILL ON EVERY RUN (B-149)

```
W145.5 - PLUMBING (ROOT CAUSE, W79) - BOX mem_sample_read 12-05 07:46Z: EVERY HOUR UNDER THE 250 MB FLOOR IN THE LAST 24 H HAS
demo_fill_markout_collector.py AT 122-165 MB (18Z 238 MB, 19Z 160, 23Z 149, 06Z 230). ITS paginate_fills KEEPS EVERY DEMO-ACCOUNT FILL SINCE
THE EPOCH AS FULL DICTS ON EVERY 10-MINUTE RUN (~50k), THEN load_orders KEEPS ONLY "shadow_order" EVENTS. CUT THE PEAK WITHOUT CHANGING ONE
MARKOUT - MODEL: Sonnet
PURPOSE: PLUMBING (the one slot): the memory gate on five built switches (S7, PAM, archive, NFL coverage, multi-game).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read deploy/cron.demo_fill_markout, demo_fill_markout_collector.py
   (paginate_fills ~190-205, load_orders ~110-125, the done-set, the candle cache), GG-2014, the W139.3 / W140.4 / W142 memory handoffs.
1. Measure first: the import baseline and the peak on a real-size fixture (~50k fills); and from logs/demo_fill_markout.log whether shadow
   orders still get new markouts (if none for days, say so: retiring the job is the operator's call).
2. Cut: slim each page to (order_id, created_time, side, price, count) for order ids in the order set and not done; drop the rest per page.
   A watermark only if a replay proves identical rows. Target: the projected lowest hour >= 250 MB (the 23Z hour needs >= 101 MB off).
   A replay gives byte-identical markouts.jsonl (proof).
3. The cron minute is not yours (a cron edit needs the operator): if :x4 still collides with the points shadow (:14 :24 :44 :54), write
   a Needs-your-decision line naming the install task and a candidate odd minute.
4. Tests; merge on green; deploy_truth_read. Handoff: peak before / after, the projected lowest hour, what you did NOT verify.
END OF BLOCK W145.5
```

---

## Needs your decision

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **Decided 12-04 15:35 PT (D8, D9):** D6 profit is to be "regression backed against quant mechanics based on the type of bet that's being
> made, market, size etc etc" (B-179, next wave); interim counts reported as both numbers. NFL engine v3: "yes - switch NFL on" (ON).
> **Decided 12-04 15:39 PT (D10):** "our ACCEPTANCE for "profitability" can be banded ... we can proceed with a range". D6 is reported as a
> range (today 1-14 cells, interim); B-179 pre-registers the band edges on the regression-backed estimate.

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

