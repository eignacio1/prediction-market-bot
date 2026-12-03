# Active queue — the only prompt file to read

> **SW-10 · Wave 137 (revised 12-01 02:45 PT after the independent audit and tonight's box read): six Sonnet blocks, 137.1-137.6, all independent, all runnable the moment they're pasted. Box NOT GREEN (settle + weekly-evidence jobs, 519 / 736 MB peaks); no installs filed. H-EXEC-4's look is 137.5.**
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
| | **D6 wired end to end** | **19 / 129** (d6_read 12-01 01:33Z): NBA 7 · NHL 7 · NFL 5 · MLB 0 · multi 0. Layer 7 now reads the complete fill join (#637) | **17 → 19** |
| **EXECUTION** | E1 demo orders filled / placed | **258 / 3,715 = 6.9%**: NBA 239 / 2,998 · NFL 16 / 63 · NHL 3 / 654 (fill join 11-28 23:53Z, all resolved). Cause (W133.2, sampled): almost all "market": orders sit at the touch and nobody trades there | 41 looked up → all 3,715 |
| | E2 P&L per filled contract | **+0.085 before / +0.075 after fees** (n 706 contracts). Descriptive | first full number |
| | E3 fills vs non-fills win rate | **54.5% (n 253) vs 47.9% (n 3,362)**: no adverse selection visible | first number |
| **PROOF** | P1 · P2 | **25 / 49 · 25 verdicts routed** (12 hypotheses closed, 0 arms, 0 cells; engine JSON 11-28) | — |
| | P3 next looks | **H-EXEC-4 first look Tue 12-01 10:00Z** · H-EXEC-5 earliest switch-on after LOOK_1 + operator approval · EXP-045 2027-01-12 · H-DEPTH-PAM-6 end of 2027 season | — |

**Box (W134.6, 12-01 00:22-00:45Z):** SURFACE BUDGET **GREEN** (97 live); 0 OOM kills since #633 (11-29 06:53Z); combo RFQ writing again (11-29 and 11-30: 12 quoted, 6 executed each). Slate-peak memory **not yet measured**: the 1/min sampler went live 12-01 00:44Z (first sample 105 MB, mid-slate). GREEN needs tonight's slate read. Five installs wait on it. NFL combo shadow prices 2,847 of 87,938 live combos (3.2%, was 0.2%), still not installed. Memory guardrails live (#638: alarm, install gate, ledger-read CI test, ADR-0079).

**Pillar tally, Waves 101-130:** every wave moved at least one pillar; no drift flag. DEPTH and PROOF moved most; EXECUTION moved
only in the last two waves (props and combo order paths built, combo shadow + RFQ installed). **Weakest pillar at handoff:
EXECUTION.**

**Surface:** 97 live (registry) plus the 11-26 installs · budget GREEN · silent arms: every live writer probed or exempt (130.5) ·
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spot.

**Close notes (SW-10, 12-01 02:45 PT):** the distance table was NOT recomputed at the Wave 135 or 136 closes (rule 12). From W136.4 on, `distance_read` computes E1-E3 from the fill join and marks rows STALE after 7 days. The window recomputes the table at the Wave 137 close from one distance_read. PAM row correction: NHL now has 853 players / 1,814 PIT records (W136.2), not "none". **Box 12-01 (mem_sample_read 10:31Z, 587 samples since 00:45Z): min MemAvailable 29 MB at 10:24Z (run_nba_pregame_shadow_settle.py 519 MB), 30 samples under 250 MB, 0 OOM kills (swap absorbed it); at 10:31Z run_evidence_weekly.py rss 537 MB, peak 736 MB, swap 773 MB. NOT GREEN. The five installs were not filed.**

## ▶ NOW — WAVE 137 · SW-10 · six Sonnet blocks, 137.1-137.6 (operator 11-30 23:08 PT: "give me 5"; revised 12-01 02:45 PT; 137.6 added 12-02 16:39 PT: "one more distance to optimum block - next highest priority ticket")

**Wave 136 result (verified on GitHub 2026-11-30 23:10 PT):** 136.1 Muse's defense-dashboard tables vendored + candidate splits flag OFF (#653); 136.2 NHL PIT archetypes (853 players / 1,814 records), H-DEPTH-PAM-8; 136.3 NFL engine v3 (weather + matchup inside the draws), flag OFF, EXP-NFLD1-001; 136.4 distance E rows read the fill join (#652). Asset registry merged (#646).

**Pre-flight (WINDOW_RULES 26), independent audit run 11-30 23:20 PT, verdict "send with fixes".** All five flags acted on:
- 137.1 and 137.3 no longer share `filter_supply.py`: 137.3 owns it.
- The old 137.5 (Muse goalie / referee splits) is dropped: `filters/nhl_depth.py` already has those splits. Its data step moves to the backlog (B-134).
- 137.2 is re-aimed at the 13 NBA prop / combo cells whose layer-1 gap is real.
- Prize sizing (B-140) moves to NEXT: it would rank on net below judged n.
- The queue header damage is repaired.
- The pot-of-gold evidence path is added to the backlog (B-143).

Tonight's box read was NOT GREEN, so 137.4 fixes the two new peaks. The H-EXEC-4 look is due (12-01 10:00Z passed) and needs code, so it is 137.5.

**Why these blocks / what they move:**
- 137.1 (B-137): router v2 pooling, so splits can earn arms.
- 137.2 (B-138): D6 NBA via layer 1.
- 137.3 (B-139): NHL PAM into a real tree.
- 137.4: Hard Rule 14 (box) unblocking the five installs.
- 137.5 (B-121): PROOF, the first execution verdict.
- 137.6 (B-140): EXECUTION E2 per arm x sport and the distance to optimum in $/day.

**Left out:** switch-ons (B-141, need GREEN + approvals), placement switch-on (B-142, needs LOOK_1 + approval), new families. (Prize sizing B-140 joined as 137.6 on 12-02: next-ranked ticket that can run now; B-135 / B-119 / B-128 wait on GREEN and approval.) **Surface:** 0 every block. **Dependencies: none.**

**File owners (no overlap):**
- **137.1:** router v2 code (`decision_trees/shadow_route.py`, `decision_trees/evidence/`), new `12_EXPLORATORY/router_v2_pooling/`. Not `filter_supply.py`.
- **137.2:** NBA props / combo layer-1 wiring (`decision_trees/coverage.py` layer 1 rules, the props and combo shadow writers' cell mapping), new `12_EXPLORATORY/nba_layer1/`.
- **137.3:** `decision_trees/filter_supply.py` (NHL branch), `decision_trees/pam_splits.py`, the `pam_nhl_pit_archetypes` entry in `ASSET_REGISTRY.toml`.
- **137.4:** `scripts/run_nba_pregame_shadow_settle.py`, `scripts/run_evidence_weekly.py` and modules only they import.
- **137.5:** `12_EXPLORATORY/edge_location/exec_fills/` (LOOK_1.md, SCHEDULE.md), a new read-only box task in `scripts/box_tasks.py` if one is needed, H-EXEC-4's HYPOTHESIS_DOCTRINE row.
- **137.6:** `scripts/capacity_read.py`, `scripts/distance_to_optimum.py` (new PRIZE row only), `12_EXPLORATORY/capacity/RESULT_FILLS_W137.md`. Read only: `fill_join_read.py`, `box_tasks.py`.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md`, `HYPOTHESIS_DOCTRINE.md`, `DECISION_LOG.md`, `ASSET_REGISTRY.toml`. Rebase before pushing, regenerate the gap index, next free GG id at push time. Any new data file gets an `[[asset]]` with a real consumer. After any merge, grep for conflict markers before committing.

**Wave 137 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` and these rules (ACTIVE_QUEUE.md NOW) from origin/main; quote the first line of each. Start immediately; never wait for another block.
2. Box tasks: only 137.4, 137.5 and 137.6 file them (137.6 only the read-only capacity_read / fill_join_read). One request per push; wait for `results/<same stem>.md`; re-file under a new stem if it hasn't appeared 10 minutes after the running job ends.
3. Merge only on fully green CI (asset registry and ledger-read checks included). Flags ship OFF. Nothing installed, enabled or scheduled.
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money. No score is read below its judged n.
5. Every claim about code, data or the box in a handoff is read from the whole file or a fresh read, or marked unverified.

### W137.1 — ROUTER V2 POOLS THE NEW SPLITS (B-137)

```
W137.1 - PROOF / DEPTH - SPLIT CANDIDATES (PAM, ARCHIVE) ENTER ROUTER V2 AS CHILDREN OF THEIR PARENT NODE WITH PARTIAL POOLING, SO SIMILAR
LEAVES SHARE EVIDENCE AND A LEAF CAN EARN AN ARM THIS SEASON - MODEL: Sonnet
PURPOSE: PROOF (leaves with an arm under router v2) + DEPTH D6 layer 3. Fable 11-16 I-1: "The evidence rate is the binding constraint ...
Pooling ... is the only way the tree routes this season."

0. Session start per CLAUDE.md. Read 04_EXECUTION/PROJECT_REVIEW_2026-11-16_FABLE.md, HYPOTHESIS_DOCTRINE.md's pooled routing rule
   (P(net > 0) >= 0.90 and node e-value >= 10), and router v2 in code (decision_trees/shadow_route.py, decision_trees/evidence/: pipeline.py
   ARMS, model.py). READ ONLY: filter_supply.py, pam_splits.py, archive_splits.py (137.3 owns filter_supply / pam_splits).
1. Report from code: how router v2 pools today (hierarchy, prior, what a node is) and how candidates from filter_supply reach it.
2. Candidate splits enter router v2 as children of their parent node, with partial pooling toward the parent (router v2's existing
   posterior + e-process; nothing new invented), so a split separates only when its own evidence says so. If this needs a change in
   filter_supply.py, write the exact hook in your handoff instead of editing it. Flags off = today's behaviour exactly (fixed-fixture proof).
3. Power calendar for NBA game cells: earliest date a pooled vs unpooled split could meet the routing rule at today's evidence rate. Add
   it as a dated note to each split PREREG it touches (no parameter changes).
4. Tests; merge on green.
5. Handoff: how pooling works now (one paragraph), the flag-off proof, the power calendar, any filter_supply hook needed, what you did NOT
   verify.
END OF BLOCK W137.1
```

### W137.2 — LAYER 1 FOR THE 13 NBA PROP AND COMBO CELLS THAT HAVE FORECASTS BUT AREN'T WIRED (B-138)

```
W137.2 - ENGINE / D6 - THE 13 NBA CELLS WHOSE D6 GAP IS LAYER 1 (PROPS: ASSISTS, REBOUNDS, THREES, POINTS T4; SAME-GAME COMBOS) GET THEIR
EXISTING ENGINE FORECASTS COUNTED AT LAYER 1 - MODEL: Sonnet
PURPOSE: DEPTH D6 NBA (19 / 129 wired; NBA 7 / 28). The audit found the layer-1 gap is these 13 cells, not alt lines (the registry has no
NBA alt-line or quarter families), and their forecasts already exist (nba_engine_v2 feeds the props and combo shadows).

0. Session start per CLAUDE.md. Read results/20261201T0133Z_d6_read.md (the "1 model p" unwired list and unwired_cause), scripts/d6_read.py,
   decision_trees/coverage.py (d6 layer rules), and the props and combo shadow writers (which cell each row maps to).
1. For each of the 13 cells: why layer 1 fails today (no forecast row under that cell key? a key mismatch? a band mismatch?). From code
   and ledger rows, not assumption.
2. Fix the mapping so the existing forecasts count for their registered cells, with no new model, no change to any probability or
   order. NBA_TEAM_TOTAL|T1 is stuck at layer 5, not layer 1: report it, don't fix it here.
3. Tests; merge on green. d6 count from a local run on fixtures, before / after; the window reads d6 on the box after deploy.
4. Handoff: per cell the cause and the fix, expected D6 NBA after deploy, what you did NOT verify.
END OF BLOCK W137.2
```

### W137.3 — CONNECTOR: NHL PAM INTO A REAL NHL TREE (B-139)

```
W137.3 - CONNECTOR - THE NHL BRANCH OF filter_supply OFFERS PAM CANDIDATES, AND PAM_CELLS GAINS THE ONE NHL SPLIT H-DEPTH-PAM-8
PRE-REGISTERED (KXNHLTOTAL / NHL_GAME_TOTAL), FLAG OFF - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NHL + cohesion (WINDOW_RULES 25). Today filter_supply.for_row adds PAM / archive candidates only when sport == "NBA";
the NHL path returns self.nhl(row). ASSET_REGISTRY says pam_nhl_pit_archetypes reaches_tree = true while its note says no NHL tree uses
it. This block makes that line true.

0. Session start per CLAUDE.md. Read decision_trees/filter_supply.py (for_row), pam_splits.py (PAM_CELLS, FAMILIES_BY_SPORT), the
   H-DEPTH-PAM-8 PREREG (12_EXPLORATORY/pam_nhl/) and decision_trees/filters/nhl_depth.py (existing NHL splits: don't duplicate them).
1. NHL branch of for_row: add PAM candidates the same way NBA does, behind PM_PAM_SPLITS (off). Add to PAM_CELLS only the split the
   PREREG names, on NHL_GAME_TOTAL only. Nothing else.
2. Flag-off proof: NHL routing byte-identical on a fixed fixture.
3. ASSET_REGISTRY: update pam_nhl_pit_archetypes (consumer, note); the check stays green.
4. Tests; merge on green.
5. Handoff: what now reaches the NHL tree, flag-off proof, registry diff, what you did NOT verify.
END OF BLOCK W137.3
```

### W137.4 — BOX: CUT THE TWO NEW PEAKS (NBA SHADOW SETTLE 519 MB, WEEKLY EVIDENCE 736 MB)

```
W137.4 - BOX RED - CUT THE PEAK MEMORY OF run_nba_pregame_shadow_settle.py (519 MB AT 10:24Z) AND run_evidence_weekly.py (PEAK 736 MB,
773 MB IN SWAP AT 10:31Z), NO ROW OR RESULT CHANGE - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14). The GREEN read on 12-01 failed on these two: min MemAvailable 29 MB at 10:24Z, 30 samples under the
250 MB floor (results/20261201T103104Z_mem_sample_read.md, 20261201T103133Z_box_memory_read_w134.md). 0 OOM kills only because swap
absorbed it. The five approved installs wait on GREEN.

0. Session start per CLAUDE.md. Read both result files above, GG-2014, ADR-0079 and tests/ledger_read_allowlist.txt.
1. Measure first: reproduce each script's peak locally on real input sizes (name the inputs and their sizes). Find what holds the memory
   (whole-ledger loads, all-history frames, imports).
2. Fix both: stream / bound / lazy-import; outputs byte-identical on a fixed fixture before / after. Remove their ledger-read allowlist
   entries.
3. Tests; merge on green; deploy_truth_read confirms the box pulled it (one push).
4. mem_sample_read once after deploy (one push): report the minimum since deploy. Don't call it GREEN. The window does the GREEN read
   after the next slate.
5. Handoff: peak before / after per script and how measured, allowlist entries removed, deploy proof, mem_sample stem, what you did NOT
   verify.
END OF BLOCK W137.4
```

### W137.5 — PROOF: THE H-EXEC-4 FIRST LOOK (DUE 12-01 10:00Z, ALREADY PASSED)

```
W137.5 - PROOF - RUN H-EXEC-4'S FIRST LOOK EXACTLY AS FROZEN (#554) AND WRITE LOOK_1.md, ROUTED PER CELL - MODEL: Sonnet
PURPOSE: PROOF P2 / P3 + EXECUTION. H-EXEC-4: filled demo orders beat the closing price, net of the fee actually charged, per arm x family x
hours-to-start; O'Brien-Fleming, one-sided 0.05, looks every Tuesday from 12-01. Its LOOK_1.md is the gate H-EXEC-5 (placement) checks
before the operator can approve switching it on. The weekly evidence cron does NOT run this look: SCHEDULE.md says it needs a read-only
box export of per-fill records.

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/edge_location/exec_fills/ in full (PREREG.md, SCHEDULE.md, exec_fills.py) and
   H-EXEC-4's HYPOTHESIS_DOCTRINE row. Change nothing frozen.
1. Data: the PREREG's fields per fill (arm, series, hours, fill_price, fee_per_contract, won, markout.close, fill_ts, event_ticker; no
   ids). If the existing fill_join_read output already carries them, use it. Otherwise add ONE read-only allowlisted box task that exports
   exactly those fields (with a test), merge on green, file it once.
2. Gate: >= 7 days of forward fills since 2026-11-20T20:00Z. Run exec_fills.py exactly as frozen on the export.
3. LOOK_1.md per cell: n, t = n / n_target, the statistic, the OBF boundary at that t, and the result: supports / does not support /
   not judged (below n). A cell that doesn't support it: "hypothesis closed for that cell (H-EXEC-4, parked for R&D)" plus the routing
   note (which arm / placement the leaf goes to). Never "no edge". SCHEDULE.md's own estimate: the earliest cell can be SUPPORTED is
   about 12-12 to 12-15, so "continue" is the expected result tonight. Report it plainly.
4. Update H-EXEC-4's HYPOTHESIS_DOCTRINE row and SCHEDULE.md (next look date) in the same PR. Merge on green.
5. Handoff: per-cell table, what it means for money in plain English, whether H-EXEC-5's switch-on is now the operator's decision
   (LOOK_1 exists), what you did NOT verify.
END OF BLOCK W137.5
```

### W137.6 — DISTANCE TO OPTIMUM IN DOLLARS: PRIZE SIZING FROM THE COMPLETE FILL JOIN (B-140)

```
W137.6 - EXECUTION / PROOF - RE-SIZE THE PRIZE PER ARM x SPORT (THEN PER CELL WHERE n ALLOWS) FROM REAL DEMO FILLS NET OF FEES, AND PUT IT
IN THE DISTANCE TABLE AS A DOLLAR ROW - MODEL: Sonnet
PURPOSE: EXECUTION E2 by arm x sport + the distance to optimum stated in $/day with honest intervals. Fable 11-16 I-2: "the prize has
never been sized against real fills." The 11-20 capacity table (12_EXPLORATORY/capacity/RESULT.md) priced every cell with W117.1's crossing
estimate, before the complete fill join existed (#608: E1 258 / 3,715 filled, E2 +0.075 per filled contract after fees, n 706).

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/capacity/RESULT.md in full, scripts/capacity_read.py, scripts/fill_join_read.py,
   scripts/distance_to_optimum.py, and the newest results/*_fill_join_read.md and *_capacity_read.md. READ ONLY: fill_join_read.py,
   scripts/box_tasks.py, 12_EXPLORATORY/edge_location/exec_fills/ (137.5 owns those).
1. Net per FILLED contract after the fee actually charged, per arm x sport, from the fill join (game-clustered interval, n fills, n games).
   If the fill join's output carries no arm / sport, extend capacity_read.py (you own it) to join order_id -> arm / series from
   orders.jsonl against the fill join's cached output on the box; if no cache exists, report per-book only and write the exact hook needed.
2. Ceiling per arm x sport, the method of RESULT.md with three changes: net = the filled-contract net from step 1; opportunities/day x
   the MEASURED fill rate (E1 per arm x sport), not every order; the scenario knobs ($1k / $10k / $100k, 1% stake, $25 event cap) unchanged
   and labelled scenario knobs. Per cell only where that cell has >= its judged n of fills; every other cell is listed with its n and
   "not judged". Every row: point [low, high], n, and "spans 0" when it does.
3. distance_to_optimum.py: add a PRIZE row (median-point $/day at $10k, its interval, source file and date, count of cells judged). No
   other row changes; fixed-fixture test that the other rows are byte-identical.
4. Box: file only the allowlisted read-only tasks capacity_read and fill_join_read (one per push, after deploy_truth_read confirms your
   capacity_read change is on the box). Merge on green.
5. Write 12_EXPLORATORY/capacity/RESULT_FILLS_W137.md: the new table beside the 11-20 one, what moved and why, and the ranking of what to
   wire / switch on first by capacity (not by net while net is below judged n). Kelly stays 0; this is a ceiling, not a sizing rule. Words:
   a negative or 0-spanning row is "routed to ride / no bet in these leaves", never "no edge".
6. Handoff: the PRIZE row, the top 5 by capacity, how many cells are judged, what you did NOT verify.
END OF BLOCK W137.6
```


---

## Needs your decision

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

