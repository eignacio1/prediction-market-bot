# Active queue — the only prompt file to read

> **SW-10 · Wave 143 (12-04 11:30 PT): five Sonnet blocks, 143.1-143.5, four pillar + one plumbing, all independent, all runnable now. Wave 142 closed (142.5 vanished, re-issued as 143.1). Installed 12-04: props arm orders, NHL in-play. Disk gate (GG-2049) blocks the rest. Muse dark to 12-07.**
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

## ▶ NOW — WAVE 143 · SW-10 · five Sonnet blocks, 143.1-143.5 (operator 12-04 10:56 PT: "142 is finished - give me 5 to run in the next wave")

**Pillar count (W81): four pillar (143.1-143.4), one plumbing (143.5).**

**Wave 142 result (verified on GitHub 12-04 11:05 PT):**
- 142.1 (#699): **NFL passing yards T1 is SHADOW, rows live (B1 72 → 73).** NFL combos T1-T3 are pre-registered and band-tagged; GG-2045
  is fixed in code. They need `nfl_combo_shadow_install` (your approval by name, after a memory read).
- 142.2 (#702-#704): NBA rotation provider for the PAM / archive splits (GG-2046). The props runner loads only the three logging keys
  (GG-2047). An archive snapshot bug was fixed (GG-2048). Switches OFF.
- 142.3 (#700): a dated NFL matchup book (2022 to week 12), built off the box, read only by v3. Staleness on the 12-06 slate 3 weeks → 0.
- 142.4 (#698): silent probes follow their cron schedules (GG-2042 resolved, 3 of 26 probes were wrong). DATA_SOURCES.toml + a CI check.
- 142.5: **left nothing on GitHub** (no PR, handoff or branch), the second time a block has vanished (W139.2). Re-issued as 143.1.
- 142.6 (#701): NFL T5 in-play on API-Sports' scoreboard, flag-gated, 56 / 100 calls on a Sunday; T4 doesn't fit the free plan.
- Installs 12-04 18:48Z: **props arm orders and NHL in-play INSTALLED.** Three refused by the disk gate (GG-2049).

**Pre-flight (WINDOW_RULES 26 + strategic audit 12-04 11:20 PT: "send with fixes", all eight acted on).**
- Three premises were wrong: the NHL pricer only writes ARITH, whose cells are already SHADOW; the NBA combo shadow can only feed T3;
  disk read tasks already exist.
- EXECUTION has had no block since 141.5 on purpose: Look 2 is frozen until 12-08 10:00Z and H-EXEC-5 waits on it.
- The disk is a third pass (GG-670, W118.4, now GG-2049), so 143.5 targets the growth rate itself (W79). Breadth moves on the two installs that just landed (NHL
in-play cells, 143.3) and on running jobs whose cells were never registered as logging (NBA combos, 143.2). Depth: NBA usage now has
a box-score source (143.4). The D6 count by profit is re-issued (143.1). The disk is the one gate left on installs (143.5).

**Why these blocks / what they move:**
- 143.1 (B-165): PROOF / D6 honest count.
- 143.2 (B-167): BREADTH B1 / B4 + pot of gold. NBA same-game combo T3 as SHADOW from the combo shadow that already runs; T1 / T2
  only if their disk cost fits.
- 143.3 (B-168): BREADTH B1 / B3. NHL T5 (three cells) as a time-remaining slice of the in-play pricer installed today.
- 143.4 (B-169): D5(b) NBA. Rotation / usage change as a tested split, on API-NBA box scores.
- 143.5 (GG-2049): the disk, the last gate on three approved installs, NFL combos and pot-of-gold weekly.

**Surface:** 0 new crons / services. **Dependencies: none.**

**File owners (no overlap):**
- **143.1:** `decision_trees/coverage.py` (d6 rules), `scripts/d6_read.py` (except `passyds_t1_rows`), `scripts/distance_to_optimum.py`
  (D6 row) and their tests.
- **143.2:** `scripts/nba_combo_shadow.py`, its PREREGs, the three NBA_SAME_GAME_COMBO cells in `market_type_registry.py` (those lines only).
- **143.3:** the NHL in-play pricer script and its module, the NHL T4 / T5 cells in `market_type_registry.py` (those lines only), new
  `12_EXPLORATORY/nhl_inplay_cells/`.
- **143.4:** `decision_trees/filters/nba_depth.py` (new S7), `decision_trees/logging_switches.py` (LOGGING_KEYS: add PM_NBA_BOX_SOURCE),
  `c1_signal_ingestion/nba_apisports.py`, `scripts/nba_player_box_backfill.py`, `scripts/run_nba_engine_props_shadow.py` (its key
  comment), `decision_trees/filter_supply.py` (nba_depth_adapter only), `filter_splits.json` (new NBA entries, `kept: false`).
- **143.5:** the disk retention script and its config, the HELD-store writers' rotation, `RUNTIME_REGISTRY.toml` (status lines for
  run_props_arm_orders, nhl_inplay_shadow, run_disk_retention only), new `12_EXPLORATORY/box_disk/`. **Nobody edits box_tasks.py.**
- `market_type_registry.py` and `tests/test_pregame_shadow_framework.py` (the SHADOW count pin, ~line 275) are shared by 143.2 and 143.3:
  143.3 inserts after the NHL ARITH cells (~line 1085), 143.2 after the W142.6 NFL T5 comment. Whoever merges second rebases and sums
  the pin.

**Wave 143 common rules:** the Wave 142 rules hold. Read COMMON_RULES_W130 and these. Pre-registration before any scored row. Kelly 0.
Never "no edge". D1: no routing around a site's block. Switch lines ship OFF; the window turns them on. **Push your branch and open the
PR within your first 30 minutes and after every step**: two blocks have vanished without a trace (W139.2, W142.5). Docs Guard green on
your merge commit. Needs-your-decision lines go in handoffs.

### W143.1 — D6 COUNTED BY PROFIT (DECISION D6, B-165, RE-ISSUED)

```
W143.1 - PROOF / D6 - RE-ISSUED (W142.5 LEFT NOTHING ON GITHUB). D6 LAYER 5 PASSES A CELL ONLY WHEN A NON-NO_BET LEAF HAS HELD-OUT NET AFTER
COSTS > 0 (LOWER BOUND SHOWN), NEVER ON GAMES LOGGED; AND THE READER CREDITS THE PROPS ARM ORDERS INSTALLED 12-04 FOR LAYERS 2 / 7 WHERE
THEIR ROWS EXIST - MODEL: Sonnet
PURPOSE: PROOF and an honest D6. Operator 12-04 08:39 PT: "Always count by profit (theoretic at this point since we're shadow logging)"
(DECISION_LOG SW-10 D6, DOCTRINE §7). Today layer 5 counts games (coverage.py ~241: test_n_games >= MIN_HELD_GAMES).

0. Session start per CLAUDE.md. **Open your PR as a draft in the first 30 minutes.** Read DOCTRINE §7, DECISION_LOG SW-10 D6, the
   W140.3 / W141.2 handoffs (what-ifs), coverage.d6_layers, scripts/d6_read.py (ledger_rows, box_evidence, parse_box_d6),
   distance_to_optimum.py's D6 row, LEAF-MAP-FWD's PREREG (no peeking before 15 forward games per leaf), H-EXEC-4's PREREG.
1. Layer 5 rule: a non-NO_BET leaf with test_n_games >= MIN_HELD_GAMES (or its PREREG's judged n) AND held-out net after costs > 0,
   lower bound shown, labelled "theoretical" (DOCTRINE §7). A 2-game leaf with a positive mean never passes. Theoretical basis = the frozen map's
   test_mean / test_lo / test_hi; LEAF-MAP-FWD forward rows only for leaves it has judged; no per-leaf fill net published before Look
   2 (12-08). Report three counts per sport: games-logged, scored, profitable.
2. Props: the 12 NBA prop cells stop at layer 2 (no market state). The props arm orders installed 12-04 18:48Z log prices: credit them
   for layer 2 (and layer 7 when fills exist), reusing d6_read's readers (no new whole-log reader).
3. Leave passyds_t1_rows alone (142.1's); parse_box_d6 keeps reading older results. Before / after on fixtures (143.4 adds
   filter_splits entries that change layer 3, so take counts on fixtures). Tests; merge on green.
   The window reads d6 on the box after deploy.
4. Handoff: the rule, before / after counts (games / scored / profitable), the props credit, the CLAUDE.md dated note text for the
   window, what you did NOT verify.
END OF BLOCK W143.1
```

### W143.2 — POT OF GOLD: NBA SAME-GAME COMBO T3 AS SHADOW, T1 / T2 IF THE DISK ALLOWS (B-167)

```
W143.2 - BREADTH B1 / B4 + POT OF GOLD - THE NBA COMBO SHADOW WRITES ROWS HOURLY (:41) INSIDE WINDOW_MIN = (0, 180) MINUTES TO TIP, WHICH IS
THE T3 BAND (15-60 MIN). PRE-REGISTER AND FLIP NBA_SAME_GAME_COMBO|T3 TO SHADOW; FOR T1 (12-48 H) / T2 (4-8 H) MEASURE THE MB / DAY A WIDER
WINDOW WOULD ADD AND BUILD THEM ONLY IF IT FITS THE DISK GATE - MODEL: Sonnet
PURPOSE: BREADTH (B1) and the pot-of-gold arm counted where it already logs (DOCTRINE §6).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the W142.1 handoff (NFL combo band-tagging), nba_combo_shadow.py
   (WINDOW_MIN), band_for_horizon, EXP-COMBO-001 and EXP-POTEVID-001 PREREGs, market_type_registry.py, GG-2049 (disk gate math).
1. T3: PREREG (population forward from its commit) and HYPOTHESIS_DOCTRINE row; band-tag new rows append-only (a derived band on read
   for history); flip NBA_SAME_GAME_COMBO|T3 to SHADOW when tagged rows exist. EXP-COMBO-001's frozen T-120 / T-30 rows stay
   byte-identical.
2. T1 / T2: measure the extra MB / day of widening the window (local replay on a real slate). Build them, flag OFF, only if
   74% + 30 x (today's rate + the extra) stays within the gate; else write the number and leave them NOT_IMPLEMENTED.
3. Registry: insert after the W142.6 NFL T5 comment; the SHADOW count pin is shared with 143.3 (rebase and sum).
4. Tests; merge on green. Handoff: rows per band, PREREGs, B1 change, the T1 / T2 MB / day, what you did NOT verify.
END OF BLOCK W143.2
```

### W143.3 — NHL T5: THE LATE-GAME SLICE OF THE IN-PLAY PRICER (B-168)

```
W143.3 - BREADTH B1 / B3 NHL - nhl_inplay_shadow.py WRITES ONLY BAND "T4NHL-ARITH", AND THOSE THREE CELLS ARE ALREADY SHADOW
(EXP-NHLINPLAY-001). THE NINE UNBUILT NHL CELLS ARE T4 (COARSE), T4NHL-FLOW AND T5. BUILD THE THREE T5 CELLS AS A TIME-REMAINING SLICE;
FLOW ONLY WITH A REAL FLOW ADJUSTMENT (AN IDENTITY COPY WOULD INFLATE B1) - MODEL: Sonnet
PURPOSE: BREADTH (NHL T5) on the pricer installed 12-04 18:49Z. First puck tonight: 12-05 00:00Z.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read nhl_inplay_shadow.py, EXP-NHLINPLAY-001's PREREG, the install result
   (results/20261204T184836Z_nhl_inplay_install.md), market_type_registry.py (~1085), band definitions for T5, silent_arms.py
   (schedule-aware probes, W142.4), DATA_SOURCES.toml's NHL entry.
1. PREREG the T5 cells (population: rows in the final-period / time-remaining window T5 defines; test; judged n; modal outcome) before any
   scored row.
2. Tag the pricer's rows that fall in T5's window as the T5 cells, append-only; ARITH rows and EXP-NHLINPLAY-001's population stay
   byte-identical (fixture proof). A probe per new arm.
3. Flip the three T5 cells to SHADOW when tagged rows exist; tonight's first puck may land after your merge, so the flip can go in the
   handoff for the window. T4 coarse and FLOW stay NOT_IMPLEMENTED with the reason, unless you build a real flow adjustment.
4. Registry: insert after the NHL ARITH cells; the SHADOW count pin is shared with 143.2 (rebase and sum). Tests; merge on green;
   deploy_truth_read. Handoff: cells built, rows, B1 / B3 change, what you did NOT verify.
END OF BLOCK W143.3
```

### W143.4 — NBA DEPTH: ROTATION / USAGE CHANGE AS A TESTED SPLIT, ON API-NBA BOX SCORES (B-169)

```
W143.4 - D5(b) NBA - MAKE "WHO IS ACTUALLY PLAYING TONIGHT VS LAST 10 GAMES" (ROTATION / USAGE CHANGE: A TOP-ROTATION PLAYER OUT, MINUTES
SHIFT) A PRE-REGISTERED, LOGGED SPLIT (S7) IN THE NBA GAME TREES, AND MAKE PM_NBA_BOX_SOURCE REACH THE JOBS THAT READ BOX SCORES - MODEL:
Sonnet
PURPOSE: DEPTH D5(b) NBA (personnel / availability: aggregated → applied). It waited on box scores (GG-2036); API-NBA (D5) and the 142.2
rotation provider now exist.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the W141.3 (S6), W142.2 (nba_pam_inputs rotation) and W141.7
   (API-NBA, budget) handoffs, filters/nba_depth.py, logging_switches.py, nba_apisports.py, SEATS/nba.toml, HYPOTHESIS_DOCTRINE NBA rows.
1. PM_NBA_BOX_SOURCE: add it to logging_switches.py's LOGGING_KEYS; make nba_player_box_backfill.py call load_logging_switches (its
   cron doesn't source demo_fill.env); update the props runner's "ONLY three keys" comment. Line shipped commented, OFF. Prove: on →
   API-NBA appends; off → unchanged. The window flips it only with the equality proof EQUAL (or a DECISION_LOG line accepting the
   off-by-one), after checking the Look 2 population.
2. S7: pre-register (population, leaves, test, judged n, modal outcome) before any scored row. Leaves from point-in-time data only:
   the expected rotation (142.2) vs tonight's known availability where a permitted source gives it, else "unknown" (counted, not
   scored). Built in nba_depth.py, logged via the existing NBA depth path, `kept: false`, orders byte-identical.
3. Tests; merge on green. Handoff: the D5(b) NBA table before / after, the PREREG, the switch path proof, what you did NOT verify.
END OF BLOCK W143.4
```

### W143.5 — THE DISK: CUT THE GROWTH RATE TO ≤ 0.2 %/DAY (GG-2049, THIRD PASS)

```
W143.5 - PLUMBING (ROOT CAUSE, W79) - BOX DISK 74%, +0.50 %/DAY; THE INSTALL GATE NEEDS 74 + 30 x RATE ≤ 80, SO THE RATE MUST GET TO
≤ 0.2 %/DAY. THIRD PASS AT THE DISK (GG-670, W118.4, NOW GG-2049): CUT THE GROWTH AT ITS WRITERS, NOT A ONE-TIME CLEANUP, WITHOUT LOSING ONE
APPEND-ONLY ROW, AND FIX THREE STALE REGISTRY LINES - MODEL: Sonnet
PURPOSE: PLUMBING (the one slot): the last gate on three approved installs, NFL combos and pot-of-gold weekly.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2049, GG-670, the W118.4 / W119.4 handoffs, DECISION_LOG ~3613
   (retention installed 11-18), the gate's projection code, and the newest disk_read / disk_retention_readback results (existing
   read-only tasks; don't touch box_tasks.py).
1. Rate by writer: MB / day per store from the writers (PREGAME_SHADOW, logs/ride_board ~1.1 GB, arm_orders, others), not a df delta
   that includes a one-time cut.
2. Cut the rate: rotation and compression of what each writer produces, retention for logs and regenerable caches. Compress nothing
   Look 2 reads before 12-08 10:00Z. Ledgers: compress closed months only with a per-reader proof, never delete a row. Root config or
   crontab changes: name the install task for the operator.
3. RUNTIME_REGISTRY: run_props_arm_orders, nhl_inplay_shadow and run_disk_retention say `paused` but run (B-135 / GG-2013): set them
   live, so their alarms can fire.
4. The new rate and projection with the gate's own formula. Tests; merge on green; deploy_truth_read. Handoff: rate by writer before /
   after, the projection, what changed, what you did NOT verify.
END OF BLOCK W143.5
```

---

## Needs your decision

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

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

