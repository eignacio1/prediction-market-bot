# Active queue — the only prompt file to read

> **SW-10 · Wave 137 (for 12-01): five Sonnet blocks, 137.1-137.5, all independent, all runnable the moment they're pasted. Drawn from the rebuilt ROLLING_BACKLOG top (B-137 B-138 B-139 B-140 B-134). Window-held: box GREEN read + five installs (11-30 23:20 PT), H-EXEC-4 look (12-01 02:30 PT); switch-ons wait for GREEN (B-141). Written 2026-11-30 23:15 PT.**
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
red signals: none at 03:15Z. GG-2013 (registry status drift) is the known blind spo## ▶ NOW — WAVE 136 · SW-10 · four Sonnet blocks, 136.1-13## ▶ NOW — WAVE 137 · SW-10 · five Sonnet blocks, 137.1-137.5 (operator 11-30 23:08 PT: "give me 5")

**Wave 136 result (verified on GitHub 2026-11-30 23:10 PT):** 136.1 Muse's defense-dashboard tables vendored + candidate splits flag OFF (#653); 136.2 NHL PIT archetypes, 853 players / 1,814 records, H-DEPTH-PAM-8 (router not wired); 136.3 NFL engine v3 with weather + matchup inside the draws, flag OFF, EXP-NFLD1-001; 136.4 distance E1-E3 read the fill join, STALE after 7 days (#652). Asset registry merged (#646); NHL PAM registered.

**Pre-flight (WINDOW_RULES 26).**
- **Why these blocks:** the rebuilt backlog's top build tickets, ranked by Fable's three numbers (cells wired end to end, leaves earning an arm under router v2, net per filled contract) under the operator's directives.
- **What they move:**
  - 137.1 (B-137) makes the new splits count: router v2 pools evidence across leaves instead of each waiting alone (Fable's core finding).
  - 137.2 (B-138) raises layer-1 coverage, so more cells can be wired (D6).
  - 137.3 (B-139) connects NHL PAM to a tree (rule 25).
  - 137.4 (B-140) sizes the prize per cell from real fills, so the next switch-ons are chosen by money.
  - 137.5 (B-134) is Muse's second connector: goalie and referee data into NHL trees.
- **Deliberately left out:**
  - switch-ons (B-141) and the placement switch-on (B-142): they need tonight's GREEN read, the H-EXEC-4 look and named approvals.
  - the gap burn-down (B-074): the standing gap burner covers it.
  - new families or sports.
- **Surface:** 0 for every block (flags OFF, nothing installed). **Dependencies: none.**

**File owners (no overlap):**
- **137.1:** router v2 / pooled routing code (find it: `decision_trees/shadow_route.py`, `decision_trees/evidence/`), `decision_trees/filter_supply.py`, new `12_EXPLORATORY/router_v2_pooling/`.
- **137.2:** `src/prediction_market_bot/nba_engine/`, the NBA board / family pricing it feeds, new `12_EXPLORATORY/nba_layer1/`.
- **137.3:** `decision_trees/pam_splits.py` (PAM_CELLS), new `12_EXPLORATORY/pam_nhl_splits/`.
- **137.4:** new `scripts/prize_sizing.py`, `12_EXPLORATORY/capacity/`.
- **137.5:** `scripts/archive_intake.py`, `decision_trees/archive_splits.py`, `qualitative_data/archive_vendor/`.
- **Shared, append-only:** `GOVERNANCE_GAP_LOG.md`, `HYPOTHESIS_DOCTRINE.md`, `DECISION_LOG.md`, `ASSET_REGISTRY.toml`.
  - Rebase before pushing; re-run `scripts/generate_gap_arm_index.py` + `scripts/lib/gg_id_uniqueness_check.py`; take the next free GG id at push time.
  - Any new data file gets an `[[asset]]` entry with a real consumer (CI enforces it).
  - On a merge conflict in an append-only file, keep both sides and grep for conflict markers before committing.

**Wave 137 common rules (every block):**
1. Read `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W130.md` and these rules (ACTIVE_QUEUE.md NOW) from origin/main; quote the first line of each. Start immediately; never wait for another block.
2. No block files box tasks (the window holds the box: GREEN read, installs). Work from repo data and local measurement.
3. Merge only on fully green CI (including the asset registry and ledger-read checks). Flags ship OFF. Nothing installed, enabled or scheduled.
4. Words: a losing look closes only that hypothesis ("hypothesis closed (ID, parked for R&D)"); never "no edge". Score per arm / leaf, net after costs. A calibration gain is not money.
5. Every claim about code, data or the box in a handoff is read from the whole file or a fresh read, or marked unverified.

### W137.1 — ROUTER V2 POOLS THE NEW SPLITS (B-137)

```
W137.1 - PROOF / DEPTH - ROUTE THE NEW SPLIT CANDIDATES (PAM, ARCHIVE) THROUGH ROUTER V2'S POOLED EVIDENCE, SO SIMILAR LEAVES SHARE
DATA AND A LEAF CAN EARN AN ARM THIS SEASON - MODEL: Sonnet
PURPOSE: PROOF (leaves with an arm under router v2) + DEPTH D6 layer 3. Fable 11-16, I-1: "The evidence rate is the binding constraint
... Pooling ... is the only way the tree routes this season." Waves 135-136 added PAM and archive split candidates as separate splits;
each new split cuts the evidence thinner unless it's pooled.

0. Session start per CLAUDE.md. Read 04_EXECUTION/PROJECT_REVIEW_2026-11-16_FABLE.md, HYPOTHESIS_DOCTRINE.md's pooled routing rule
   (P(net > 0) >= 0.90 and node e-value >= 10), and find router v2 in code (grep "router v2", "pooled", "e_value"; likely
   decision_trees/shadow_route.py and decision_trees/evidence/). Read decision_trees/pam_splits.py and archive_splits.py (READ ONLY:
   137.3 and 137.5 own them).
1. Report from code: how router v2 pools today (hierarchy, prior, what a "node" is) and whether split candidates from filter_supply
   enter it.
2. Make candidate splits enter router v2 as children of their parent node, with partial pooling toward the parent (shrinkage), so a
   PAM or archive split only separates from its parent when its own evidence says so. No new statistics invented: use router v2's
   existing posterior + e-process. Behind the existing flags (PM_PAM_SPLITS / PM_ARCHIVE_SPLITS off = today's behaviour exactly;
   prove it on a fixed fixture).
3. Power calendar: for the NBA game cells, the earliest date a pooled split could reach the routing rule at today's evidence rate,
   vs unpooled. Write it into the PREREG of each split it touches as a dated note (no parameter changes).
4. Tests; merge on green.
5. Handoff: how pooling works now (one paragraph), the flag-off proof, the power calendar table, what you did NOT verify.
END OF BLOCK W137.1
```

### W137.2 — LAYER-1 COVERAGE: THE NBA ENGINE PRICES THE CELLS THAT HAVE NO FORECAST (B-138)

```
W137.2 - ENGINE - EVERY REGISTERED NBA CELL THE ENGINE CAN PRICE GETS A SIMULATED PROBABILITY (LAYER 1), SO IT CAN BE WIRED END TO END -
MODEL: Sonnet
PURPOSE: DEPTH D6 NBA (19 / 129 wired; NBA 7 / 28) + D4 NBA (whole board from one engine). Fable I-7: "Most registered cells have no
simulated probability on the box at all. D6 will plateau near ~30 until engines price the remaining families." One sport per wave, NBA
first.

0. Session start per CLAUDE.md. Read the latest d6_read result (04_EXECUTION/BOX_TASKS/results/20261201T0133Z_d6_read.md: the
   unwired_cause section), market_type_registry.py (NBA cells), and nba_engine/ (which families the game simulation prices today).
1. List every NBA cell whose unwired cause is layer 1 (no simulated probability), with its family and band.
2. For each family the engine's game draws can already price (team totals by band, alternate spreads / totals, quarters / halves if
   drawn), add the pricing from the SAME game draws (one engine, one simulation: correlations kept). Don't fit anything new; a
   family that needs a new model is listed as a gap, not built.
3. Shadow only, flag OFF (PM_NBA_LAYER1_WIDE). Flag-off proof. Measure peak memory on a full slate locally (box limit: the NBA T3
   runners were just cut to 28 / 89 MB). Report it.
4. Tests; merge on green. Report the cells that become layer-1 complete when the flag is on.
5. Handoff: cells newly priced (by family / band), families left as gaps (why), memory, expected D6 NBA once on, what you did NOT verify.
END OF BLOCK W137.2
```

### W137.3 — CONNECTOR: NHL PAM INTO THE NHL TREES (B-139)

```
W137.3 - CONNECTOR - NHL PAM ARCHETYPES (W136.2) BECOME CANDIDATE SPLITS FOR NHL CELLS THROUGH THE STANDARD PAM ADAPTER, FLAG OFF -
MODEL: Sonnet
PURPOSE: DEPTH D5(b) NHL + cohesion (WINDOW_RULES 25: the asset registry shows NHL PAM loadable but used by no tree). Operator: PAM is
"piped into every engine".

0. Session start per CLAUDE.md. Read decision_trees/pam_splits.py (PAM_CELLS, load_pit), the NHL PAM records + H-DEPTH-PAM-8's
   PREREG (12_EXPLORATORY/pam_nhl/), the NHL cells in market_type_registry.py, and ASSET_REGISTRY.toml's pam_nhl_pit_archetypes entry.
1. Add NHL to PAM_CELLS: the splits H-DEPTH-PAM-8 pre-registered (e.g. goalie archetype x opponent shot-danger mix) on the NHL cells it
   names (totals / team totals / puck line), point in time. Nothing else: no new split that isn't pre-registered.
2. Flag PM_PAM_SPLITS stays OFF; prove NHL routing is unchanged with it off (fixed fixture).
3. Update the asset registry entry (consumer, reaches_tree, notes) in the same PR; the registry check must stay green.
4. Tests; merge on green.
5. Handoff: NHL cells that now take PAM candidates, flag-off proof, registry diff, what you did NOT verify.
END OF BLOCK W137.3
```

### W137.4 — QUANT: SIZE THE PRIZE PER CELL FROM REAL FILLS (B-140)

```
W137.4 - QUANT - FOR EVERY CELL WITH DEMO FILLS, $ / DAY AT $1K / $10K / $100K BANKROLL = FILLABLE SIZE x NET PER FILLED CONTRACT AFTER
FEES, WITH INTERVALS, TO RANK WHICH CELLS TO WIRE AND SWITCH ON FIRST - MODEL: Sonnet
PURPOSE: EXECUTION E2 + PROOF (G6 path). Fable I-2: "The prize has never been sized ... It decides which cells deserve wiring first." The
capacity table (12_EXPLORATORY/capacity/, 11-20) predates the complete fill join.

0. Session start per CLAUDE.md. Read 12_EXPLORATORY/capacity/ (RESULT.md, ceiling.json), the latest fill_join_read result,
   scripts/distance_to_optimum.py's E rows (#652) and the fee schedule the fill join uses.
1. Per cell (sport x family x band) and per arm: n filled, net per filled contract after fees with a 90% interval, fill rate, and the
   fillable size per order seen in the book at placement (from ledgers; if size isn't logged, say so and use the capacity table's
   estimate, labelled).
2. $ / day = orders per day x fill rate x fillable size x net per contract, at three bankrolls, capped by fillable size, never by a
   real-money constant (GG-1935). Intervals throughout. No verdict: descriptive; H-EXEC-4 and pre-registered looks judge.
3. Output scripts/prize_sizing.py + 12_EXPLORATORY/capacity/PRIZE_<date>.md: a ranked table, top 15 cells with intervals, and the cells
   whose interval is wholly below zero (routing candidates, not stops).
4. Tests on fixtures; merge on green.
5. Handoff: the ranked table, the cells it says to wire / switch on first, the assumptions, what you did NOT verify.
END OF BLOCK W137.4
```

### W137.5 — CONNECTOR: MUSE'S GOALIE AND REFEREE DATA INTO THE NHL TREES (B-134)

```
W137.5 - CONNECTOR - VENDOR MUSE'S NHL GOALIE-CONFIRMATION AND REFEREE-CREW FILES AT A PINNED ARCHIVE SHA, POINT IN TIME, AS CANDIDATE
SPLITS FOR NHL CELLS (FLAG OFF) - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NHL (confirmed-starter leaves 0 -> n) + cohesion (Muse's second connector; WINDOW_RULES 25). B-134: "confirmed-
starter leaves 0 until Muse files land". Muse has saved through the API since 11-30 (archive master 6ee85a49+).

0. Session start per CLAUDE.md. Read the archive through the gh API only (never clone it whole). Read scripts/archive_intake.py and
   decision_trees/archive_splits.py (W136.1, the pattern), B-134 in ROLLING_BACKLOG.md and the NHL cells.
1. Find Muse's NHL goalie-confirmation snapshots and referee-crew files (DONE, validator clean). Vendor them at a pinned archive SHA
   with a manifest (SHA, files, sizes, sha256), under 20 MB total, no file over 5 MB. Point in time: a game sees a goalie confirmation
   only if its timestamp is before the decision time.
2. Offer them as candidate splits for NHL cells via archive_splits.py (e.g. confirmed starter vs projected, crew penalty rate), behind
   PM_ARCHIVE_SPLITS default OFF; flag-off proof.
3. Pre-register (12_EXPLORATORY/archive_intake/PREREG_NHL.md + HYPOTHESIS_DOCTRINE row, same PR): forward 2026-27 rows only, per
   leaf, per arm, net after costs, judged n from variance. Asset registry entry with its consumer, same PR.
4. Tests; merge on green.
5. Handoff: files vendored (SHA, size), splits offered per NHL cell, PREREG + judged n, registry diff, what you did NOT verify.
END OF BLOCK W137.5
```


---

:42 PT (approval stands, 0 of 5 installed):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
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

