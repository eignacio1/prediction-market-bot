# Active queue — the only prompt file to read

> **SW-10 · Wave 148 (12-05 14:30 PT): five Sonnet blocks, 148.1-148.5, all independent. Wave 147 in flight (147.2, 147.3 merged; 147.1, 147.4, 147.5 open). Memory gate not green (evening NBA/NHL stack), nothing switched. Muse dark to 12-07.**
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

## ▶ NOW — WAVE 148 · SW-10 · five Sonnet blocks, 148.1-148.5 (operator 12-05 14:14 PT: "set up the next wave. 5 again")

**State at draft (12-05 14:20 PT, origin/main 6e4e39e):** Wave 147 is in flight: 147.2 (map_arm, #736) and 147.3 (archive CLV +
THRU, #734) merged; 147.1 (#735), 147.4 (#733), 147.5 (#737) open. W146.6 addendum closed (worktrees 158 -> 109). Saturday memory gate
NOT green (12-05: under 250 MB at 06Z and 17Z-21Z, low 102 MB at 18:23Z); nothing switched. Earned leaf archive CLV (147.3, descriptive,
36 games): **-0.53c at the ask, +0.01c at the mid** - the price does not drift toward the position before kickoff; the +7.5c is settlement.
D6 box 12-05 07:46Z: NBA 5/28, NFL 2/32, NHL 7/21. B1H 63 / 129: the 4 NFL T4NFL-ARITH cells write no rows (FLOW are identity copies)
in NFL season (ESPN 403s the box, GG-2037); the API-Sports path built in
W142.6 feeds only the 4 T5 cells, and those are not switched on.

**Purpose and measure per block:** 148.1 EXECUTION (E1 on the earned leaf, from 12-08) · 148.2 PLUMBING (evening MemAvailable minima;
the wave's one plumbing block) · 148.3 DEPTH (D1 NFL, D5(b) NFL; the wave's rule-25 connector) · 148.4 PROOF (P3: what the earned
leaf's +7.5c rests on, descriptive) · 148.5 BREADTH (B1H: NFL in-play T5 +4 ready to flip; T4NFL causes; 3 unmapped families).

**Audit (independent, 12-05 14:45 PT): SEND WITH FIXES, 7 must-fix applied (148.1 exclusion in ab_read before the no-T_switch return, size and lifetime per PREREG, call after the D3 withholding; 148.2 NHL staked runner writes Look 2 orders, cron moves need an install; 148.5 rescoped: API-Sports feeds T5 only; 148.4 placebos before the frozen tests' forward starts; rebase on #737).**
**Pushback (window):** a fifth block could have been another gap burn; 147.5 is still running, and two burners on one log collide.
B-195 (148.1) is built now so the 12-08 trigger can flip it; it is the order path for your D12 approval and goes nowhere before Look 2.
**Surface:** 0 new crons or services. 148.1 and 148.3 add switch lines that ship OFF; 148.5 adds no component (the in-play runner is
installed; its source and timer lines stay commented). **Dependencies:** none between blocks. 148.3 rebases on #735 (147.1) if it touches
`coverage.py` or `d6_read.py`; 148.5 and 148.3 both touch `scripts/distance_to_optimum.py` (own lines, rebase).

**File ownership:**
- **148.1:** new `decision_trees/earned_leaf_taker.py`; `decision_trees/arm_orders.py` (one guarded call in `act`, nothing else);
  `c5_execution/placement/ab_read.py` (the exclusion only; outside Look 2's import closure);
  `deploy/demo_fill.env` (one commented line); new `12_EXPLORATORY/earned_leaf/TAKER_W148_1.md`. **Not** `quant/earned_leaf.py`, its PREREGs,
  `placement_branch.py`, the rest of `c5_execution/placement/` (join.py is in Look 2's closure), `arm_sizing.py`, `risk.py`.
- **148.2:** the three named runners' read paths (`nba_engine/live_v2` and what it loads, the NHL staked runner, the pass-yards
  snapshot script); `deploy/cron.passyds_prekickoff`, `RUNTIME_REGISTRY.toml` and an `_install` task only if its minute moves. **Not** `demo_cancel_sweeper` or anything
  in the Look 2 list below.
- **148.3:** `nfl_engine/` v3 meta export, `scripts/distance_to_optimum_d1_manifest.json`, new `12_EXPLORATORY/nfl_v3_splits/`, new PREREG,
  `decision_trees/logging_switches.py` (WAVE148_KEYS) and its pin test. **Not** `board_v3.py` pricing, `nfl_v3_challenger.py` row fields.
- **148.4:** new `scripts/earned_leaf_stress_read.py`, new `12_EXPLORATORY/earned_leaf/STRESS_W148_4.md`. Read-only. **Not**
  `quant/earned_leaf.py`, `quant/closing_line.py`, any PREREG, `LOOKS.json`.
- **148.5:** `scripts/run_nfl_inplay_shadow.py`, `nfl_apisports.py`, `deploy/cron.nfl_inplay` (commented lines only), new
  `12_EXPLORATORY/nfl_inplay_t5/`, `scripts/distance_to_optimum.py` (B1H map only), `pregame_shadow/silent_arms.py` (map entries only,
  after #737). **Not** the EXP-NFLINPLAY-001 PREREG or the ARITH pricer.
- **Shared, own line each, rebase:** `scripts/box_tasks.py`, `HYPOTHESIS_DOCTRINE.md` (own rows), `GOVERNANCE_GAP_LOG.md` (append only;
  147.5 edits status lines; `gg_id_uniqueness_check` on every append), `deploy/demo_fill.env`.

**Wave 148 common rules:** the Wave 146 rules hold (`COMMON_RULES_W146.md`). Pre-registration before any scored row. Kelly 0. Never
"no edge". D1 (a site that blocks the box is replaced, never routed around). Switch lines ship OFF. **Nothing changes what H-EXEC-4 Look 2
reads before 12-08 10:00Z** (exec_fills.py, look_1_run.py, exec_fills_export.py, fill_join.py, scripts/arm_orders_read.py,
quant/inference.py, _fence.py, demo_fill_forward_report.py, demo_fill_markout_collector.py, and anything they import: check with
`python3 -c` on each before you merge). No peeking at frozen forward tests (LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-EXEC-4,
the earned-leaf watch): descriptive reads say so in their first line. Every new read streams, peak <= 60 MB measured. The box is
memory-red in the evening: no block switches anything on. **Push your branch and open the PR within your first 30 minutes and after
every step.** Your handoff can't be written until your commits are on origin/main (W146.4).

### W148.1 — THE EARNED LEAF'S DEMO ORDERS: A TAKER VARIANT, BUILT OFF (B-195, SW-10 D12)

```
W148.1 - EXECUTION E1 - SW-10 D12 (OPERATOR 12-05 10:07 PT: "also yes put the demo orders on the leaf"): THE ONLY EARNED LEAF,
L|NFL|NFL_SPREAD|T3|4|down (RIDE +0.0750 [+0.0448, +0.1041], 39 GAMES, A TAKER PAPER NUMBER), GETS DEMO ORDERS THAT CROSS TO THE FAR
TOUCH AT ORDER TIME. BUILT BEHIND A SWITCH, OFF; THE WINDOW TURNS IT ON WITH D3'S LIFT AFTER H-EXEC-4 LOOK 2 (12-08 10:00Z) - MODEL: Sonnet
PURPOSE: EXECUTION (E1/E2 on the earned leaf). Resting orders are adversely selected (93% never fill); the leaf's number is a taker number,
so its orders must be taker orders or the forward test measures the wrong thing.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read SW-10 D12 and D3 in DECISION_LOG, the accepted
   12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md (placement B), quant/earned_leaf.py (leaf id, capacity), arm_orders.py
   (act ~221, is_nfl_per_leaf ~207, the W144.3 A/B hook ~311), placement_branch.py (~32-35, ~100: the A/B population rule), the W147.3
   handoff (archive CLV: -0.53c at the ask, +0.01c at the mid, 36 games).
1. New earned_leaf_taker.py: given an arm-order row on the earned leaf only, price = the side's best ask at order time (the far touch);
   size = arm_orders.size_for exactly as today (PREREG:21 "No new size"; no cap invented); lifetime = placement_v2.LIFETIME_S (20 s, the
   derived crossed-order lifetime), stated in TAKER_W148_1.md as a build parameter the PREREG is silent on, flagged for Earl in the
   handoff. Every other row: untouched. Switch PM_EARNED_LEAF_TAKER (OFF), an ORDER switch: never in LOGGING_KEYS (test_w142_2 ~308);
   a commented line in deploy/demo_fill.env.
2. One guarded call in arm_orders.act, placed AFTER the is_nfl_per_leaf withholding return (~259), so D3 still governs it. In code the
   taker refuses before 2026-12-08T10:00Z even when switched ON (the D11 retire-task pattern).
3. Exclusion. ab_read.look_3_cut (~119-139) drops orders only by T_switch or ab_arm and returns everything early when T_switch is None
   (~125), so a tag alone would put taker orders into H-EXEC-4 Look 3+ and read_ab's RIDE invariance. Add
   c5_execution/placement/ab_read.py to your files (outside Look 2's import closure; nothing else in placement/): drop
   placement == "earned_leaf_taker" BEFORE the early return, and in read_ab. Test: taker orders dropped with T_switch None and set; every
   other order's output byte-identical.
4. Each order row carries closing_line's key names (closing_line.py ~119-141): market_ticker, ts_utc, mid, yes_bid, yes_ask,
   start_time_utc, plus the far touch paid. closing_line scores the row's ask, not the fill: say what CLV-at-fill needs (the fill price
   joined in) and build the join only if it is small; else a GG.
5. With the switch OFF: every order field byte-identical on a replay of a day of arm-order rows (fixture proof). Taker orders still pass
   book_caps / cap_reason / cash_skip_reason: report skip counts by reason (GG-1935). join.py ~247 hard-codes cancel_rule "cancel_60s"
   for every arm order (taker orders would be mislabelled): join.py is in Look 2's closure, so register a GG, do not fix it.
6. Look 2 import check (common rules). Tests; merge on green; deploy_truth_read. Handoff: the switch line, the exclusion proof, the
   replay proof, what you did NOT verify (no live order is placed here).
END OF BLOCK W148.1
```

### W148.2 — PLUMBING: THE EVENING MEMORY STACK (B-149)

```
W148.2 - PLUMBING - BOX mem_sample_read 12-05 21:32Z (04_EXECUTION/BOX_TASKS/results/20261205T213216Z_mem_sample_read.md): HOURLY
MemAvailable MINIMA UNDER THE 250 MB FLOOR AT 17Z 172, 18Z 102, 19Z 148, 20Z 186, 21Z 220. TOP PROCESSES IN THE DIPS:
nba_engine.live_v2 187-209 MB (cron.conf:663, EVERY 10 MIN 16-23Z, 0-4Z), run_nhl_shadow_staked 174-290 MB (cron.conf:521-525),
passyds_prekickoff_snapshot.py 160 MB, demo_cancel_sweeper 107-142 MB. THE EVENING NBA/NHL STACK KEEPS EVERY SPLIT KEY OFF - MODEL: Sonnet
PURPOSE: PLUMBING (B-149, the wave's one plumbing block). Measure: hourly minima 16Z-23Z >= 250 MB with 0 OOM kills on the first two
slate evenings after deploy (mem_sample_read + box_memory_read).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read B-149's history (ROLLING_BACKLOG.json), the W138.5 / W139.3 / W144.5
   handoffs (what was already cut), the mem_sample_read above, cron.conf 521-525 and 658-672.
1. Per process, the cause of its peak, measured (tracemalloc or RSS at checkpoints on a box-sized fixture): whole-file loads, a frame
   built from a full ledger, a library imported at module scope. Number per process, before.
2. Fix the cause in nba_engine.live_v2 (and what it loads), run_nhl_shadow_staked, passyds_prekickoff_snapshot: stream, slice by date,
   or load the one column it uses. Outputs byte-identical on a fixture replay for each (the rows are shadow evidence).
   run_nhl_shadow_staked feeds arm_orders.act (make_on_row, ~14) and so WRITES H-EXEC-4's population: before 12-08 10:00Z no cron change
   to any nhl_staked line, and its replay covers the rows passed to on_row as well as the shadow rows; if you cannot prove that, hold its
   merge until after Look 2.
3. Overlap: passyds (deploy/cron.passyds_prekickoff, :02/:22/:42) starts in the same minutes as NBA live / live_v2 (cron.conf:663). If a
   minute moves, it is passyds's (not an order writer). A changed cron line reaches the box only through an allowlisted `<name>_install`
   box task (box_tasks.py pattern) plus a Needs-your-decision line: nothing reaches the crontab without Earl's yes by name. Registry entry
   in the same PR.
4. demo_cancel_sweeper is NOT touched before 12-08 10:00Z (it sets how long orders rest, i.e. Look 2's population). Register its fix
   as a GG with the measured peak; the window files it after Look 2.
5. Look 2 import check. Tests; merge on green; deploy_truth_read. File mem_sample_read for the next two evenings (24h apart) as box tasks;
   the box measure closes after your session. Handoff measure: fixture peaks before / after, box minima pending; what you did NOT verify.
END OF BLOCK W148.2
```

### W148.3 — CONNECTOR: NFL v3'S WEATHER AND MATCHUP, CREDITED AND PRE-REGISTERED AS TREE SPLITS

```
W148.3 - DEPTH D1 / D5(b) NFL, RULE-25 CONNECTOR - NFL ENGINE v3 IS ON (SW-10 D9) AND PRICES EVERY NFL GAME MARKET CONDITIONED ON
FORECAST WEATHER (Open-Meteo) AND MATCHUP CROSSES (MatchupBook), LOGGING p_yes, p_yes_v3_neutral AND p_yes_board_v2 ON EVERY ROW
(nfl_v3_challenger.py header). THE DISTANCE TABLE STILL SAYS D1 nfl_pregame_v1: team, BECAUSE scripts/distance_to_optimum_d1_manifest.json
LISTS ONLY v1 AND THE QB CHALLENGER (~108-119). THE ASSET IS IN THE TREE'S INPUTS, UNCREDITED AND NOT A SPLIT - MODEL: Sonnet
PURPOSE: DEPTH (D1 NFL factor classes; D5(b) NFL: classes applied as a tested split). NFL is the template sport.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read nfl_v3_challenger.py, board_v3.py, matchup_book_v3.py, EXP-NFLD1-001
   (its PREREG and section 8), the D1 manifest, distance_to_optimum.py D1/D2 (~279-335), SEATS/nfl.toml, filters.py (NFL splits that
   exist), D6 / D8 / D10 in DECISION_LOG, the NFL leaf-map PREREGs.
1. Credit: a v3 meta artifact (features and factor classes v3 conditions on, from the code, not a list typed by hand) and a manifest entry
   for it. D1 NFL before / after, from the script.
2. Connector: p_yes_v3_neutral zeroes weather AND matchup together (nfl_v3_challenger.py ~5), so prices give only the combined shift
   (p_yes - p_yes_v3_neutral). Per-class splits come from the input fields on the row: row["weather"] (wind, temp, roof, lead_h) and
   row["matchup"] (the crosses). v3 runs at T1 only (~309): scope the PREREG to T1 leaves, or define a point-in-time carry-forward of the
   latest T1 value with its age for T2-T4. The forward population starts at the PREREG commit; thresholds are NOT set from v3 rows
   already logged (v3 on since D9, 12-04). If a memory gate switches v3 off, the connector has no inputs: say so. Pre-register the
   splits (EXP id, judged n derived from variance, per leaf, net per arm after costs, held out, banded per D10) BEFORE any row. Logged-only
   field on the NFL router row behind a new key in WAVE148_KEYS (OFF; memory-gated); pin test updated. Routing and orders unchanged
   (byte-identical with the key ON and OFF, fixture proof).
3. Report what D5(b) NFL needs to count "applied": the judged n and the earliest date the NFL slate reaches it (PROOF_CALENDAR line).
4. Look 2 import check. If #735 (147.1) has not merged and you need coverage.py or d6_read.py, rebase after it. Tests; merge on green;
   deploy_truth_read; distance_read. Handoff: D1 NFL before / after, the PREREG id, the date, what you did NOT verify.
END OF BLOCK W148.3
```

### W148.4 — WHAT THE EARNED LEAF'S +7.5c RESTS ON (DESCRIPTIVE)

```
W148.4 - PROOF P3 - DESCRIPTIVE ONLY, NO NEW SCORED TEST: THE ONLY EARNED LEAF (L|NFL|NFL_SPREAD|T3|4|down, RIDE +0.0750, 39 GAMES, 116
ROWS) SHOWS NO CLOSING-LINE DRIFT (147.3: -0.53c AT THE ASK, +0.01c AT THE MID, 36 GAMES). SO THE RETURN IS SETTLEMENT: "THE FAVOURITE
FIRMED" PRICES FAVOURITES BELOW THEIR WIN RATE. BEFORE DEMO MONEY RIDES IT (D12) AND BEFORE THE STEP-BACK, SAY HOW CONCENTRATED IT IS - MODEL: Sonnet
PURPOSE: PROOF (P3: the leaf's next look and what it rests on). Not a new verdict: the frozen look stands as read.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the LEAF-MAP-FWD PREREG and first look, quant/earned_leaf.py,
   the W146.1 and W147.3 handoffs, 12_EXPLORATORY/earned_leaf/, the 29-looks deviation in DECISION_LOG.
1. New scripts/earned_leaf_stress_read.py (box task, streams, <= 60 MB, run outside 16Z-04Z) on the look's own 116 rows / 39 games
   (only rows with start < earned_leaf.LOOK_CUT, 2026-12-05T08:50Z; never a decay-watch row), game-clustered:
   leave-one-week-out and leave-one-team-out (the min and which one), by favourite price bin (80-85, 85-90, 90+), by home / away favourite,
   by size of the move, the top 5 games' share of the total. Each with its game count.
2. Placebos with the same rule (favoured side >= 80c, YES mid fell >= 0.5c) on rows the look did not use: NFL_SPREAD T2 and T4 horizons,
   NFL_GAME_TOTAL and NFL_TEAM_TOTAL T3, NBA and NHL spreads T3. Placebo rows: games with start_time_utc < 2026-12-04T15:05:40Z only
   (LEAF-MAP-V2-FWD's forward start; LEAF-KEY-FAV-FWD starts later, 12-05 16:42Z), excluding any LEAF-MAP-FWD leaf without a recorded
   look in LOOKS.json; or the pre-2026-11-12T00:25Z look-back corpus. A placebo near +7.5c says the mechanism is broad; near 0 says it is
   this leaf. Labelled descriptive, no p-values read as verdicts.
3. The 11-12 to 12-05 favoured-side tally left undone by 146.6 (counts only).
4. Write STRESS_W148_4.md: first line "DESCRIPTIVE - not a test". No PREREG, LOOKS.json or frozen file edited. Tests on fixtures; merge on
   green; run the box task. Handoff: the table, the one sentence you would tell Earl, what you did NOT verify.
END OF BLOCK W148.4
```

### W148.5 — BREADTH: NFL IN-PLAY T5 READY FOR SUNDAY'S FLIP; WHY T4NFL IS SILENT; THREE FAMILIES B1H CANNOT SEE

```
W148.5 - BREADTH B1H - BOX distance_read 12-05 17:13Z: B1H 63 WRITING / 129. NFL IN-PLAY T4NFL-ARITH x4 WRITE NO ROWS IN SEASON (ESPN
SCOREBOARD AND PLAYS 403 THE BOX SINCE 12-04 01:15Z, GG-2037; nfl_inplay LOGS BLIND); T4NFL-FLOW x4 ARE IDENTITY COPIES, NEVER COUNTED
(distance_to_optimum.py ~128, ~257). W142.6 BUILT PM_NFL_INPLAY_SOURCE=apisports (run_nfl_inplay_shadow.py ~55), BUT IT WRITES THE T5
(LAST QUARTER) CELLS ONLY (~15, ~512 bands=(T5_BAND,)), EXP-NFLINPLAY-002, market_type_registry.py ~1118-1124; NO PRICE UNTIL
PM_NFL_INPLAY_TIMER IS SET (nfl_apisports.py ~45). UNMAPPED B1H FAMILIES: NBA_SAME_GAME_COMBO, NFL_PLAYER_PASS_YDS,
MLB_PLAYER_PROP_HITS (~136-139) - MODEL: Sonnet
PURPOSE: BREADTH (B1H). +4 NFL T5 cells writing from the 12-06 / 12-07 slates if the window can flip; honest counts for the rest.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2037, the W140.1 / W142.6 handoffs, RUNTIME_REGISTRY ~1653-1665,
   run_nfl_inplay_shadow.py, nfl_apisports.py, EXP-NFLINPLAY-001 and -002 PREREGs, DATA_SOURCES.toml ~78-87, budget.json,
   silent_arms.py, distance_to_optimum.py B1H (~125-140, ~253-257). Rebase on #737 (147.5) before touching silent_arms.py.
1. Per cell, the count and cause: ARITH x4 (BLIND scoreboard + ESPN summary / plays 403); FLOW x4 (identity copy, not counted); T5 x4
   (source OFF, timer unset). Count, not prose.
2. T5 ready to flip: API-Sports `live=all` cannot be replayed, so build a synthetic API-Sports-shaped scoreboard from nflverse
   play-by-play for last Sunday (11-29; MNF 11-30) and dry-run: rows per T5 cell, calls against budget.json (<= 56 of 100 on a 13-game
   Sunday, hard stop 90), peak RSS of a pass (the box is memory-red 17-21Z). State PM_NFL_INPLAY_TIMER's value and unit from the PREREG
   (its unit stays unverified until a live capture). Draft, commented, exactly the env / cron.nfl_inplay lines and the
   promote_cell_status line the window needs. If a fix is needed for T5 rows to appear, make it, OFF by default.
3. ARITH: build nothing. Write the decision Earl has to make: amend EXP-NFLINPLAY-001 so ARITH runs on the API-Sports scoreboard (a
   pre-registration change), with the call-budget arithmetic for a full-game cadence inside 100 calls / day alongside T5.
4. B1H map: from a box listing (box task, outside 16Z-04Z), each unmapped family's real ledger. The map is exactly
   `{prefix}{MARKET_TYPE}_{band}.jsonl` (~129): NBA combo is one file for all bands and pass yards are daily snapshots, so add a band
   filter / snapshot rule in code, not just map entries. MLB stays "out of season", not silent.
5. Look 2 import check. Tests; merge on green; deploy_truth_read; distance_read. Handoff: per-cell cause, dry-run rows / calls / RSS,
   the flip lines, B1H before / after, what you did NOT verify.
END OF BLOCK W148.5
```

---

## ⏳ IN FLIGHT — WAVE 147 · SW-10 · five Sonnet blocks, 147.1-147.5 (operator 12-05 09:49 PT: "146 is done ... Give me 5 for the next wave")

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
> **W148 (12-05 14:30 PT), before 12-08 (SW-10 D3 / D12 scope):** when NFL per-leaf withholding lifts after Look 2, lift it for every NFL per-leaf leaf as you decided 12-03 (resting demo orders, flat stake, Kelly 0: execution evidence), with the earned leaf alone on taker orders (148.1)? Or for the earned leaf only? Window recommends: all, as decided. Say all / leaf only.
> **W148 (12-05 14:30 PT), FYI not a decision:** the API-Sports in-play source feeds only the 4 NFL last-quarter (T5) cells. The window flips those itself once 148.5's dry run shows rows, calls under budget and a memory figure the box can carry. The 4 full-game ARITH cells need a pre-registration amendment to run on API-Sports; 148.5 writes that decision for you.
> **W148.5 (12-05), the 4 full-game ARITH cells on API-Sports (a new pre-registration):** API-Sports cannot give the registered 2-minute cadence (180 calls on a Sunday against a 90 hard cap). The most it carries is one call per 6 minutes (60 / 56 calls a day with T5 included), on score + quarter + clock only, drive term off: a different, coarser test with its own n clock, not the frozen EXP-NFLINPLAY-001. Nothing closes; 001 stays registered and BLIND until ESPN lets the box back. Window recommends yes, as a dated addendum with its own id. Arithmetic and the T5 flip lines: `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md`. Say yes / no.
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

