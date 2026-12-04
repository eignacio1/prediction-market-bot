# Active queue — the only prompt file to read

> **SW-10 · Wave 142 (12-04 09:10 PT): six Sonnet blocks, 142.1-142.6, five pillar + one plumbing, all independent, all runnable now. Wave 141 closed. Box memory GREEN; the window runs the GREEN read, the five approved installs and the 141 switches after today's 18:17Z combo RFQ run (GG-2042 was a probe artifact). Muse dark to 12-07.**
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

## ▶ NOW — WAVE 142 · SW-10 · six Sonnet blocks, 142.1-142.6 (operator 12-04 08:30 PT: "let's run 4 this time"; 08:58 PT after the usage reset: "Give me 2 more blocks to send in this wave")

**Pillar count (W81): five pillar (142.1-142.3, 142.5, 142.6), one plumbing (142.4).**

**Wave 141 result (verified on GitHub 12-04 08:45 PT):**
- 141.1 (#684): the three logging switches are in demo_fill.env, OFF, proven order-identical. NBA PAM / archive leaves would log only
  `unknown`: no NBA provider (GG-2046). The props shadow doesn't load demo_fill.env (GG-2047).
- 141.2 (#683 #688): leaf-map challenger LEAF-MAP-V2-FWD in shadow (900 leaves, 0 armed yet). D6 layer-5 what-if: 23 → 31 counting
  games, 23 → 0 counting net. **That's your decision, below.**
- 141.3 (#682): NBA rest / 3-in-4 density pre-registered as logged split S6 (EXP-NBADEPTH-002).
- 141.4 (#689): NFL engine v3 challenger rows (conditioned, neutral and board_v2 in one row), flag OFF. Its matchup book stops at
  11-10 (GG-2044).
- 141.5 (#687): placement brief: **don't switch H-EXEC-5 as built.** Its extra fills net -8.6c once crossing is paid, and the
  earliest-arm dates don't move. Look 2 then reads clean.
- 141.6 (#686, parked draft): fill-cache keyed store (fixture peak 42 → 5 MB). It needs a migration plan. Memory is GREEN, so it waits.
- 141.7 (#685 to #697): API-NBA built and deployed, key on the box, 14 missed games cached. Proof: 4 of 1,000 values off by one; the block
  recommends accepting. Switch not flipped yet.
- Box read 12-04 13:40Z: **memory GREEN** (every hour since the fix ≥ 288 MB, 0 OOM). The "silent" NBA combo RFQ (GG-2042) is a
  **probe false positive**: the job runs once a day at 18:17Z, and the probe's 12 h window flags it SILENT whenever it's read between
  ~07:30Z and 18:17Z (W83). The window runs the GREEN read, the installs and the 141 switches after today's 18:17Z run.

**Pre-flight (WINDOW_RULES 26 + strategic audit, 12-04 09:00 PT: "send with fixes", all acted on).**
- What binds is the evidence rate, and the installs and switches move it. Those are a window step today, not a block.
- BREADTH has been flat since 11-29 (B1 72 / 129) while NFL has 12 unbuilt cells in mid-season. 142.1 builds the ones that need no
  in-play feed: same-game combos (the pot of gold) and passing yards T1.
- 142.3 must not touch anything Look 2 counts. The rebuilt matchup book is a separate dated file only v3 reads, built off the box.
- 142.4's NHL fill question is cut: the window reads it from the fill join itself (family x arm x side, NBA team totals as control).
  Its slot goes to the silent-arm probe fix and the data-source registry.
- Error repeated and logged: I relayed GG-2042's unverified "arm is down" to you as fact (W83, same as W82).
- Left out: NHL goalie / ref vendoring (B-134; Muse is back Monday), the 141.6 migration, NFL withholding (after Look 2, D3).

**Why these blocks / what they move:**
- 142.1 (B-164): BREADTH B1 / B4 NFL: same-game combos (pot of gold) and passing yards T1 logging as shadow.
- 142.2 (B-162): D5(b) NBA: PAM, your matrix, logs real leaves on NBA rows.
- 142.3 (B-163): D1 / D4 NFL: v3 conditions on current matchups for Sunday 12-06.
- 142.4 (B-161): plumbing: silent-arm probes that match each job's schedule, plus the data-source guardrails.

**Surface:** 0. **Dependencies: none.**

**File owners (no overlap):**
- **142.1:** `scripts/nfl_combo_shadow.py`, the NFL passing-yards T1 shadow path, their registry cells, new
  `12_EXPLORATORY/nfl_breadth/`.
- **142.2:** new `decision_trees/pam_inputs_nba.py` (or the NBA branch of `pam_inputs.py`), `decision_trees/filter_supply.py` (NBA
  provider wiring only), `scripts/run_nba_engine_props_shadow.py` (env loading only, GG-2047).
- **142.3:** a new dated matchup book that only the v3 challenger reads, `nflverse`-built in
  `.github/workflows/nfl_event_store.yml` (off the box), v3's loader, new `12_EXPLORATORY/nfl_matchup_refresh/`. Read only:
  `nfl_team_games.csv`, `filter_supply.py`, `scripts/nfl_build_snapshots.py` on the box.
- **142.4:** `pregame_shadow/silent_arms.py`, new `02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml`, `scripts/data_sources.py` and their tests.
- **142.5:** `decision_trees/coverage.py` (d6 rules), `scripts/d6_read.py` (except `passyds_t1_rows`, 142.1's), `scripts/distance_to_optimum.py`
  (D6 row) and their tests.
- **142.6:** `scripts/run_nfl_inplay_shadow.py`, a new `c1_signal_ingestion/apisports_nfl.py`, the eight NFL T4 / T5 registry cells, new
  `12_EXPLORATORY/nfl_inplay_apisports/`, `deploy/demo_fill.env` (PM_NFL_INPLAY_SOURCE line only).
- **Nobody edits `scripts/box_tasks.py`.** Reader baselines: no additions (use the
  `ledger-read-ok` note). Needs-your-decision lines go in handoffs.

**Wave 142 common rules:** the Wave 141 rules hold. Read COMMON_RULES_W130 and these. Pre-registration before any scored row. Kelly 0.
Never "no edge". D1: no routing around a site's block. Switch lines ship OFF and the window turns them on. Push the branch and open the
PR early. Docs Guard green on your merge commit.

### W142.1 — BREADTH: NFL SAME-GAME COMBOS (POT OF GOLD) AND PASSING YARDS T1 IN SHADOW (GG-2045, B-164)

```
W142.1 - BREADTH B1 / B4 + POT OF GOLD - NFL HAS 12 REGISTERED, UNBUILT CELLS IN MID-SEASON. BUILD THE FOUR THAT NEED NO IN-PLAY FEED:
NFL_SAME_GAME_COMBO T1 / T2 / T3 AND NFL_PLAYER_PASS_YDS T1, AS SHADOW (NO ORDERS) - MODEL: Sonnet
PURPOSE: BREADTH (B1 72 / 129 flat since 11-29) and the pot-of-gold arm in its first retail-flow market class ("beating buddy off his
phone placing parlays, that's the first step", operator 10-16). nfl_combo_shadow.py exists, is paused pending an install, and its
schedule path doesn't exist on the box (GG-2045). NFL combos priced at 3.2% on the 11-29 replay.

0. Session start per CLAUDE.md. Read GG-2045, the W110 / W133 combo handoffs, nfl_combo_shadow.py, the NBA combo shadow (the working
   pattern), market_type_registry.py (the four cells), the passing-yards pre-kickoff snapshot (W81.3) and the NFL QB challenger, and
   RUNTIME_REGISTRY's NFL combo entry (paused).
1. Pre-register each cell before its first row (PREREG + HYPOTHESIS_DOCTRINE row): population, test, judged n, modal outcome.
2. Fix GG-2045 (read the schedule from the store the box has: exp_output/NFL/cache_w47/schedule_extended.parquet or the nflverse
   schedule). Run the combo shadow on the 12-06 slate inputs locally: rows per game, memory.
3. Passing yards T1: build the cell from what exists (the QB challenger / passing-yards snapshot paths), logging only.
4. Switching on: if a cron is needed, write the exact install task name (`nfl_combo_shadow_install` or the existing one) for the
   operator in the handoff; don't file it. Flip the registry cells to SHADOW only when their rows can be written.
5. Tests; merge on green; deploy_truth_read. Handoff: cells built, the PREREGs, the install name, memory, "not verified until a live
   game" (12-06), what you did NOT verify.
END OF BLOCK W142.1
```

### W142.2 — PAM ON NBA ROWS: THE NBA PROVIDER (GG-2046, GG-2047, B-162)

```
W142.2 - D5(b) NBA - THE NBA PAM (H-DEPTH-PAM-7) AND ARCHIVE (H-DEPTH-ARCH-1) SPLITS LOG ONLY `unknown` BECAUSE NO NBA ROSTER / ROTATION
PROVIDER IS WIRED; BUILD IT, POINT IN TIME, SO NBA ROWS CARRY REAL LEAVES WHEN THE WINDOW TURNS THE SWITCHES ON - MODEL: Sonnet
PURPOSE: DEPTH D5(b) NBA. PAM is the operator's matrix, "piped into every engine" (CLAUDE.md), and today it reaches no NBA tree. NHL has a
provider (W138.2); NBA doesn't.

0. Session start per CLAUDE.md. Read GG-2046, GG-2047, the W141.1 and W138.2 handoffs, decision_trees/pam_inputs.py (NHL provider),
   filter_supply.py (pam_inputs call sites), pam_splits.py (NBA PAM_CELLS, inputs it needs), H-DEPTH-PAM-7 and H-DEPTH-ARCH-1 PREREGs,
   and the NBA player store (players_2027.json, API-NBA rows from W141.7 once switched).
1. What the NBA PAM / archive splits need per row (player ids, expected rotation, minutes weights) and where it can come from point in
   time: the last N games' minutes from the player store, strictly before tip. Expected, not confirmed; labelled.
2. Build the provider for NBA rows (None for other sports), loaded lazily, only when the switches are on. Measure RSS per routing
   process. Fixture test: share of NBA rows with a known PAM leaf.
3. GG-2047: make run_nba_engine_props_shadow load only the three PM_* logging keys from deploy/demo_fill.env (it also carries ARM_ORDERS
   and ARM_BOOK_CAPS, which must not reach this runner), with a test that its order path stays None. If it needs crontab, write the
   install name in the handoff.
4. Order-identical proof with switches on vs off. Tests; merge on green; deploy_truth_read.
5. Handoff: share of NBA rows with known PAM / archive leaves (fixture), the RSS, what you did NOT verify.
END OF BLOCK W142.2
```

### W142.3 — NFL: CURRENT MATCHUPS FOR ENGINE V3, WITHOUT TOUCHING WHAT LOOK 2 COUNTS (GG-2044, B-163)

```
W142.3 - D1 / D4 NFL - THE NFL MATCHUP BOOK STOPS AT 11-10. BUILD A SEPARATE, DATED, POINT-IN-TIME BOOK FROM NFLVERSE OFF THE BOX THAT ONLY
THE V3 CHALLENGER READS, READY FOR SUNDAY 12-06; LEAVE THE LIVE BOOK AND THE ROUTER UNTOUCHED UNTIL LOOK 2 - MODEL: Sonnet
PURPOSE: DEPTH D1 (matchup is a factor class v3 conditions on) and D4 NFL. The live nfl_team_games.csv feeds router and arm-order rows
(filter_supply.nfl_adapter); changing it before Look 2 (12-08 10:00Z) would contaminate H-EXEC-4 (GG-2044).

0. Session start per CLAUDE.md. Read GG-2044, the W141.4 and W136.3 handoffs, board_v3.py (matchup inputs), scripts/nfl_build_snapshots.py,
   .github/workflows/nfl_event_store.yml, EXP-NFLD1-001's PREREG, nfl_event_store.py (nflverse sources, CC-BY-4.0).
1. Build the book in the existing weekly workflow (.github/workflows/nfl_event_store.yml, off the box, workflow_dispatch). Never on the
   box: the pregame T1 `--refresh` path reads 2022-now play-by-play and doesn't fit 1 GB. Each week's values are stamped with the week they
   were known; a game is only priced from weeks before it. Write it as a new dated file (for example data/nfl/matchup_book_v3/
   <week>.parquet) committed or published the way the workflow already publishes.
2. Point only v3's loader at it. nfl_team_games.csv and filter_supply.py stay untouched (a line for the operator: switch the live book
   after Look 2).
3. Proof: rebuilt weeks ≤ 9 equal the old snapshot, or a list of differences with causes. Replay v3 on the 12-06 slate with the new book
   (flag OFF on the box; the window switches it).
4. Tests; merge on green. Handoff: weeks covered, the equality proof, the publish path, the post-Look-2 operator line, "not verified until
   a live game" (12-06), what you did NOT verify.
END OF BLOCK W142.3
```

### W142.4 — PROBES THAT MATCH EACH JOB'S SCHEDULE, AND THE DATA-SOURCE REGISTRY (GG-2042, B-161)

```
W142.4 - PLUMBING - (1) SILENT-ARM PROBES FLAG ONCE-A-DAY JOBS AS SILENT FOR MOST OF THE DAY (GG-2042: COMBO RFQ RUNS 18:17Z, PROBE WINDOW
12 H, SO "SILENT" FROM ~07:30Z TO 18:17Z), WHICH BLOCKED THE INSTALL GATE TWICE. MAKE EVERY PROBE'S WINDOW FOLLOW ITS JOB'S SCHEDULE. (2) THE
DATA-SOURCE REGISTRY - MODEL: Sonnet
PURPOSE: PLUMBING (one slot, W81). A false alarm that refuses installs costs the evidence rate directly. The registry is the guardrail the
ESPN block showed was missing (operator 12-03).

0. Session start per CLAUDE.md. Read GG-2042, silent_arms.py (ArmSpec window_h / lead_h), deploy/cron.* schedules, RUNTIME_REGISTRY.toml
   (alarm hours), the install gate's silent-arm check.
1. Probes: derive each ArmSpec's window from its cron schedule (or RUNTIME_REGISTRY's alarm), so a job is SILENT only when a scheduled
   run should have written and didn't. Test with combo RFQ at 13:40Z (not silent) and after a missed 18:17Z run (silent). A sweep: list
   every probe whose window disagrees with its schedule today.
2. Registry: 02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml. One entry per external host the bot calls (grep src/ scripts/ .github/): what it
   feeds, terms (URL, or "not read"), calls per day measured from code / cron, the budget, the second source, or
   `single_point_of_failure = true`. scripts/data_sources.py --check fails CI when a host in code has no entry.
3. Tests; merge on green; deploy_truth_read. Handoff: probes corrected, the SPOF list in plain English for the operator, what you did
   NOT verify.
END OF BLOCK W142.4
```

### W142.5 — D6 COUNTED BY PROFIT (DECISION D6, B-165)

```
W142.5 - PROOF / D6 - D6 LAYER 5 COUNTS A CELL ONLY ON MEASURED NET AFTER COSTS PER LEAF (THEORETICAL FROM SHADOW ROWS UNTIL FILLS REPLACE
IT, LABELLED), NEVER ON GAMES LOGGED; MAKE THE CODE, THE BOX READER AND THE DISTANCE TABLE SAY SO - MODEL: Sonnet (added 12-04 08:58 PT)
PURPOSE: PROOF and an honest D6. Operator 12-04 08:39 PT: "Always count by profit (theoretic at this point since we're shadow logging)"
(DECISION_LOG SW-10 D6, DOCTRINE §7). Today coverage.d6_layers counts games for layer 5 (W140.3 / W141.2: 23 → 31 by games, 23 → 0 by net).

0. Session start per CLAUDE.md. Read DOCTRINE §7's new line, DECISION_LOG SW-10 D6, the W140.3 and W141.2 handoffs (layer-5 what-ifs),
   decision_trees/coverage.py (d6_layers, layer-5 rule), scripts/d6_read.py, scripts/distance_to_optimum.py (D6 row), and how per-leaf
   net is computed today (evidence/weekly.py, quant/retro_route.py arm_nets).
1. Layer 5 = the cell has at least one non-NO_BET leaf whose held-out net per arm after costs is > 0 (point estimate), with its lower
   bound shown. Theoretical basis: the frozen map's held-out test_mean / test_lo / test_hi (LEAF-MAP-FWD's forward shadow rows are its
   frozen population, and its PREREG forbids peeking before 15 forward games per leaf, so forward rows count only for leaves it has
   judged). Fills basis: none published per leaf before H-EXEC-4's Look 2 (12-08). Report three counts per sport: games-logged (today's
   rule), scored, profitable. Games logged never passes.
2. Change coverage.d6_layers and d6_read.py to that rule, reusing d6_read's ledger_rows / box_evidence (no new whole-log reader). Leave
   d6_read.passyds_t1_rows alone (142.1's), and keep parse_box_d6 reading older results without the basis field. The distance table's D6
   row shows the wired count, the layer-5 basis and the date. A dated note in CLAUDE.md's pillar table is the window's job: put the text in your handoff.
3. Before / after on fixtures, and the expected box count. Tests; merge on green. The window reads d6 on the box after deploy.
4. Handoff: the rule, the before / after count, which cells are theoretical vs fills, what you did NOT verify.
END OF BLOCK W142.5
```

### W142.6 — NFL IN-PLAY: DOES API-SPORTS' LIVE SCOREBOARD FIT 100 CALLS A DAY? (GG-2037, B-166)

```
W142.6 - BREADTH B1 NFL - EIGHT NFL CELLS (SPREAD / TOTAL / MONEYLINE / TEAM TOTAL x T4 IN-PLAY, T5 LATE GAME) ARE UNBUILT, AND THE INSTALLED
NFL IN-PLAY PRICER LOGS BLIND SINCE ESPN'S BLOCK (W140.1). MEASURE WHETHER API-SPORTS' AMERICAN-FOOTBALL SCOREBOARD (THE OPERATOR'S ACCOUNT,
100 / DAY) CAN FEED IT, AND WIRE IT BEHIND A FLAG FOR SUNDAY 12-06 IF IT FITS - MODEL: Sonnet (added 12-04 08:58 PT)
PURPOSE: BREADTH B1 / B3 (T4 / T5 for NFL) and data roots (GG-2037 option b). One scoreboard call returns every live game, so the budget
question is cadence, not game count.

0. Session start per CLAUDE.md. Read GG-2037, the W140.1 and W141.7 handoffs (API-Sports key in /opt/prediction-market-bot/.env as
   API_SPORTS_KEY; pacing and budget pattern), scripts/run_nfl_inplay_shadow.py, its RUNTIME_REGISTRY entry (live, logs BLIND),
   DECISION_LOG SW-10 D1 / D5, market_type_registry.py (the eight NFL T4 / T5 cells).
1. Fit: what one API-Sports american-football call returns for live games (score, clock, quarter, possession if present) and its
   latency vs real time, from a past game's data if live isn't available. Budget: Sunday's slate (~11 h, up to 13 games) at one
   all-games call every N minutes. Choose N so the day stays ≤ 80 of 100, and say what T4 (every minute matters) vs T5 (last quarter)
   can do at that N.
2. If T5 fits: wire the scoreboard into run_nfl_inplay_shadow.py behind PM_NFL_INPLAY_SOURCE (default stays blind, so nothing changes
   until the window flips it), with a daily call counter and a hard stop at 90. Point in time: each row stamps the scoreboard's own
   update time and our receipt time. If it doesn't fit, say what would (cadence, cells) and stop.
3. Pre-register the T5 cells before any row (PREREG + HYPOTHESIS_DOCTRINE). Registry cells flip to SHADOW only when rows can be written.
   Orders: none. These are shadow cells.
4. Tests (mocked HTTP; no key in tests); merge on green; deploy_truth_read. Handoff: the fit numbers, the cadence chosen, cells built,
   "not verified until a live game" (12-06), what you did NOT verify.
END OF BLOCK W142.6
```

---

## Needs your decision

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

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

