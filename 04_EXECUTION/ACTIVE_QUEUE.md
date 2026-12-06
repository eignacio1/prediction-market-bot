# Active queue — the only prompt file to read

> **SW-10 · Wave 149 (12-06 13:40 PT): five Sonnet blocks, 149.1-149.5, all independent. Wave 148 closed (148.4 landed by the window). Three Wave 147 drafts stranded since 12-05 (149.1 and 149.5 land them). Look 2 Tue 12-08 10:00Z, then the earned-leaf flip. Muse dark to 12-07 20:52 PT.**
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

## ▶ NOW — WAVE 149 · SW-10 · five Sonnet blocks, 149.1-149.5 (operator 12-06 13:11 PT: "148 is finished ... give me 5 for the next wave")

**State at draft (12-06 13:25 PT, origin/main 7314e0f):** Wave 148 merged 148.1 (#739 earned-leaf taker, OFF), 148.2 (#742 memory
peaks cut at the cause: NHL staked 133 -> 31 MB, passyds 109 -> 56, NBA live v1 164 -> 107, v2 173 -> 132 on fixtures), 148.3 (#738 D1 NFL
{personnel, team} -> {matchup, personnel, team, weather}; H-DEPTH-NFL-V3-1 pre-registered, splits OFF), 148.5 (#741 B1H map fixed, T5 dry
run 56-59 calls / Sunday, EXP-NFLINPLAY-003 decided by Earl 12-06). **Not landed:** 148.4 (#740, waits for a 04Z box run; the window
finishes it), and three Wave 147 blocks stranded as conflicting drafts since 12-05 14:10 PT: 147.1 (#735 props layers 3-5), 147.4 (#733
props size_for), 147.5 (#737 gap burn, 177 -> 170 on its branch). OPEN gaps on main: 182. Box HEAD 9189fe65 (148.2 not yet deployed).
`map_arm_contamination_read` (12-05 22:32Z): legacy rows whose logged arm differs from the frozen artifact - NFL router_v2 17,483 of
34,582, NBA router_v2 11,705 of 101,887, NBA nba_depth 7,431, NHL nhl_v2 2,152, NHL nhl_depth 1,598, challenger_w141 442 / 151 / 156.

**Purpose and measure per block:** 149.1 DEPTH D6 (NBA props per-layer counts; lands 147.1 + 147.4) · 149.2 EXECUTION (E1 on the earned
leaf from 12-08: the D3 lift scoped by switch, GG-2063) · 149.3 PROOF (P1: why ~95k NBA challenger rows match no leaf;
descriptive readers on the map's own arm) · 149.4 BREADTH (B1H +4: NFL ARITH on API-Sports, EXP-NFLINPLAY-003, built OFF) · 149.5 PLUMBING (OPEN gaps 182 -> under 130; lands
147.5; the wave's one plumbing block).

**Pushback (window):** two of five blocks land work already built (149.1, 149.5's first step). That is the cost of three terminals that
stopped without closing; the window now checks every block's PR at each wave close instead of trusting "finished" (W91). No connector
block this wave beyond 149.1 (it is the rule-25 connector: props assets in the tree, uncredited). **Pushback (PROOF, for Earl):** W148.3 put NFL v3's weather / matchup splits at a judged n of 387-1,718 games per leaf; the earliest
leaf is judged at the end of the 2030 season. Per-leaf held-out tests at one sport's volume cannot decide in our lifetime of this
project; the step-back after Look 2 should take pooled / sequential designs (router v2 already pools) as its first question. Not a block
here. **Window owns, not a block:** landing #740 (148.4 stress read) before the 12-08 flip; the B-149 memory measure after 148.2 deploys
(mem_sample_read on two evenings); GG-2061 (join.py cancel label) right after 12-08 10:00Z.
**Surface:** 0 new crons or services;
149.2 and 149.4 add switch lines that ship OFF. **Dependencies:** none between blocks. 149.1 touches `props_arm_orders.py`, never `arm_orders.py`
(149.2's). 149.4 and 149.5 both touch `GOVERNANCE_GAP_LOG.md` (149.4 appends, 149.5 edits status lines).

**File ownership:**
- **149.1:** the branches of #735 and #733 (`coverage.py`, `d6_read.py`, `props_arm_orders.py` size_for logging, their tests and docs).
- **149.2:** `decision_trees/arm_orders.py` (the `is_nfl_per_leaf` return only), `decision_trees/earned_leaf_taker.py` (read),
  `deploy/demo_fill.env` (one commented line), new `12_EXPLORATORY/earned_leaf/FLIP_W149_2.md`. **Not** anything in Look 2's closure.
- **149.3:** `scripts/candidate_arms_read.py`, `evidence/weekly.py`, `web_dashboard.py` (descriptive readers), a new read-only box task,
  new `12_EXPLORATORY/candidate_arm_fix/CAUSES_W149_3.md`. **Not** `leaf_map_v2_forward.py`, `leaf_map_forward.py`, `leaf_key_fav.py`,
  any PREREG, `LOOKS.json`, frozen artifact, `router.py`, `shadow_route.py`, `props_arm_orders.py`.
- **149.4:** `scripts/run_nfl_inplay_shadow.py`, `nfl_apisports.py`, the ARITH pricer's input adapter, `deploy/cron.nfl_inplay` (commented
  lines only), new `12_EXPLORATORY/nfl_inplay_arith_apisports/`. **Not** the EXP-NFLINPLAY-001 / -003 PREREGs.
- **149.5:** the branch of #737; status lines of existing gaps in `GOVERNANCE_GAP_LOG.md`, `GG_BURNDOWN.md`, the gap index.
- **Shared, own line each, rebase:** `scripts/box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, `GOVERNANCE_GAP_LOG.md` (`gg_id_uniqueness_check`
  on every append), `deploy/demo_fill.env`.

**Wave 149 common rules:** the Wave 146 rules hold (`COMMON_RULES_W146.md`). Pre-registration before any scored row. Kelly 0. Never
"no edge". D1. Switch lines ship OFF. **Nothing changes what H-EXEC-4 Look 2 reads before 12-08 10:00Z** (exec_fills.py, look_1_run.py,
exec_fills_export.py, fill_join.py, join.py, c5_execution/demo_fill_policy.py, scripts/arm_orders_read.py, quant/inference.py, _fence.py,
demo_fill_forward_report.py, demo_fill_markout_collector.py, and their imports: check with `python3 -c` before you merge). **No order-writing path changes behaviour
before Look 2** (arm_orders.act, run_nhl_shadow_staked, props_arm_orders): switch OFF = byte-identical, fixture-proved. No peeking at frozen
forward tests: 149.3 fixes how scorers read rows and reports counts, never a score. Every new read streams, peak <= 60 MB measured; box
reads run outside 16Z-04Z. **Push your branch and open the PR within your first 30 minutes and after every step. You are not done until
your PR is merged and your handoff is on origin/main (W146.4); a draft PR at session end is a stranded block.**

### W149.1 — LAND THE STRANDED PROPS D6 WORK: 147.1 (#735) AND 147.4 (#733)

```
W149.1 - DEPTH D6 NBA, RULE-25 CONNECTOR - TWO WAVE-147 BLOCKS BUILT AND STOPPED AS CONFLICTING DRAFTS (12-05 14:10 PT): #735 (W147.1,
props layers 3-5: coverage.d6_layers reads leaf_maps/nba_props_v2.json, d6_read layer 3 from router_candidates.nba_props.prop_split_kept,
skip reasons counted; fixture props layer-4 cells 0 -> 6, layer 5 stays 0) AND #733 (W147.4, prop order rows carry the arm_sizing.size_for
record; placed stake unchanged, $1 flat demo, Kelly 0). LAND BOTH - MODEL: Sonnet
PURPOSE: DEPTH (D6 NBA per-layer counts; props credited). Box d6_read 12-05 07:46Z NBA per_layer [13,12,12,9,5,9,5], wired 5 / 28.

0. Session start per CLAUDE.md. Read both PR bodies and diffs, the W147 blocks for 147.1 / 147.4 in ACTIVE_QUEUE (now IN FLIGHT), W147.2's
   handoff (map_arm: props_arm_orders stays on the post-split arm, GG-072 consumer list).
1. #735 first: rebase on origin/main, resolve (nav files: take main's), rerun its tests, mark ready, merge on green. Then #733 the same
   way. With PROPS_SIZE_FOR_CUTS unset, every order's event, reason, side, ticker, price_yes and stake_usd are identical on a fixture
   replay; only the added size_for / size_for_would_cut / size_for_cut_applied / size_for_error fields differ. Props orders are book
   PROPS_ARM_ORDERS (logs/props_arm_orders/orders.jsonl), outside H-EXEC-4 (PREREG s1). #733 brings arm_sizing / row_sizing into the
   live props process: measure its peak RSS before / after on a fixture (the box is memory-red).
2. 147.1 item 3 (pam_player_x_opp logged field) stays undone: register it as a backlog line, not here.
3. deploy_truth_read, then d6_read (outside 16Z-04Z). Report NBA per-layer counts before / after and props_cells with each cell's layers;
   say which layer each of the 12 prop cells stops at and why (evidence vs plumbing).
4. Close both W147 claim rows. Handoff: per-layer counts, what you did NOT verify.
END OF BLOCK W149.1
```

### W149.2 — THE 12-08 FLIP, MADE A SWITCH: D3 SCOPED SO ONLY THE EARNED LEAF TRADES (GG-2063)

```
W149.2 - EXECUTION E1 - 148.1 BUILT THE EARNED-LEAF TAKER (PM_EARNED_LEAF_TAKER, OFF; REFUSES BEFORE 2026-12-08T10:00Z), BUT THE NFL
PER-LEAF WITHHOLDING (arm_orders.act ~259, is_nfl_per_leaf, NFL_PER_LEAF_REASON ~205, W117.1 A3) HAS NO SWITCH AND RETURNS FIRST, SO ON
ALONE PLACES NOTHING (GG-2063). THE WINDOW'S SCHEDULED 12-08 11:40Z RUN MUST NOT HAND-EDIT CODE - MODEL: Sonnet
PURPOSE: EXECUTION (E1/E2 on the earned leaf from 12-08). D12: "put the demo orders on the leaf".

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read SW-10 D3 and D12, GG-2063, the W148.1 handoff and TAKER_W148_1.md,
   arm_orders.py (~200-215, ~250-262), earned_leaf_taker.py, the accepted qualification PREREG (12_EXPLORATORY/earned_leaf/, PREREG:47
   option 2: "this leaf only" vs "all NFL per-leaf leaves"), the Needs-your-decision line on D3 scope.
1. Switch PM_NFL_PER_LEAF_SCOPE: unset / "withhold_all" = today, byte-identical; "earned_leaf" = the withholding returns False only
   when earned_leaf_taker.applies(row, router, arm) AND the taker switch is ON (GG-2063's fix; a test proves earned_leaf + taker OFF still
   returns NFL_PER_LEAF_REASON, so the leaf never gets a resting order, placement A); "lift_all" = the operator's 12-03 D3 as written,
   with the earned leaf still taker-only. Before the cutoff any value behaves exactly as withhold_all (same reason string; a refusal field
   only). A commented line in deploy/demo_fill.env.
2. Replay proof: one NFL slate of arm-order rows through act() with (unset), (earned_leaf + taker ON after the cutoff), (lift_all): counts
   placed / skipped by reason per setting; the earned leaf's orders carry placement="earned_leaf_taker" and are dropped by ab_read.
3. FLIP_W149_2.md: the order for the window's 12-08 run: Look 2 read -> deploy (ships 148.2 and Wave 149 together) -> deploy_truth_read
   -> the scope and taker switches IN THE SAME STEP -> a first-order readback box task; the rollback line. Env lines written for both of
   Earl's answers (leaf only -> earned_leaf; all -> lift_all), each with the taker ON; with no answer, D3 as decided 12-03 stands and the
   doc says which line that is. With counts from the replay, how many orders per setting enter H-EXEC-4's population (book ARM_ORDERS)
   from Look 3 (12-15); whether taker orders are excluded from H-EXEC-4 is a pre-registration question for Earl (a Needs-your-decision
   line). Nothing in join.py / exec_fills changes here (GG-2061, cancel_60s label, after 12-08). Nothing switched here.
4. Look 2 import check (arm_orders.py is outside the readers' closure; prove it again). Tests; merge on green; deploy_truth_read. Handoff:
   the switch, the replay table, what you did NOT verify (no live order placed).
END OF BLOCK W149.2
```

### W149.3 — CHALLENGER ROWS: WHY 95,000 NBA ROWS MATCH NO LEAF, AND THE DESCRIPTIVE READERS ON THE MAP'S OWN ARM (GG-2057)

```
W149.3 - PROOF - BOX map_arm_contamination_read 12-05 22:32Z (04_EXECUTION/BOX_TASKS/results/20261205T223256Z_map_arm_contamination_read.md):
leaf_not_in_artifact NBA router_v2 38,294 / 101,995 AND nba_depth 56,801 / 101,995 ROWS; legacy rows whose logged arm != the artifact:
NFL router_v2 17,483 / 34,582, NBA router_v2 11,705, nba_depth 7,431 (UPPER BOUND: its own arm is the depth override), NHL nhl_v2 2,152,
nhl_depth 1,598. THE FROZEN SCORERS ARE ALREADY SAFE: leaf_map_v2_forward.py ~122-139 SCORES EVERY ROW ON THE FROZEN ARTIFACT'S ARM BY
LEAF ID (GG-2057: "LEAF-MAP-V2-FWD is not affected"); leaf_map_forward.py ~90-143 AND leaf_key_fav.py ~61-66 NEVER READ A LOGGED ARM.
THE DESCRIPTIVE READERS DO - MODEL: Sonnet
PURPOSE: PROOF (P1: rows a forward test can actually use). Counts only; no score is read.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2057, the W147.2 handoff, candidate_arm.py (own_arm, is_legacy),
   map_arm_contamination_read.py, leaf_map_v2_forward.py ~122-139, candidate_arms_read.py, evidence/weekly.py, web_dashboard.py.
1. Do not edit leaf_map_v2_forward.py, leaf_map_forward.py or leaf_key_fav.py. Apply own_arm / is_legacy only to the descriptive readers
   (weekly.py, candidate_arms_read.py, web_dashboard.py). For nba_depth and nba_props a legacy row's own arm is unknown (the override was
   not logged separately): exclude and count it, never rescore it from the router_v2 artifact.
2. The real deliverable: why 38k NBA router_v2 and 57k nba_depth rows have a leaf id the artifact does not hold. Key format, epoch,
   a leaf the map dropped, or unmapped by design? Count by cause, from code and a box read. If it is a key mismatch in a frozen scorer's
   row population, write it up as a Needs-your-decision line for Earl (which rows the scorer reads is a pre-registration matter); fix only
   descriptive readers here.
3. New read-only box task (outside 16Z-04Z) for the cause counts. It imports no scoring function (score_test, due, cluster_bootstrap) and
   writes no LOOKS.json; a test asserts its output has no mean / lo90 / p / CI keys.
4. Tests; merge on green; deploy_truth_read. Handoff: cause table, readers fixed, the operator line if any, what you did NOT verify.
END OF BLOCK W149.3
```

### W149.4 — NFL FULL-GAME IN-PLAY (ARITH) ON API-SPORTS: BUILD EXP-NFLINPLAY-003, OFF

```
W149.4 - BREADTH B1H - OPERATOR 12-06 ("proceed with the recommendation"): ARITH ON API-SPORTS DECIDED YES AS EXP-NFLINPLAY-003 (PREREG +
sha256 COMMITTED, e2c8b12; 6-MIN CADENCE, A NEW ADDENDUM, NOT THE REGISTERED 2-MIN TEST). THE 4 T4NFL-ARITH CELLS WRITE NOTHING WHILE ESPN
403s THE BOX (GG-2037). T5 ON THE SAME SOURCE: DRY RUN 56-59 CALLS ON 11-29's 10 GAMES, MAX 30 / UTC DAY, 58 MB RSS ON THE MAC
(W148.5). BUILD THE RUNNER CHANGE BEHIND A SWITCH, OFF - MODEL: Sonnet
PURPOSE: BREADTH (B1H +4 NFL ARITH cells once the window flips). First rows 12-08 to 12-13 per W148.5.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read EXP-NFLINPLAY-001, -002, -003 PREREGs, the W140.1 / W142.6 / W148.5
   handoffs, run_nfl_inplay_shadow.py (~15, ~55, ~512 bands), nfl_apisports.py (~45 timer), the ARITH pricer, budget.json,
   DATA_SOURCES.toml ~78-87, RUNTIME_REGISTRY ~1653-1665.
1. Build to -003 exactly (05_RESEARCH_EXPERIMENTS/, sha 91bb8293...): the pricer called with possession="", yards_to_endzone=None,
   down=0; rows tagged source=apisports, mode=arith_no_drive; no price while PM_NFL_INPLAY_TIMER is undeclared; halftime and OT write no
   row and are counted; Q4 rows tagged by quarter, reported apart and never counted as independent of T5 (-003 says "Q1-Q4" under What
   is tested and "Q1-Q3" under Build: flag it for the window, build Q1-Q3 + tagged Q4). -003 has no feed-lag gate: do not invent one.
   poll_due (nfl_apisports.py ~161-181) becomes 6 minutes across [kickoff, kickoff + 4.25 h] under the switch only; OFF keeps today's.
2. Switch PM_NFL_INPLAY_ARITH_SOURCE (OFF) on the existing runner; T5 and ARITH share one call budget, hard stop 90 of 100 / day: show
   the arithmetic for a 13-game Sunday with both on. With the switch OFF the runner's output is byte-identical (fixture proof).
3. Dry run on a synthetic API-Sports-shaped scoreboard built from nflverse play-by-play for 11-29 (W148.5's harness): rows per ARITH
   cell, calls (re-run nfl_t5_dryrun.py budget and match -003's 60 / 56, or log the deviation), peak RSS. Draft the commented env / cron
   lines and the promote line. -003 calls the switch-on "install-class, like 002 stage 2": if that is a crontab change it is an
   `_install` task with Earl's yes by name; if env only, a window flip. Say which.
4. Look 2 import check. Tests; merge on green; deploy_truth_read. Handoff: rows / calls / RSS, the flip lines, what you did NOT verify
   (no live capture; the timer unit).
END OF BLOCK W149.4
```

### W149.5 — GAP BURN, DIRECTED: LAND 147.5, THEN 182 → UNDER 130

```
W149.5 - PLUMBING - OPEN gaps on main 182 (grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md, 12-06 13:20 PT). W147.5's
batch 1 (#737, 7 closed with evidence, GG-2050 one-line probe fix + test) stopped as a conflicting draft. Waves 147-148 opened ~12 new
gaps. OPERATOR: under 100 EVENTUALLY - MODEL: Sonnet
PURPOSE: PLUMBING (OPEN gaps 182 -> toward 130; report the live count, it is a target, not a promise). The wave's one
plumbing block.

0. Session start per CLAUDE.md. Read GG_BURN_PLAN_2026-12-05.md (6 buckets), the /gap-agent skill's evidence classes, #737's diff.
1. Land #737 first: rebase, resolve (gap index: regenerate; nav files: take main's), merge on green.
2. Then by bucket, largest first, with evidence per gap (a merged PR / commit / box result that resolves it, or a superseding gap):
   resolved-by-later-work, duplicates (merge into one, cross-reference), stale (the condition no longer exists: show the check). Large ->
   stays OPEN with a backlog id (gap-agent class L); MLB-offseason -> WATCH with the 2027 re-check date if the condition only exists in
   season; Bucket 5 (class O: pre-registration, Kelly, G6, operator calls) -> one line each for Earl, never closed here. No new status
   token. Never close a gap by rewording it. Never touch a gap a live Wave 149 block owns (GG-2057, GG-2059..2063, GG-2037), any gap whose
   fix lives in a file a 149 block owns (class W), or one in Look 2's closure before 12-08 10:00Z (GG-2060, GG-2061, demo_fill_policy).
3. Push every 10 closures (one commit each batch, gg_id_uniqueness_check + index regenerated). If a gap needs code, a one-line fix with a
   test is fine; anything larger gets a backlog id and stays OPEN.
4. Handoff: count before / after from the live grep, closures by bucket, any gap you reopened, what you did NOT verify.
END OF BLOCK W149.5
```

**Audit (independent, 12-06 13:35 PT): SEND WITH FIXES, 7 must-fix applied** (149.3 rescoped: the frozen scorers already read the artifact's arm, so it fixes descriptive readers and finds why ~95k NBA rows match no leaf; 149.2 scope requires the taker ON and states H-EXEC-4's population; 149.1 switch name and identity test; 149.5 no new status token, operator gaps untouched; demo_fill_policy.py added to the Look 2 list).

---

## ⏳ STRANDED — WAVE 147 (147.2, 147.3 merged; 147.1 #735, 147.4 #733 landed by W149.1; 147.5 #737 by W149.5) · SW-10 · five Sonnet blocks, 147.1-147.5 (operator 12-05 09:49 PT: "146 is done ... Give me 5 for the next wave")

**Pillar count (W81): four pillar blocks (147.1 + 147.4 DEPTH D6 props, 147.2 PROOF, 147.3 PROOF / desk), one plumbing (147.5). Honestly: only
147.1 + 147.4 together can move a pillar number at close (D6 for the 12 NBA prop cells); 147.2 and 147.3 fix and add measures.**

**Wave 146 result (GitHub + box, 12-05 ~17:50Z):**
- 146.1 (#722): the earned leaf (`NFL|NFL_SPREAD|T3|4|down`, now `...|firmed` under 146.6's key, same members) has a pre-registered decay
  watch (no post-look games yet; first data after the Thu 12-10 slate), a capacity band ($4.0k-$6.8k a week careful, $22k-$37k median, at
  the far touch; market ceiling only), the strict band fixed, and its qualification PREREG as a DRAFT for you. CLV could not be measured:
  every leaf row is its ticker's last shadow row (GG-2058).
- 146.2 (#727/#729): the LEAF-MAP-V2-FWD scorer runs: 1,052 forward rows, 0 of 442 tests at judged n yet. POT_OF_GOLD is reachable from a
  leaf map (GG-2051 fixed). Found: live filter splits overwrite every candidate map's logged arm (GG-2057, 93 of 1,052 rows).
- 146.3 (#723/#731): **honest B1: 63 cells writing** (old count 77 / 129); 10 with no rows (4 NFL in-play ARITH blind since ESPN; the rest
  outside the ledger map, now "unverifiable"); 4 identity copies not counted. NHL FLOW built, OFF.
- 146.4: the markout collector's retire task (approve by name, not before 12-08 10:00Z); a stale checkout can't start a block, and a
  handoff can't be written until the session's commits are on main.
- 146.5: Kalshi's result vs NBA finals: 0 disagreements on 1,500 markets; the fallback (OFF) would settle 0 rows today, so it stays off.
  Finals-lag alarm live; it shows MLB with 32 overdue unsettled rows (oldest 10-16).
- 146.6: the favoured-side leaf key challenger (LEAF-KEY-FAV-FWD) pre-registered; 173 of 464 v1 leaves split; nothing separated yet.
- Gaps: 177 OPEN (live grep 12-05 17:55Z; the burner closed ~40, the waves opened more).

**Pre-flight (WINDOW_RULES 26 + strategic audit 12-05 18:05Z: "hold", 7 must-fixes acted on).** 147.1's premise was stale (props
layers 2 / 7 already credited; the gap is 3-5); 147.2 would have changed the live props order path; 147.3 would have rewritten the earned
leaf's frozen CLV definition; portfolio risk swapped for props layer 6 so D6 can move.

**Why these blocks / what they move:**
- 147.1 (B-148): DEPTH D6 NBA, connector. The 12 NBA prop cells: layers 3-5 (the props leaf map's tested splits and leaves) are not
  credited, and `props_credit` is empty on 1,252 prop order rows. Props are the retail flow the operator wants first.
- 147.2 (GG-2057): PROOF. Every candidate map's evidence is contaminated by live split overrides until each logs its own arm.
- 147.3 (B-190 + B-191, GG-2058): PROOF / desk. A closing price from the price archive (a descriptive CLV per leaf, beside the earned
  leaf's pre-registered one, which stays as frozen) and research throughput as a standing measure.
- 147.4 (B-193): DEPTH D6 NBA. Layer 6 for props: `size_for` logged on prop order rows (sizing stays flat, Kelly 0), so with 147.1 the 12
  prop cells can reach wired. Portfolio risk (B-184) moves back to LATER: Kelly is 0 and the earned leaf's orders are withheld till Look 2.
- 147.5: PLUMBING. A directed gap burn, 177 → <= 120, toward your "under 100".

**Pushback:** the auditor swapped portfolio risk out for props layer 6 so D6 can actually move. B1 reads lower than it used to: honest.
**Surface:** 0 new crons / services. **Dependencies:** none in code. 147.1 reads only prop_split_* and leaf_id from the nba_props
candidate, never `arm`, so 147.2's logging change cannot move it.

**File owners (no overlap):**
- **147.1:** `decision_trees/coverage.py` (props layer credit only), `scripts/d6_read.py`, `scripts/run_nba_engine_props_shadow.py` (a
  separate logged-only PAM field), new `12_EXPLORATORY/nba_props_d6/`.
- **147.2:** `decision_trees/shadow_route.py` (candidate_fields), `decision_trees/router.py` (the override path's logging only), the
  candidate readers candidate_arms_read.py, evidence/weekly.py, quant/leaf_map_v2_forward.py, web_dashboard.py, nhl_depth_recount.py; new
  `12_EXPLORATORY/candidate_arm_fix/`. **Not** `props_arm_orders.py` (a live demo order path that stays on the post-split arm).
- **147.3:** new `quant/closing_line.py`, new `scripts/clv_read.py`, `scripts/distance_to_optimum.py` (throughput row only), new
  `12_EXPLORATORY/clv/`. **Not** `quant/earned_leaf.py` or its PREREG (frozen definition).
- **147.4:** `decision_trees/props_arm_orders.py` (size_for logging only), new `12_EXPLORATORY/props_layer6/`. Not `arm_sizing.py`, `risk.py`.
- **147.5:** status lines of existing gaps in `03_DECISIONS/GOVERNANCE_GAP_LOG.md`, `03_DECISIONS/GG_BURNDOWN.md`, the gap index.
- **Shared, own line each, rebase:** `scripts/box_tasks.py` (147.1, 147.3), `HYPOTHESIS_DOCTRINE.md` (own rows), `GOVERNANCE_GAP_LOG.md`
  (blocks append new gaps; 147.5 edits status lines; gg_id_uniqueness_check on every append). `quant/inference.py` is on Look 2's import
  chain: import it, never edit it.

**Wave 147 common rules:** the Wave 146 rules hold (COMMON_RULES_W146.md). Pre-registration before any scored row. Kelly 0. Never
"no edge". D1. Switch lines ship OFF. **Nothing changes what H-EXEC-4 Look 2 reads before 12-08 10:00Z** (exec_fills.py, look_1_run.py,
exec_fills_export.py, fill_join.py, scripts/arm_orders_read.py, quant/inference.py, _fence.py, demo_fill_forward_report.py,
demo_fill_markout_collector.py). No peeking at frozen forward tests (LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-EXEC-4,
the earned-leaf watch). Every new read streams, peak <= 60 MB measured. **Push your branch and open the PR within your first 30 minutes
and after every step.** Your handoff can't be written until your commits are on origin/main (W146.4).

### W147.1 — CONNECTOR: THE 12 NBA PROP CELLS, LAYERS 3-5 (B-148)

```
W147.1 - DEPTH D6 NBA, RULE-25 CONNECTOR - BOX d6_read 12-05 07:46Z: NBA per_layer [13,12,12,9,5,9,5]; props_credit [] ON 1,252 PROP ORDER
ROWS (W143.1 ALREADY CREDITS PROPS LAYERS 2 AND 7, coverage.py ~159-163, ~272-277, BUT NO PROP ROW CARRIES price_yes: ALL SKIPS).
LAYERS 3-5 FOR PROPS ARE NOT READ AT ALL: d6_layers LOADS ONLY leaf_map.json, NOT leaf_maps/nba_props_v2.json (10 ARMED, TESTED LEAVES), AND
LAYER 3 READS ONLY row.router.split_*, NOT router_candidates.nba_props.prop_split_kept. WIRE THOSE - MODEL: Sonnet
PURPOSE: DEPTH (D6 NBA props). The props map's tested splits (pace@total, rest@player, minutes_trend@player, zone_defence@player) are the
connector: assets already in the tree, uncredited.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read coverage.py (d6_layers ~143-184, ~257-277), d6_read.py (~96-97, props
   credit), props_arm_orders.py (eligibility ~52-110, the nba_props candidate fields it reads ~172-179), leaf_maps/nba_props_v2.json,
   the props PREREGs, pam_splits.py (~50-51: pam_player_x_opp@player covers PTS / REB / AST, not threes), D6 / D8 / D10 in DECISION_LOG.
1. Explain props_credit [] on 1,252 rows: skip reasons counted (switch OFF? eligibility?), and why NBA layer 1 reads 13, not 24.
2. Layers 4 and 5 for props from nba_props_v2.json (armed, non-thin leaves; held-out net per leaf, theoretical, labelled); layer 3 from
   router_candidates.nba_props.prop_split_kept. A layer with no evidence stays uncredited, with the reason. Threes have no PAM split: say so.
3. Optional connector field: pam_player_x_opp@player logged on prop rows in a separate, logged-only field behind its existing key. The
   nba_props candidate block (arm, prop_split_applied, prop_split_kept, leaf_id) is byte-identical with the key ON and OFF (fixture proof):
   it is the live props demo order path's eligibility. No S7 on props (it is a game-level split; a new props split needs its own PREREG).
4. D6 wired cannot move from this block alone (layer 6 is 147.4's); report per-layer counts before / after as the measure. Tests; merge on
   green; deploy_truth_read; run d6_read. Handoff: per-layer counts, what you did NOT verify.
END OF BLOCK W147.1
```

### W147.2 — EVERY CANDIDATE MAP LOGS ITS OWN ARM (GG-2057)

```
W147.2 - PROOF - shadow_route.candidate_fields CALLS router.route, WHICH LETS THE LIVE filter_splits.json KEPT SPLITS (router.py ~178-185)
REPLACE A LEAF'S ARM VIA LeafMap.decide(arm_override=...). CANDIDATE MAPS LOG THE POST-OVERRIDE ARM: 93 OF 1,052 LEAF-MAP-V2-FWD ROWS LOGGED
RIDE / MOMENTUM FROM AN ALL-NO_BET MAP (GG-2057). FIX THE LOGGING, NOT THE ROUTING - MODEL: Sonnet
PURPOSE: PROOF. A challenger's forward evidence must be its own arm, or every challenger look is contaminated.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2057, shadow_route.py (CANDIDATES ~129, candidate_fields, ~317),
   router.py (route, arm_pre_split ~181-205), leaf_map.py (decide, arm_override), filter_splits.json, the W146.2 handoff, each candidate's
   PREREG, props_arm_orders.py (~172, ~89-110: it reads nba_props.arm to place demo orders).
1. `map_arm`, defined per candidate from its PREREG: for router_v2, nhl_v2, mlb_2027, challenger_w141, the map's arm with no override; for
   nba_depth and nba_props, the arm with only the filter_splits.json override stripped (their own depth / prop override is their arm). The
   router exposes the arm after filter, depth and prop overrides separately (logging only). v1's live routing and every order unchanged
   (byte-identical order fields on a replay); old rows untouched, readers handle both.
2. Readers fixed to read map_arm (else the frozen artifact by leaf id): candidate_arms_read.py, evidence/weekly.py,
   quant/leaf_map_v2_forward.py, web_dashboard.py, nhl_depth_recount.py. props_arm_orders.py is NOT changed: it stays on the post-split arm,
   named in the GG-072 consumer list as an order-path reader.
3. Contaminated rows per candidate since each freeze, and for each candidate PREREG what its scorer should exclude (no frozen PREREG
   edited; the window logs any deviation in DECISION_LOG).
4. Tests; merge on green; deploy_truth_read. Handoff: rows affected per candidate, readers fixed, what you did NOT verify.
END OF BLOCK W147.2
```

### W147.3 — A CLOSING PRICE FROM THE ARCHIVE: DESCRIPTIVE CLV PER LEAF, AND RESEARCH THROUGHPUT (B-190, B-191, GG-2058)

```
W147.3 - PROOF / DESK FUNCTIONS - THE EARNED LEAF'S PRE-REGISTERED CLV (PREREG_DECAY_WATCH_W146_1.md ~31: close = THE TICKER'S LAST SHADOW
ROW) IS NOT MEASURABLE: EVERY LEAF ROW IS ITS TICKER'S LAST ROW (GG-2058). THE PRICE ARCHIVE (exp_output/PRICE_ARCHIVE, ~100 MB A DAY, gz
AFTER 14 DAYS) MAY HOLD LATER MIDS. BUILD AN ARCHIVE CLOSE AS A SEPARATE, DESCRIPTIVE MEASURE, AND THROUGHPUT AS A STANDING ONE - MODEL: Sonnet
PURPOSE: PROOF. A descriptive read on whether entry prices beat the close (H-MEAS-1 licensed CLV as a P&L stand-in in only 1 of 50 cells,
so it is never a verdict here), and the real limit on proof, measured.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2058, quant/earned_leaf.py and its PREREG (frozen: do not edit),
   scripts/archive_market_prices.py (~100-145: run_ts, bid / ask, yes_mid, close_time; no game start), deploy/cron.conf (~465-492: NFL capture
   windows), disk_retention.py (~65-66), H-MEAS-1, the PROOF_CALENDAR, distance_to_optimum.py.
1. Coverage first, on the box: of the earned leaf's 116 rows, how many have an archive mid strictly after the row and before kickoff
   (kickoff = the row's ts + horizon_hours_to_start). If low, stop and report.
2. quant/closing_line.py: the last archive mid per ticker before start, streamed line by line with a ticker-set prefilter (only the last mid
   per ticker kept), .gz read as a stream, never decompressed to disk (disk 74%). CLV_archive = close minus entry, on the arm's side; a
   separate labelled measure beside the pre-registered one, which stays "not measurable". An amendment of the frozen CLV is Earl's call: a
   Needs-your-decision line if you think it should change.
3. Throughput: judged tests per week per sport and each test's next look date, as a new row in the distance table. The window logs the
   definition change (CLAUDE.md pillar table, DECISION_LOG).
4. A read-only box task (peak <= 60 MB measured, results to a file). Tests; merge on green; deploy_truth_read; run it. Handoff: coverage,
   the earned leaf's archive CLV, the throughput row, what you did NOT verify.
END OF BLOCK W147.3
```

### W147.4 — LAYER 6 FOR PROPS: size_for LOGGED ON PROP ORDER ROWS (B-193)

```
W147.4 - DEPTH D6 NBA - D6 LAYER 6 (RISK / SIZING) CREDITS A CELL WHEN ITS ORDER ROWS CARRY THE size_for RECORD (coverage.py ~143-149); GAME
ARM ORDERS DO (arm_orders.py via c4_risk_engine.arm_sizing.size_for, W113.1); PROP ORDER ROWS (props_arm_orders.py) DO NOT. LOG IT, SIZING
UNCHANGED (FLAT DEMO STAKE, KELLY 0), SO WITH 147.1 THE 12 PROP CELLS CAN REACH WIRED - MODEL: Sonnet
PURPOSE: DEPTH (D6 wired, NBA props).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read coverage.py (~143-149, layer 6), arm_orders.py (how size_for is called
   and recorded), arm_sizing.py (size_for, the same-game cluster cap, BASE_CAPS ~50-63), props_arm_orders.py, the props PREREGs, CLAUDE.md Q1
   (a demo cap cites its own derivation).
1. props_arm_orders.py calls size_for for every prop order it places and records its result on the row exactly as arm_orders.py does; the
   placed stake stays the flat demo stake (size_for already returns it with Kelly 0): orders byte-identical in size, side, price and count on
   a replay (proof). Skips keep their reasons.
2. If size_for's same-game cluster cap would cut a prop stake today, report how often on a replay, and ship that cut behind a switch OFF
   (a demo cap change is the operator's), never live.
3. Tests; merge on green; deploy_truth_read; run d6_read after 147.1 merges (or note it for the window). Handoff: rows carrying size_for,
   layer 6 counts, D6 wired before / after, what you did NOT verify.
END OF BLOCK W147.4
```

### W147.5 — GAP BURN, DIRECTED: 177 → 120 (TOWARD UNDER 100)

```
W147.5 - PLUMBING - 177 OPEN GAPS (03_DECISIONS/GOVERNANCE_GAP_LOG.md); THE OPERATOR WANTS UNDER 100 (12-05 00:23 PT). THE STANDING BURNER
CLOSED ~40 LAST SESSION FROM THE WINDOW'S PRE-BUCKETED PLAN (03_DECISIONS/GG_BURN_PLAN_2026-12-05.md). CLOSE AT LEAST 57 MORE, WITH
EVIDENCE - MODEL: Sonnet
PURPOSE: PLUMBING (the one slot): a governance log small enough to read.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read .claude/commands/gap-agent.md (never-list and classes bind; its pace
   does not), GG_BURN_PLAN_2026-12-05.md and GG_BURNDOWN.md (what was already worked: skip it), backlog B-187, COMMON_RULES_W146.md and this
   wave's file owners (a gap whose fix is in a file a 147 block owns is class W: skip it; GG-2057 and GG-2058 are class W).
1. Rebucket what is still OPEN with the plan's buckets (a hint, never a verdict). Work in batches of 20 per commit: for each gap check
   its named files / PRs / box evidence at origin/main by script, decide A / B / D / C / L / O, one evidence line under its Status.
   MLB 2026 defects in code that runs again in 2027 -> B by reference to B-187 (add the GG id to its list).
2. Pace: a batch about every 30 minutes; a gap needing more than 5 minutes is "deferred: <why>". Do not stop before -57 unless the
   list is worked out.
3. Every commit: git pull --rebase before the push; gg_id_uniqueness_check; header / status parity; generate_gap_arm_index.py;
   GG_BURNDOWN.md batch totals.
4. Handoff: OPEN before -> after, closed by class, operator lines (one batch for Earl), the Large list, the deferred list.
END OF BLOCK W147.5
```

---

## Needs your decision
> **W149 (12-06 13:40 PT), before 12-08, one line (replaces two lines that disagreed):** when the NFL withholding lifts after Look 2, lift it for **the earned leaf only** (taker orders, flat demo stake, Kelly 0), or for every NFL per-leaf leaf as D3 read 12-03? The other NFL per-leaf leaves are closed hypotheses; resting orders there are adversely selected and only add noise. Window recommends: **leaf only**. (My 12-05 line said "all"; that contradicted the W146.1 draft. This line is the one.) Say leaf only / all.
> **W149 (12-06), the earned leaf's taker orders and H-EXEC-4:** from Look 3 (12-15) they are book ARM_ORDERS, so they enter H-EXEC-4's judged population unless its PREREG excludes them (only the placement A/B reader drops them today). Window recommends: exclude them, as a dated amendment (they test a different placement). Say yes / no.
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

