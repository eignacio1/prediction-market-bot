# Active queue — the only prompt file to read

> **SW-10 · Wave 141 (12-03 23:30 PT): seven Sonnet blocks, 141.1-141.7, five pillar + one plumbing (W81) + D5's box scores, all independent, all runnable now. Wave 140 closed. Switch lines ship OFF; the window turns them on after a GREEN read (12-04 05:40 PT), which also gates the five approved installs + pot-of-gold weekly (D4). Muse dark to 12-07.**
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

## ▶ NOW — WAVE 141 · SW-10 · seven Sonnet blocks, 141.1-141.7 (operator 12-03 22:52 PT: "Let's send 6 this time - make them substantive"; 141.7 added 23:05 PT after the operator created the API-Sports account, D5)

**Pillar count (W81): five pillar blocks (141.1-141.5), one plumbing (141.6, B-149: a block every wave until done, W79).**

**Wave 140 result (verified on GitHub 12-03 23:00 PT; all four merged; Docs Guard fixed by the window at 6cc0b61):**
- 140.1 (#678): the NFL manual resolver runs on Kalshi's `result`. Injuries come from nflverse (CC-BY-4.0, capture-time stamp). The
  in-play pricer logs BLIND, and the registry says live. Needs a live game to verify (12-07).
- 140.2 (#679): NBA box scores have **no permitted source** (GG-2036). 13 games missed; 266 of 308 rotation players stale by one game.
  sportsdataverse republishes ESPN's box scores and is 2 days behind: that's your D1 call (below). Schedule refresh path built. PAM5
  probe live.
- 140.3 (#677): GG-2022 answered. The export dropped held-out games on 146 of 251 leaves; fixed with arms byte-identical, frozen map
  untouched. What-if D6 19 → 21. V2 brief written (`12_EXPLORATORY/leaf_map_export/V2_BRIEF.md`). It also raised a question: D6 layer 5
  is a game count in code, not a net per leaf.
- 140.4 (#680): the detector sees parameterized readers (309 found). Recurring whole-log readers 94 → 61. Not yet deployed or read.

**Independent audit (12-03 23:20 PT): "send with fixes", all nine acted on.** 141.2 owns the router's candidate list. 141.1 owns the three
flags the leaves need. 141.3 builds inside nba_depth.py. 141.4 goes where NFL game rows are actually written (run_pregame_shadow.py).
The v2 map gets a new name (v2 already exists). **Switch lines ship OFF:** the window turns them on after a GREEN read, within each
block's stated memory budget.

**The realignment (W81).** Every depth split we built is behind a flag that's off, so none of them is gathering evidence. The binding
constraint is evidence: fills are 6.5% and leaves earn slowly. This wave starts evidence on what is built, builds the challengers, and
prepares the placement decision for Look 2.

**Why these blocks / what they move:**
- 141.1 (B-156): D5(b) / PROOF. Every built split logs its leaf on every route row, so its record starts today.
- 141.2 (B-152): D6 layers 4-5 / PROOF. Leaf map v2 as a shadow challenger to frozen v1 (D2).
- 141.3 (B-157): D5(b) NBA. The next NBA factor class goes from aggregated to applied.
- 141.4 (B-158): D1 / D3 / D4 NFL. Engine v3 (weather + matchup in the draws) as a logging challenger for Sunday.
- 141.5 (B-159): EXECUTION / PROOF. The placement decision brief for Look 2 (12-08), with numbers.
- 141.6 (B-149 batch 4): GREEN.
- 141.7 (B-160): NBA box scores from API-NBA (D5). The props engine stops going stale.

**Left out:**
- Installs and pot-of-gold weekly: the window files them after the GREEN read (12-04 05:40 PT).
- NBA usage / lineup factor: needs box scores (GG-2036, your call).
- NHL depth vendoring (B-134): Muse is dark.

**Surface:** 0 new services or crons (flag switches through an existing env file only, or a named install for you to approve).
**Dependencies: none.**

**File owners (no overlap):**
- **141.1:** `decision_trees/filter_supply.py`, `deploy/demo_fill.env` (the PM_FILTER_LEAVES, PM_PAM_SPLITS, PM_ARCHIVE_SPLITS lines
  only), new `12_EXPLORATORY/split_evidence/`.
- **141.2:** `decision_trees/shadow_route.py` (CANDIDATES only), `decision_trees/leaf_map.py` (MAP_VERSIONS entry), new
  `decision_trees/leaf_maps/leaf_map_challenger_w141.json`, new `12_EXPLORATORY/leaf_map_challenger/`. Read only: `leaf_map.json`
  (frozen v1), `leaf_maps/leaf_map_v2.json`, `coverage.py`. **Never set PM_LEAF_MAP_VERSION**: it changes the map that orders follow.
- **141.3:** `decision_trees/filters/nba_depth.py` (a new S6 split), `decision_trees/filter_splits.json` (new NBA entries, `kept: false`
  only), new `12_EXPLORATORY/nba_depth_next/`. Read only: `filter_supply.py`, `nba_depth_v2.json`.
- **141.4:** `src/prediction_market_bot/nfl_engine/`, `scripts/run_pregame_shadow.py` (the NFL T1 path only),
  `pregame_shadow/silent_arms.py` (one new probe), new `12_EXPLORATORY/nfl_engine_v3_shadow/`.
- **141.5:** new `12_EXPLORATORY/placement_decision/` and read-only scripts there. Read only: every placement / fill file.
- **141.6:** the recurring readers on `tests/ledger_read_param_baseline.txt` and `tests/ledger_read_allowlist.txt` (shrink-only)
  except files 141.1-141.5 and 141.7 own, `12_EXPLORATORY/box_memory/BURN_DOWN.md`.
- **141.7:** `nba_player_ingest.py`, `scripts/nba_player_box_backfill.py`, the box-score part of `run_nba_engine_props_shadow.py`, a new
  `src/prediction_market_bot/c1_signal_ingestion/apisports_nba.py`, `deploy/demo_fill.env` (PM_NBA_BOX_SOURCE line only).
- **Nobody edits `scripts/box_tasks.py`.** Use existing read-only tasks (fill_join_read, capacity_read, placement_fill_read,
  arm_orders_read, mem_sample_read, deploy_truth_read, silent_arms_read), one per push.
- **Shared, append-only:** GOVERNANCE_GAP_LOG, HYPOTHESIS_DOCTRINE, DECISION_LOG, ASSET_REGISTRY. Rebase before push; regenerate the
  gap index (`scripts/generate_gap_arm_index.py`). **Docs Guard must be green on your merge commit.**
- **Reader baselines are 141.6's.** Other blocks add no entries; a new reader that has to read a whole small file carries the
  `ledger-read-ok` note.
- **Needs-your-decision lines go in your handoff,** not in ACTIVE_QUEUE.md. The window carries them to the operator.

**Wave 141 common rules:**
- Read COMMON_RULES_W130 and these; start immediately; never wait for another block.
- A pre-registration is committed before any row it scores. No frozen PREREG / population / parameter change.
- Kelly 0; no order logic changes unless a block says so, and then only with a byte-identical flag-off proof.
- Never "no edge"; net per arm per leaf after costs; no score read below its judged n.
- D1: no routing around a site's block.
- Flags reach the box through `deploy/demo_fill.env`, which the pregame, NBA, NHL and MLB shadow crons source on every run. **Ship every
  switch line OFF (commented, with its value).** The window turns it on after a GREEN read, within the memory budget you state. If a
  flag needs a crontab change, write the install task's name in your handoff.
- Push your branch and open the PR early.

### W141.1 — START THE EVIDENCE CLOCK ON EVERY BUILT SPLIT (B-156)

```
W141.1 - D5(b) / PROOF - EVERY BUILT DEPTH SPLIT (NBA PAM, ARCHIVE, NBA PROPS FILTERS, NHL PAM, NHL GOALIE / REFS) LOGS ITS LEAF ON EVERY
ROUTE ROW FROM TODAY, SO EACH FACTOR STARTS ITS RECORD; ORDERS UNCHANGED - MODEL: Sonnet
PURPOSE: DEPTH D5(b) (a factor is applied when it is a tested split scored per leaf) and PROOF. Every day a built split doesn't log is
evidence we never get back. W138.2 built the hook (`router.filter_leaves`, PM_FILTER_LEAVES) and left it off.

0. Session start per CLAUDE.md. Read the W138.2 / W137.1 / W137.3 handoffs, filter_supply.py, shadow_route.py (route_row), evidence/
   weekly.py (split_leaves_of), filter_splits.json, the split PREREGs (12_EXPLORATORY/archive_intake, pam_nhl, nhl_depth and NBA PAM) and
   HYPOTHESIS_DOCTRINE's rows for them.
1. Inventory: every split that is built, its PREREG (committed before its first scored row? if not, commit one now, before switching),
   its population, its judged n.
2. Switch: filter_leaves needs three flags (W138.2 handoff): PM_FILTER_LEAVES, PM_PAM_SPLITS, PM_ARCHIVE_SPLITS. Add all three to
   deploy/demo_fill.env commented out (OFF), with values. Prove with them on vs off, on a fixed fixture, that order arm, side, price and
   size are identical. `filters_fired` metadata in order records will change (arm_orders.py:236): say so. Measure each routing process's
   RSS before / after with the flags on, and state the budget the window must see before switching them on.
3. Scoring: show that evidence/weekly.py reads these leaves (flag-off pooling still per split). Write a power calendar per split at
   today's rate (same script family as W137.1).
4. Tests; merge on green; deploy_truth_read. The window switches the lines on after a GREEN read and checks route rows carry
   filter_leaves.
5. Handoff: splits now logging (count per sport), each one's PREREG and judged n, the calendar, the memory cost, what you did NOT verify.
END OF BLOCK W141.1
```

### W141.2 — LEAF MAP V2 AS A SHADOW CHALLENGER TO FROZEN V1 (B-152, DECISION D2)

```
W141.2 - D6 / PROOF - BUILD LEAF MAP V2 FROM 12_EXPLORATORY/leaf_map_export/V2_BRIEF.md AS A PRE-REGISTERED SHADOW CHALLENGER: IT ROUTES
EVERY ROW ALONGSIDE FROZEN V1, LOGS ITS ARM, PLACES NOTHING, AND IS SCORED PER LEAF - MODEL: Sonnet
PURPOSE: DEPTH D6 layers 4-5 and PROOF. Operator D2 (12-03): v1 stays frozen until LEAF-MAP-FWD reaches its judged n; v2 is built
alongside as a pre-registered challenger and routes nothing until it earns it.

0. Session start per CLAUDE.md. Read V2_BRIEF.md, the W140.3 handoff, GG-2010, GG-2022, DECISION_LOG SW-10 D2, decision_trees/leaf_map.py
   (PM_LEAF_MAP_VERSION), decision_trees/leaf_maps/leaf_map_v2.json (W115.1, existing), coverage.d6_layers, HYPOTHESIS_DOCTRINE
   LEAF-MAP-FWD.
1. PREREG first (12_EXPLORATORY/leaf_map_v2/PREREG.md + HYPOTHESIS_DOCTRINE row): population, the per-leaf test, judged n, modal
   outcome, what earning means and who decides a switch (the operator).
2. Build the challenger per the brief: fit from the export with the held-out carry, as a NEW file
   (leaf_map_challenger_w141.json, new MAP_VERSIONS key). leaf_map.json (v1) and leaf_maps/leaf_map_v2.json (W115.1) are untouched.
3. Shadow route: add it to shadow_route.py's CANDIDATES (which log by default), so every row logs the challenger's arm beside v1's.
   Orders follow v1 only: byte-identical proof. Never set PM_LEAF_MAP_VERSION. Moneyline and T1 leaves that v1 can't route get a
   challenger arm here. Measure memory per routing process.
4. The D6 question from W140.3 (layer 5 counts games, not net per leaf): put a decision line in your handoff with both readings and
   what each does to the count; don't change the D6 definition.
5. Tests; merge on green; deploy_truth_read. Handoff: v2's leaves and arms, the PREREG, the D6 what-if, the memory cost, what you did
   NOT verify.
END OF BLOCK W141.2
```

### W141.3 — NBA DEPTH: THE NEXT FACTOR CLASS FROM AGGREGATED TO APPLIED (B-157)

```
W141.3 - D5(b) NBA - FIND WHICH NBA FACTOR CLASSES ARE AGGREGATED BUT NOT A TESTED SPLIT, AND MAKE THE BEST-DATA ONE A PRE-REGISTERED SPLIT
IN THE NBA GAME TREES (SPREAD / TOTAL / TEAM TOTAL), FLAG OFF FOR ORDERS, LOGGING ITS LEAF - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NBA, at the operator's granularity bar ("cool info, so what?" = application). NBA is the speed lane. Usage /
lineup waits on box scores (GG-2036); rest / travel, schedule density, refs and matchup do not.

0. Session start per CLAUDE.md. Read GRANULARITY_INDEX.md, 02_ARCHITECTURE_DESIGN/SEATS/nba.toml, filter_splits.json (NBA),
   decision_trees/filters/, the NBA engine's feature sets, the vendored schedule (W139.1 / W140.2) and HYPOTHESIS_DOCTRINE's NBA depth
   rows.
1. Table: each NBA factor class (matchup, personnel / availability, rest / travel, venue, refs, qualitative, PAM) x aggregated /
   interpreted / applied, with the file that proves it. That's D5(b) NBA, before.
2. Pick the class with the best permitted point-in-time data that isn't applied, and say why. Rest / travel / density exist only for NHL
   today (filter_splits.json ~2474+), and NBA refs are built but only logged (filter_supply.py:93), so the likely pick is rest / travel /
   schedule density from the vendored schedule. Pre-register it as a split (population, leaves, test, judged n, modal outcome) before any
   scored row.
3. Build it as S6 in decision_trees/filters/nba_depth.py. NBA depth leaves already log on every NBA row via nba_adapter /
   DEPTH_SPLIT_LOGGED; don't touch filter_supply.py or nba_depth_v2.json. Any filter_splits.json entry is `kept: false` (a kept split can
   change an arm). Orders byte-identical. Retro look on the 2025-26 rows only if the PREREG names it as a look-back test.
4. Tests; merge on green. Handoff: the D5(b) NBA table before / after, the PREREG, the calendar, what you did NOT verify.
END OF BLOCK W141.3
```

### W141.4 — NFL ENGINE V3 AS A LOGGING CHALLENGER FOR SUNDAY (B-158)

```
W141.4 - D1 / D3 / D4 NFL - NFL ENGINE V3 (WEATHER + MATCHUP INSIDE THE DRAWS, W136.3, PM_NFL_ENGINE_V3, EXP-NFLD1-001) WRITES ITS OWN
CHALLENGER ROWS BESIDE V2 FOR EVERY NFL GAME FROM SUNDAY 12-07, PLACING NOTHING - MODEL: Sonnet
PURPOSE: DEPTH D1 (factor classes conditioned on), D3 (challengers ready per arm), D4 NFL (whole board from one engine). NFL is the
template sport, and v3 has sat behind its flag since W136.

0. Session start per CLAUDE.md. Read the W136.3 handoff, nfl_engine/board_v3.py, EXP-NFLD1-001's PREREG, scripts/run_pregame_shadow.py
   (NFL game rows come from nfl_forecaster here; no game writer calls board_v2 today, only the paused combo shadow does), the QB
   challenger's separate-ledger convention (run_nfl_qb_challenger_shadow.py, silent_arms.py), and the W140.1 handoff.
1. Check EXP-NFLD1-001 is committed before any v3 row is scored; if it needs a challenger clause, add it now (dated), never after a row.
2. Wire v3 as a challenger inside run_pregame_shadow.py on the T1 run only (every 6 h). Write to its own ledger folder (the QB-challenger
   convention): board_v2 and v3-neutral in the same row, as the PREREG's secondary test needs, with weather and matchup inputs point in
   time and source stamped. The existing NFL game rows and orders stay byte-identical (flag-off proof).
3. The switch (PM_NFL_ENGINE_V3) ships OFF in deploy/demo_fill.env (the pregame cron sources it). Measure v3's RSS on a real slate's
   inputs locally and state the budget.
4. A silent-arm probe for the v3 challenger (same pattern as PAM5).
5. Tests; merge on green; deploy_truth_read. Handoff: what v3 conditions on that v2 doesn't, the PREREG status, the switch path, memory,
   "not verified until a live game" items for 12-07.
END OF BLOCK W141.4
```

### W141.5 — EXECUTION: THE PLACEMENT DECISION BRIEF FOR LOOK 2 (B-159)

```
W141.5 - EXECUTION / PROOF - 6.5% OF DEMO ORDERS FILL; THE LOSS IS SENT -> FILLED (W138.1). THE PLACEMENT BRANCH (H-EXEC-5) IS BUILT AND
OFF. WRITE THE BRIEF THE OPERATOR DECIDES FROM AT LOOK 2 (12-08): WHAT PLACEMENT WOULD CHANGE, IN FILLS / GAMES PER WEEK AND NET PER FILL,
PER ARM x SPORT - MODEL: Sonnet
PURPOSE: EXECUTION E1 / E2 and PROOF (the evidence rate is what stands between every leaf and its first earned arm). Decision D3 already
ties the NFL withholding switch to Look 2; placement is the bigger lever. Read-only analysis; nothing switches.

0. Session start per CLAUDE.md. Read H-EXEC-4 and H-EXEC-5's PREREGs and LOOK_1.md, the W135.3 / W137.5 / W138.1 handoffs,
   12_EXPLORATORY/evidence_rate/FUNNEL.md, and the newest fill_join_read / placement_fill_read / capacity_read results.
1. From existing data: for unfilled orders, how far they rested from the price that traded, and what crossing or improving by 1-2c would
   have cost against the closing markout, per arm x sport x hours to start (game-clustered intervals, with n).
2. Projection: fills / week and games / week per leaf under H-EXEC-5's pre-registered placement rule vs today, and the new earliest
   earned-arm dates (W137.1's calendar method).
3. What switching changes in H-EXEC-4's population and how Look 2's reading would be kept clean (a cutoff timestamp, a separate
   population).
4. Write 12_EXPLORATORY/placement_decision/BRIEF.md: one page for the operator in plain English up top (switch now / after Look 2 /
   not yet, with the numbers), then the tables. Merge on green.
5. Handoff: the recommendation and the three numbers it rests on, what you did NOT verify.
END OF BLOCK W141.5
```

### W141.6 — BOX: BATCH 4 OF THE WHOLE-LOG READERS (B-149)

```
W141.6 - BOX ROOT CAUSE - CONVERT THE RECURRING WHOLE-LOG READERS STILL ON THE BASELINE / ALLOWLIST (61 RECURRING AFTER W140.4),
BIGGEST FIRST, OUTPUT BYTE-IDENTICAL - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14), B-149: GREEN gates five approved installs and pot-of-gold weekly (D4). The one plumbing block this wave
(W81).

0. Session start per CLAUDE.md. Read ADR-0079, GG-2014, GG-2034, BURN_DOWN.md, the W140.4 handoff, both baselines and their tests, the
   newest mem_sample_read.
1. Deploy check: deploy_truth_read confirms W140.4's merge is on the box. Then mem_sample_read: per-hour minima since that deploy, top
   process per hour.
2. Convert recurring readers, biggest first (run frequency x file size; the per-hour tops first): incremental state, bounded window or
   streaming, output byte-identical (cold start and after N runs for incremental state). Skip files 141.1-141.5 own and list them.
   Prune each converted reader from its baseline.
3. Tests; merge on green; deploy_truth_read. Update BURN_DOWN.md.
4. Handoff: recurring readers before / after, the per-hour minima, what is left, what you did NOT verify. Don't call it GREEN.
END OF BLOCK W141.6
```

### W141.7 — NBA BOX SCORES FROM API-NBA (DECISION D5, B-160)

```
W141.7 - DATA / BREADTH B4 - NBA BOX SCORES FROM API-NBA (API-SPORTS, FREE PLAN, 100 REQUESTS / DAY PER SPORT): THE KEY GOES ON THE BOX
FROM A TERMINAL PROMPT, THEN PROVE IT MATCHES THE ESPN GAMES WE HAVE, BACKFILL THE MISSED GAMES POINT IN TIME, AND FEED THE PROPS ENGINE
- MODEL: Sonnet
PURPOSE: BREADTH B4 + the props engine's inputs (GG-2036: 13 games missed, 266 of 308 rotation players stale). Operator decision D5
(12-03 23:01 PT). The operator created the account on 12-03: free plan, 100 / day, NBA host v2.nba.api-sports.io. The same key also
covers american-football, hockey and baseball, each 100 / day.

0. Session start per CLAUDE.md. Read DECISION_LOG SW-10 D5, GG-2036, the W140.2 and W139.1 handoffs, nba_player_ingest.py,
   scripts/nba_player_box_backfill.py, run_nba_engine_props_shadow.py (box.json / players_2027.json consumers), and how secrets reach box
   jobs (/opt/prediction-market-bot/.env, which crons export and services load as EnvironmentFile).
1. KEY (the one step the operator does): ask him in this terminal to paste the API-Sports key at a hidden prompt (getpass), not in any
   chat. Append `API_SPORTS_KEY=<key>` to /opt/prediction-market-bot/.env on the box over the existing SSH (keep the file's mode; never
   echo, log, commit or print the key; check `.env` is git-ignored). Confirm with one authenticated call to the account status endpoint
   that prints only the plan and the requests used today.
2. Terms and fit: read API-Sports' terms for the free plan (cite the clause on personal / non-commercial use and on storing data). If
   our use doesn't fit, stop and write it up. Budget: calls per NBA night (games + player stats per game) must stay at or under ~60 of the
   100, leaving room for retries. Design a daily call budget with a hard stop at 90.
3. Equality proof before any switch: for at least 10 games ESPN already gave us (before 12-02), API-NBA's per-player minutes, points,
   rebounds, assists and threes must match. Report mismatches by field. Player and game id mapping must be explicit and tested.
4. Ingest: a box-score source behind PM_NBA_BOX_SOURCE (default stays espn, so nothing changes until the window flips it after your proof
   and a GREEN read). With it set to apisports, new games append to players_2027.json's store with `source` and `retrieved_utc`, atomic
   writes (GG-2035). The 13 missed games are backfilled point in time: each row carries its retrieval time, and arm rows logged since
   12-02 are never rewritten (GG-2036). It runs inside the existing refresh job: no new cron.
5. Tests (mocked HTTP, no key in tests); merge on green; deploy_truth_read. Handoff: the key status (plan, calls used; never the key), the
   terms clause, the equality table, the call budget, the backfill plan and count, what you did NOT verify. Add a line for the window:
   API-Sports' american-football / hockey / baseball endpoints are candidates for GG-2037 (NFL scoreboard) and GG-2039 (MLB) within
   100 / day.
END OF BLOCK W141.7
```

---

## Needs your decision

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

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

