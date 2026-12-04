# Active queue — the only prompt file to read

> **SW-10 · Wave 144 (12-04 16:00 PT): five Sonnet blocks, 144.1-144.5, four pillar + one plumbing, all independent, all runnable now. Wave 143 closed: D6 by profit (14 wired, 1 on the lower bound), NBA combo T3 SHADOW, NHL T5 on the box. Window: NBA box source on API-NBA, pot-of-gold weekly installed. Disk gate (GG-2049) blocks the rest. Muse dark to 12-07.**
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

## ▶ NOW — WAVE 144 · SW-10 · five Sonnet blocks, 144.1-144.5 (operator 12-04 15:03 PT: "143 is finished. Give me 5 to send for the next wave")

**Pillar count (W81): four pillar (144.1 DEPTH connector, 144.2 PROOF, 144.3 EXECUTION, 144.4 BREADTH), one plumbing (144.5).**

**Wave 143 result (verified on GitHub and the box 12-04 15:08 PT; box HEAD 198645b = origin/main then):**
- 143.1 (#705): **D6 counts by profit. Box read: 14 of 129 cells wired** (NBA 5, NFL 2, NHL 7), each on a positive held-out point estimate
  over >= 10 games. **On the lower bound, 1 cell clears** (NHL moneyline T2, best lower bound +0.246). Your call below.
- 143.2 (#707): **NBA same-game combo T3 is SHADOW (B1 73 → 74).** T1 / T2 measured at +42.8 / +4.8 MB/day and not built (disk).
- 143.3: the NHL T5 slice (final 5 minutes of regulation) is on the box. The window flips the three cells when the first T5 row lands
  tonight (first puck 12-05 00:00Z): B3's last missing band.
- 143.4 (#710): NBA rotation / usage split S7 pre-registered, shipped OFF; `PM_NBA_BOX_SOURCE` reaches both box-score jobs.
- 143.5 (#709): disk measured by writer; closed thin-capture days compress (one-time ~1.6 GB); the settle log's repeated alarms cut.
  Rate 0.50 → ~0.33 %/day projected. The rest is the four NBA props ledgers (~81 MB/day) and the NBA shadow ledgers (~44 MB/day).
- **Window, 12-04 15:40 PT:** `PM_NBA_BOX_SOURCE=apisports` is ON (DECISION_LOG: the off-by-one on 4 of ~1,000 values accepted). NBA box
  scores and NBA finals had stopped with the ESPN block on 12-02; this restarts both, and with them NBA game-market settlement.
- **Window:** `evidence_weekly_install` filed with the pot-of-gold flag on (SW-10 D4); result in the close notes.
- **Box memory is not GREEN** (hours under 250 MB in the last 24 h: 12-03 23Z, 12-04 00Z, 18Z, 19Z, 23Z). Two of them were box-task reads
  (the 143 terminals' and the window's own d6_read, 202 MB) on top of the cron load. The split switches (S7, PAM, archive) wait.

**Pre-flight (WINDOW_RULES 26 + strategic audit 12-04 15:30 PT: "rework 144.5, re-scope 144.1", all ten must-fixes acted on).**
- The NBA settlement block was dropped: the switch above restarts settlement through the existing join. A Kalshi-result second source is
  backlog (B-177). Its slot goes to the rule-25 connector the draft lacked (144.1).
- 144.5 no longer touches the MLB logs (the queue's DO NOT: no rotating a VPS log; t4-mlb holds one open) or the shadow writers.
- 144.3 stays: the A/B is the instrument any placement change needs, built now so it can run right after Look 2.

**Why these blocks / what they move:**
- 144.1 (B-171): DEPTH D1 matchup / D5(b) NFL, connector (rule 25). Defensive coverage tendency x the offence's response (seat N20,
  interpreted, "not wired to a serving model") into the NFL game trees as a logged split, from the bot's own weekly Sharp capture.
  Your granularity bar: "what teams run the most cover 6 against 3 wide out sets".
- 144.2 (B-172): PROOF / evidence rate. About a quarter of the slate never reaches the router (GG-2031). Games per week dates every look.
- 144.3 (B-173): EXECUTION E1 / E3. Game-parity A/B and the rest lifetime, the two fixes the placement brief requires before any switch.
- 144.4 (B-174): BREADTH B1 / B4 + pot of gold. Multi-game NBA parlays logged as SHADOW in the combo shadow that already runs.
- 144.5 (B-175, GG-2049): PLUMBING. The props-ledger growth (closed files rotated and compressed offline), and box-task reads that wait
  for memory headroom. The gate on four approved installs, NFL combos and the depth switches.

**Pushback:** 144.2 and 144.3 ship OFF and move no measure until after Look 2 (12-08 10:00Z); 144.1's split logs nothing until memory
allows its switch. B-149 (memory readers) and B-141 (switch-ons) are not blocks this wave: 144.5 takes the read side of memory, and the
switch-ons are the window's as the box allows.
**Surface:** 0 new crons / services. **Dependencies: none** (the window pre-committed the three logging keys, so no block edits
`logging_switches.py`).

**File owners (no overlap):**
- **144.1:** new `decision_trees/filters/nfl_coverage.py`, `decision_trees/filter_supply.py` (the NFL adapter only), `filter_splits.json`
  (new NFL entries, `kept: false`), the NFL game-market runner's call into the loader, new `12_EXPLORATORY/nfl_coverage_split/`.
- **144.2:** `pregame_shadow/runner.py` (run_once slate selection), `scripts/run_nhl_shadow_staked.py` / `nhl_shadow_eval` (slate
  selection only), `scripts/arm_funnel_read.py`, new `12_EXPLORATORY/slate_coverage/`. Not `ledger.py`, not `arm_orders.py`.
- **144.3:** `decision_trees/placement_branch.py`, `decision_trees/arm_orders.py` (the `pb.is_on` block only), `12_EXPLORATORY/exec_placement/`.
- **144.4:** `scripts/nba_combo_shadow.py` (multi-game path, its own ledger and MODEL_ID), the three MULTIGAME_COMBO cells in
  `market_type_registry.py` (those lines only), new `12_EXPLORATORY/pot_of_gold/multigame/`.
- **144.5:** `src/prediction_market_bot/disk_retention.py` and its config, EXP-047 readers' open / glob calls, `remote_command` in
  `scripts/box_tasks.py`, `12_EXPLORATORY/box_disk/`. Not `ledger.py`, not `runner.py`, not any MLB log.
- **Shared, rebase and sum:** `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` (each block adds its own rows only) and the SHADOW pin in
  `tests/test_pregame_shadow_framework.py` (144.4 +1; the window's NHL T5 flip +3).

**Wave 144 common rules:** the Wave 143 rules hold. Read COMMON_RULES_W130 and these. Pre-registration before any scored row. Kelly 0.
Never "no edge". D1: no routing around a site's block. Switch lines ship OFF; the window turns them on. **Nothing changes what H-EXEC-4
Look 2 reads before 12-08 10:00Z** (it reads `logs/arm_orders/orders.jsonl` through fill_join). No step needs future time: anything that
does is "TO RUN" in the handoff (WINDOW_RULES 6). **Push your branch and open the PR within your first 30 minutes and after every step.**
Docs Guard green on your merge commit. Needs-your-decision lines go in handoffs.

### W144.1 — CONNECTOR: NFL COVERAGE TENDENCY INTO THE GAME TREES AS A LOGGED SPLIT (B-171)

```
W144.1 - DEPTH D1 (MATCHUP) / D5(b) NFL, RULE-25 CONNECTOR - SEAT N20 (DEFENSIVE MAN / ZONE TENDENCY x QB EPA RESPONSE, POINT-IN-TIME) IS
INTERPRETED BUT "NOT WIRED TO A SERVING MODEL", AND 2026 PARTICIPATION IS MISSING (GAP-1). THE BOT CAPTURES SHARP'S NFL TABLES ITSELF EVERY
TUESDAY / WEDNESDAY (scripts/source_capture_nfl.py). WIRE THE COVERAGE / PRESSURE CROSS INTO THE NFL GAME TREES AS A PRE-REGISTERED LOGGED
SPLIT, kept: false, BEHIND PM_NFL_COVERAGE_SPLITS (PRE-COMMITTED, OFF) - MODEL: Sonnet
PURPOSE: DEPTH. No live model conditions on the matchup class today (distance table D1). Operator's bar: "what teams run the most cover 6
against 3 wide out sets ... matched with volume and success rate".

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read SEATS/nfl.toml (N7, N20, protection / pressure), NFL_ENGINE/
   INDEX_ENTRY_COVERAGE_PRESSURE.md, source_capture_nfl.py and its capture store, filters/nfl_splits.py, filter_supply.py's NFL adapter,
   filter_splits.json, DOCTRINE §1, ASSET_REGISTRY entries for the coverage group, DATA_SOURCES.toml sharp_football.
1. Measure first: which 2026 defences and weeks the captures hold, with capture time. If they carry no coverage / pressure table usable per
   team, stop and report what they hold.
2. PREREG (population forward from its commit; leaves; arms scored per leaf on held-out net after costs; judged n; modal outcome) and a
   HYPOTHESIS_DOCTRINE row, before any row.
3. The split: as-of (capture known_utc <= row time, else PITViolation) defence tendency x offence response, shrunk, a few leaves. Logged
   on NFL game-market rows when the key is on; cannot change an arm; rows byte-identical with it off (fixture proof). Memory delta
   measured on a real slate (<= 10 MB).
4. Look-back (descriptive, not a verdict): per-leaf net per arm on 2026 rows where captures existed. Tests; merge on green;
   deploy_truth_read. Handoff: leaves, PREREG, the switch line, D1 / D5(b) change, what you did NOT verify.
END OF BLOCK W144.1
```

### W144.2 — THE QUARTER OF THE SLATE THE ROUTER NEVER SEES (GG-2031, B-172)

```
W144.2 - PROOF / EVIDENCE RATE - THE PRICE ARCHIVE HELD 202 NBA, 198 NHL AND 58 NFL GAMES PER FAMILY SINCE 11-06; THE ARM-ORDER LOG HELD
154-156, 159 AND 44 (GG-2031, READ 12-03). FIND WHY, COUNTED; IF THE LARGEST CAUSES ARE STILL LIVE, FIX THEM BEHIND PM_SLATE_COVERAGE
(PRE-COMMITTED, OFF) - MODEL: Sonnet
PURPOSE: PROOF. Games per week is what dates every look and the first earned arm (PROOF_CALENDAR).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2031, GG-2033, GG-2014, 12_EXPLORATORY/evidence_rate/FUNNEL.md,
   arm_funnel_read.py, pregame_shadow/runner.py run_once (no_kickoff, outside_band_windows, no_book skips), bands.py's band windows,
   run_nhl_shadow_staked / nhl_shadow_eval, logs/t3_skips.jsonl, H-EXEC-4's and LEAF-MAP-FWD's PREREGs.
1. List every archive game with no shadow row, per sport and family, by date, hours to start at each run and cause. Candidate causes:
   the ESPN 403 no_kickoff gap (12-02 to 12-04 ~01:40Z), OOM kills (11-26 to 11-29), flock SKIP_LOCKED runs, no_book, band-window gaps
   (12-48 h, 4-8 h, 0.25-1 h). Counts sum to the gap; "unknown" is a named bucket.
2. Stop rule: if the largest causes are past and already fixed, report the table and the live residual, and stop.
3. Else fix the live causes behind PM_SLATE_COVERAGE; off = rows byte-identical. A PREREG addendum for LEAF-MAP-FWD / router v2's
   population before any switch-on (new games change it). Replay on a real past day: games reaching the router before / after, rows /
   day, MB / day, peak memory change.
4. The evidence-rate change: games / week per arm x family and the PROOF_CALENDAR dates it moves. Tests; merge on green;
   deploy_truth_read. Handoff: the cause table, what changed, the switch, what you did NOT verify.
END OF BLOCK W144.2
```

### W144.3 — PLACEMENT A/B: GAME PARITY AND THE REST LIFETIME (B-173)

```
W144.3 - EXECUTION E1 / E3 - THE PLACEMENT BRIEF (12_EXPLORATORY/placement_decision/BRIEF.md) NAMES TWO FIXES BEFORE ANY SWITCH:
PM_PLACEMENT_BRANCH IS GLOBAL (arm_orders.py ~310: NO GAME-PARITY ASSIGNMENT, NO CONTROL), AND branch() GIVES REST ORDERS THE 20 s
LIFETIME TOO (placement_branch.py ~60; TODAY'S IS 60 s, DEMO_FILL_CANCEL_AFTER_S, AT THE TOUCH). BUILD BOTH, OFF - MODEL: Sonnet
PURPOSE: EXECUTION. Fills are 6.5% of orders; a concurrent A/B is the clean way to test any placement change after Look 2.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the brief (incl. "How Look 2 stays clean"), EXP-EXECPLACE-001,
   PREREG_W135_3_EXTENSION.md, placement_branch.py, arm_orders.py (pb.is_on block), demo_fill_policy.py, H-EXEC-4's PREREG.
1. Assignment by game (hash parity, as H-EXEC-5's PREREG says): half the games follow the branch, half rest as today. Rest orders keep
   today's 60 s lifetime at the touch; only crossed orders get the branch's lifetime. Orders carry `placement`, `ab_arm`, `T_switch`.
2. Off = byte-identical orders on a replay (proof). On = the split shown on a fixture slate.
3. PREREG addendum: the population runs from T_switch, judged n, modal outcome; H-EXEC-4 Look 3 onward excludes orders from T_switch on.
   NBA MODEL_FADE 2-6 h crossing (+0.127 on 7 games) is named as a candidate, not a finding. Committed before any row.
4. Nothing switches: the switch is the operator's after Look 2 (B-142). Tests; merge on green. Handoff: what changed, the proof, the
   switch request text, what you did NOT verify.
END OF BLOCK W144.3
```

### W144.4 — POT OF GOLD: MULTI-GAME NBA PARLAYS AS SHADOW (B-174)

```
W144.4 - BREADTH B1 / B4 + POT OF GOLD - scripts/nba_combo_shadow.py (hourly :41) PAGES EVERY OPEN COMBO (mve_filter=only) AND KEEPS ONLY
SAME-GAME ONES. LOG THE NBA-ONLY MULTI-GAME COMBOS IN THEIR OWN LEDGER WITH THEIR OWN MODEL_ID, PRICED FROM THE PER-GAME ENGINE DRAWS
ALREADY MADE, BEHIND PM_MULTIGAME_COMBO (PRE-COMMITTED, OFF), AND FLIP MULTIGAME_COMBO T3 TO SHADOW WHEN ROWS EXIST - MODEL: Sonnet
PURPOSE: BREADTH and the pot-of-gold arm where retail parlays live ("beating buddy off his phone placing parlays", 10-16; DOCTRINE §6).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read 12_EXPLORATORY/pot_of_gold/MECHANICS.md, nba_combo_shadow.py
   (fetch_open_combos, same_game, game_draws, build_rows, WINDOW_MIN, MODEL_ID, the ledger name), the W143.2 handoff, EXP-COMBO-001 /
   EXP-NBACOMBO-002, market_type_registry.py (MULTIGAME_COMBO: series KXMVESPORTSMULTIGAMEEXTENDED, sport "multi"), GG-2036, GG-2049.
1. Measure first: in one fetch, how many open combos have only NBA legs on 2+ games, by collection (`mve_collection_ticker`). If 0, stop.
2. PREREG (population; joint price = product of per-game joint draws, independence across games declared; test; judged n; modal outcome;
   rows on frozen inputs flagged) and a HYPOTHESIS_DOCTRINE row. The cell is defined by its legs, and the collection is logged.
3. Write: own ledger file and MODEL_ID (the same-game ledger and its MODEL_ID unchanged, fixture proof). Earliest leg tips inside T3's
   window; legs only on games already drawn this run (no new draws); a leg that is not a game market is skipped, never raises (guard the
   ticker grammar). MB / day measured on a real slate, rows capped to <= 1 MB / day (state the cap).
4. Registry: MULTIGAME_COMBO T3 to SHADOW when rows exist (the window flips if rows land after your merge). SHADOW pin +1 (shared; rebase
   and sum). Tests; merge on green; deploy_truth_read. Handoff: combos seen, rows, MB / day, B1 / B4 change, what you did NOT verify.
END OF BLOCK W144.4
```

### W144.5 — BOX HEADROOM: PROPS-LEDGER GROWTH AND READS THAT WAIT (GG-2049, B-175)

```
W144.5 - PLUMBING - DISK 75%; THE GATE IS pct_now + (existing + new) x 30 < 80 (scripts/mlb_board_install.py ~44-61), SO AT 75% EXISTING
PLUS AN INSTALL MUST BE UNDER ~0.167 %/DAY. THE FOUR EXP-047 PROPS LEDGERS GROW ~81 MB/DAY (20x COMPRESSIBLE). AND THE LAST 24 H's MEMORY
DIPS INCLUDE BOX-TASK READS ON TOP OF THE CRON LOAD. FIX BOTH WITHOUT LOSING A ROW OR CHANGING A WRITER - MODEL: Sonnet
PURPOSE: PLUMBING (the one slot): the gate on four approved installs, NFL combos and the depth switches.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the W143.5 handoff (rate table, readers), writer_rate_read.py,
   disk_retention.py (and its holds), ADR-0079 §4 (PROPOSED: "Writers do not change shape"), GG-2049, scripts/box_tasks.py (remote_command,
   ssh_run, TIMEOUT_S), exec_fills_export.py, the ACTIVE_QUEUE DO NOT list.
1. EXP-047 (base, C2, S, PAM5): rotate closed days out of the live files offline, under the writers' own lock, into compressed segments;
   writers unchanged (no edit to ledger.py or runner.py). Every reader reads the union: by path and by glob (run_props_arm_orders
   `*NBA_PLAYER_*_T[23].jsonl`), plus silent_arms, d6_read, state_of_the_bot, props_c2_read, espn_block_inventory, evidence_pull.sh,
   the props_shadow install readback. A readers audit test (like test_w119_4_readers). Row counts and sha equal before / after; a replay
   of run_props_arm_orders gives identical orders and skips. No EXP-047 reader feeds Look 2.
2. Box tasks: remote_command waits (bounded, fitting inside ssh_run's 960 s with the task's own `timeout 900`) until MemAvailable is above a
   stated floor, then runs and records the wait in the result. exec_fills_export and any Look read are exempt. No allowlist change.
3. The rate: projected from measured compression ratios x measured writer rates, with the gate's own formula. The 24 h
   `writer_rate_read --sizes` diff is "TO RUN" for the window. No MLB log, no log rotation, nothing deleted.
4. Tests; merge on green; deploy_truth_read. Handoff: rate by writer before / projected after, one-time GB, what you did NOT verify.
END OF BLOCK W144.5
```

---

## Needs your decision

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **New 12-04, your call — D6's bar:** a cell counts as wired on layer 5 when its best leaf's held-out profit is positive on its
> point estimate (14 cells today, theoretical) or only when its lower bound is positive too (1 cell: NHL moneyline T2). Window recommends:
> headline the point estimate, labelled theoretical, with the lower-bound count always beside it.

> **New 12-04, your call — NFL engine v3 for Sunday:** the v3 challenger (weather + matchup in the simulated draws, its own ledger, no
> orders) ships off and switching it on is yours (W141.4). Its matchup book is current (W142.3); it costs ~16 MB. The window switches it
> on Saturday only if you say yes and Saturday's memory read is clean.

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

