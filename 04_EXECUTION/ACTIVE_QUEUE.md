# Active queue — the only prompt file to read

> **SW-10 · Wave 140 (12-03 19:00 PT): four Sonnet blocks, 140.1-140.4, all independent, all runnable the moment they're pasted. Wave 139 closed; every NBA arm logging again (silent_arms 12-04 02:39Z). Box GREEN read #2 12-04 05:40 PT gates the five approved installs + pot-of-gold weekly (D4). Muse dark to 12-07.**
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

## ▶ NOW — WAVE 140 · SW-10 · four Sonnet blocks, 140.1-140.4 (operator 12-03 18:38 PT: "139 has finished - confirm receipt then set up next wave. 4 this wave")

**Wave 139 result (verified on GitHub 12-03 18:45 PT):**
- 139.1 (#672 #675 #676): NBA tip times now come from a vendored schedule, with no ESPN workaround (D1). The real killer of C2 / S / PAM5
  was a non-atomic box.json rewrite (GG-2035), fixed. ESPN dependents are inventoried as GG-2036 to GG-2041.
  **silent_arms 12-04 02:39Z: every NBA arm is OK again**: EXP-047, C2, S, combo shadow, combo RFQ.
- 139.3 (#674): `-m` jobs are named. The calibration report and the NBA engine jobs were holding whole logs / two days of quotes; both
  now stream. Not yet proven: 9 of 20 hours since the morning read dipped under 250 MB, before this fix. The detector can't see readers
  whose path is a parameter (GG-2034).
- 139.4 (#673): the living tree is at the bottom of /visual: 129 cells, 10 roots, 7 rings, +5 MB.
- **139.2 left nothing on GitHub** (no PR, branch or handoff). GG-2022 is still open, so it is re-issued as 140.3.
- Installs: not filed. The arms are back, but memory dipped below the floor during the day. The window does the GREEN read after
  tonight's slate, then files the five approved installs and `evidence_weekly_install` (D4) if it's GREEN.

**Pre-flight (WINDOW_RULES 26).**
- GG-2037: NFL resolution, injuries and in-play all fail on ESPN; resolution is ledger integrity.
- GG-2036: the NBA props engine's box scores go stale per missed game.
- Both need sources we are allowed to use (D1): 140.1 and 140.2.
- B-151 (GG-2022) re-issued: 140.3.
- B-149 continues every wave until done (W79). Batch 3 fixes the detector's blind spot first: 140.4.
- Waiting: B-152 (needs 140.3's brief), B-141 / B-148 (GREEN, installs), NFL withholding (after Look 2, D3).
- Independent audit (12-03 18:55 PT): "send with fixes", all seven acted on. NFL positions already settle from Kalshi, so 140.1 narrows to the one manual ESPN script. The NFL in-play pricer is installed by your approval and only its registry line is stale; it now logs BLIND instead of pretending idle. 140.4 uses a separate baseline so CI stays green for the other blocks. Paths and file names corrected.

**Why these blocks / what they move:**
- 140.1 (B-154): data integrity for NFL. The last ESPN-only resolution path moves to Kalshi's settlements; the in-play pricer says when it's blind.
- 140.2 (B-155): the NBA props engine's inputs (B4).
- 140.3 (B-151): D6 layer 5 and the v1 / v2 brief.
- 140.4 (B-149 batch 3): GREEN.

**Surface:** 0 every block (no new cron / service; Hard Rule 14). **Dependencies: none.**

**File owners (no overlap):**
- **140.1:** `apply_resolved_nfl_game_markets.py`, `nfl_injury_snapshot.py`, `scripts/run_nfl_inplay_shadow.py`, its RUNTIME_REGISTRY
  entry. Read only: `position_sweep.py`, `run_pregame_shadow_settle.py`, `nfl_event_store.py`.
- **140.2:** NBA box-score and schedule paths: `nba_player_ingest.py`, `nba_ingest.py`, `scripts/nba_player_box_backfill.py`, the
  box-score part of `scripts/run_nba_engine_props_shadow.py`, the vendored schedule and its loader, `silent_arms.py` (PAM5 probe only).
- **140.3:** `12_EXPLORATORY/retro_route/export_leaf_map.py`, new `12_EXPLORATORY/leaf_map_export/`. Read only: `leaf_map.json`,
  `coverage.py`, `d6_read.py`.
- **140.4:** `tests/test_no_whole_file_ledger_reads.py` (the detector), `tests/ledger_read_allowlist.txt` (shrink-only), new
  `tests/ledger_read_param_baseline.txt`, the readers it finds except any file 140.1 / 140.2 / 140.3 own,
  `12_EXPLORATORY/box_memory/BURN_DOWN.md`.
- **Allowlist rule for 140.1-140.3:** if an allowlisted line in your file changes, say so in the handoff; don't edit the allowlist.
- **Nobody edits `scripts/box_tasks.py`.** Use the existing read-only tasks (`espn_block_inventory_read`, `silent_arms_read`,
  `mem_sample_read`, `deploy_truth_read`), one per push.

**Wave 140 common rules:** the Wave 138 / 139 rules hold:
- Read COMMON_RULES_W130 and these; start immediately.
- Flags off; nothing installed; no frozen PREREG / population / parameter change.
- Never "no edge"; Kelly 0; claims read fresh or marked unverified.
- **D1: no routing around any site's block.** Only sources whose terms allow this use, cited in the PR, $0, with no key that costs money.
  ESPN data republished elsewhere (for example sportsdataverse) is a D1 question: write a Needs-your-decision line, don't adopt it.
- Never rewrite a logged row (GG-166). Corrections and backfills go to the append-only settled / capture stores with provenance.
- What needs a live NFL game (Sunday 12-07) is marked "not verified until a live game". Don't wait for it.

### W140.1 — DATA: THE LAST ESPN-ONLY NFL PATHS (GG-2037, B-154)

```
W140.1 - DATA INTEGRITY - NFL POSITIONS ALREADY SETTLE FROM KALSHI (position_sweep, GG-746) AND SHADOW ROWS FROM NFLVERSE; MOVE THE ONE
MANUAL ESPN RESOLVER ONTO KALSHI'S SETTLEMENTS, PROVE IT, AND MAKE THE INSTALLED IN-PLAY PRICER SAY WHEN IT IS BLIND - MODEL: Sonnet
PURPOSE: data integrity (GG-166 class) + BREADTH B4. Next NFL slate: Sunday 12-07.

0. Session start per CLAUDE.md. Read GG-2037, GG-746, GG-732, DECISION_LOG SW-10 D1 and the nfl_inplay_install approval (~line 3755),
   results/*_espn_block_inventory_read.md (newest), apply_resolved_nfl_game_markets.py, position_sweep.py, run_pregame_shadow_settle.py,
   kalshi_history.py (result field), capture_settlements.py, nfl_injury_snapshot.py, nfl_event_store.py (nflverse injuries),
   scripts/run_nfl_inplay_shadow.py and RUNTIME_REGISTRY.toml (~1656).
1. Resolution: point apply_resolved_nfl_game_markets.py at Kalshi's `result` via position_sweep / capture_settlements (no new client
   module). Proof: Kalshi `result` vs the nflverse outcome on every settled NFL shadow row: identical on 100%, or list the mismatches. Any
   backfill goes to the settled / capture store with provenance, never into original rows.
2. Injuries: nflverse injuries are already wired (nfl_event_store.py) and carry no publish time (GG-732). Make nfl_injury_snapshot.py use
   them with its own capture time as the point-in-time stamp (a snapshot taken after kickoff is never a pre-kickoff snapshot). Cite the
   license.
3. In-play pricer: it was installed 11-26 by the operator's approval; the registry's "paused" is the stale line. Set the registry entry to
   live, and make the pricer log a BLIND row (with the 403) instead of an IDLE "live_games 0" when its scoreboard fails. A permitted
   scoreboard source for it is a "Needs your decision" line if none exists. Don't uninstall anything.
4. Tests; merge on green; deploy_truth_read. Handoff: the resolution proof, the injury path and license, the registry fix, what is
   "not verified until a live game" (12-07), what you did NOT verify.
END OF BLOCK W140.1
```

### W140.2 — DATA: NBA BOX SCORES AND SCHEDULE FROM PERMITTED SOURCES (GG-2036, GG-2040, GG-2041, B-155)

```
W140.2 - DATA INTEGRITY - THE NBA PROPS ENGINE'S BOX SCORES (EXP-047 MEANS, COMBO SHADOW, PLAYER-POINTS SHADOW) GO STALE ONE GAME AT A TIME
WHILE ESPN 403S THE BOX (GG-2036); THE VENDORED SCHEDULE HAS NO REFRESH (GG-2040); PAM5 HAS NO SILENT PROBE (GG-2041) - MODEL: Sonnet
PURPOSE: BREADTH B4 + input integrity of the props engine (a frozen model fed stale inputs drifts without saying so).

0. Session start per CLAUDE.md. Read GG-2036, GG-2040, GG-2041, GG-2035, DECISION_LOG SW-10 D1, the W139.1 handoff, nba_player_ingest.py,
   nba_ingest.py, run_nba_engine_props_shadow.py (box.json / players_2026.json), the vendored schedule and its loader.
1. Measure: games missed in players_2027.json since 12-02 (the file espn_block_inventory.py names), and per EXP-047 cell how many player means are now stale and by how many
   games (read-only task or local copy).
2. Box scores: a permitted free source with terms that allow this use (cite them). The box must reach it. Prove equality on games ESPN
   already gave (player minutes / points / rebounds / assists / threes) before switching. Backfill the missed games point in time,
   recording each row's retrieval time. Never rewrite arm rows logged since 12-02 (GG-2036). If no permitted source exists, register it with the drift per game and stop.
3. Schedule: a refresh path for the vendored schedule from a permitted source (postponements, NBA Cup, play-in later), run inside an
   existing job (no new cron). Each change is applied only from the time it was known.
4. silent_arms: add EXP-047-PAM5's probe (GG-2041), same pattern as C2 / S.
5. Tests; merge on green; deploy_truth_read. Handoff: games missed, the source and its terms, the equality proof, backfill count, what you
   did NOT verify.
END OF BLOCK W140.2
```

### W140.3 — D6: DOES THE LEAF-MAP EXPORT DROP HELD-OUT GAMES IT HAS? (GG-2022, B-151, RE-ISSUED)

```
W140.3 - D6 - GG-2022'S OPEN QUESTION (RE-ISSUED: W139.2 LEFT NOTHING ON MAIN): DOES export_leaf_map DROP HELD-OUT GAMES THAT results.json
HAS, LEAVING test: None ON THE T1 LEAVES OF NBA_SPREAD, NBA_TEAM_TOTAL, NHL_GAME_TOTAL? ANSWER IT; FIX THE EXPORT ONLY IF EVERY ROUTED
ARM STAYS BYTE-IDENTICAL; NEVER TOUCH THE FROZEN v1 MAP - MODEL: Sonnet
PURPOSE: DEPTH D6 layer 5 + the brief the operator's decision D2 asked for (v1 stays frozen; v2 is built as a shadow challenger from this
brief, B-152).

0. Session start per CLAUDE.md. Read GG-2010, GG-2022, DECISION_LOG SW-10 D2, HYPOTHESIS_DOCTRINE's LEAF-MAP-FWD row, coverage.d6_layers
   (layers 4-5), 12_EXPLORATORY/retro_route/export_leaf_map.py and its inputs (results.json), and decision_trees/leaf_maps/leaf_map_v2.json
   (W115.1, already exists). READ ONLY: leaf_map.json, coverage.py, d6_read.py. Never run the export with its default output: it
   overwrites retro_route/leaf_map.json, which tests/test_leaf_map_router.py checks against the frozen copy. Always pass
   --out 12_EXPLORATORY/leaf_map_export/ (add the flag if it's missing).
1. Count: per leaf of those T1 cells and of the moneyline leaves (fit {}), held-out games in results.json vs games in the export's test.
2. If the export drops games it has: fix the export so a NEW export carries them. Prove every route row's arm is byte-identical on a fixed
   fixture. Don't regenerate or replace leaf_map.json. Show the D6 count a regenerated map would give, as a what-if.
3. If it doesn't: say so with the numbers, and close GG-2022's question.
4. Write 12_EXPLORATORY/leaf_map_export/V2_BRIEF.md: what a v2 shadow challenger would change, its PREREG outline (population, test, n,
   modal outcome) and its memory cost. B-152 builds from it.
5. Tests; merge on green. Handoff: the counts, the fix or the answer, the what-if D6, the brief, what you did NOT verify. Push your branch
   and open the PR as you go, so the work is visible even if the session ends early.
END OF BLOCK W140.3
```

### W140.4 — BOX: THE DETECTOR SEES PARAMETERIZED READERS, THEN BATCH 3 (GG-2034, B-149)

```
W140.4 - BOX ROOT CAUSE - THE WHOLE-LOG-READ DETECTOR MISSES READERS WHOSE PATH IS A PARAMETER (GG-2034), WHICH IS HOW THE CALIBRATION
REPORT AND THE NBA ENGINE JOBS HID UNTIL W139.3. TEACH IT TO SEE THEM, THEN CONVERT THE RECURRING ONES IT FINDS - MODEL: Sonnet
PURPOSE: PLUMBING (Hard Rule 14), B-149: a block every wave until recurring whole-log readers are 0 (W79). GREEN gates five approved installs
and the pot-of-gold switch-on (D4).

0. Session start per CLAUDE.md. Read ADR-0079, GG-2014, GG-2030, GG-2034, 12_EXPLORATORY/box_memory/BURN_DOWN.md, the W139.3 and W138.5
   handoffs, tests/test_no_whole_file_ledger_reads.py.
1. Detector: catch whole-file reads whose path arrives as a parameter or variable (read_text / readlines / json.load / pandas read_* /
   list(open(...)) on a path from an argument, a glob or a config), across src/ and scripts/. The existing growth test fails whenever
   the allowlist grows, so put the new hits in a separate baseline, tests/ledger_read_param_baseline.txt (shrink-only, its own test),
   each marked recurring or one-off. It is enforced only for files outside 140.1-140.3, so their CI stays green mid-wave. Change the
   tests in the same PR.
2. Convert the recurring new hits, biggest first (run frequency x file size from the newest box read): incremental state, bounded window
   or streaming. Output byte-identical on a fixed fixture (for incremental state: identical after a cold start and after N runs). Prune
   each from the allowlist. Skip files 140.1 / 140.2 / 140.3 own and list them for the next batch.
3. mem_sample_read once after deploy: per-hour minima since your deploy, top process per hour (don't call it GREEN).
4. Tests; merge on green; deploy_truth_read. Update BURN_DOWN.md: recurring readers before / after, what is left.
5. Handoff: detector change, new hits found, converted, recurring readers before / after, what you did NOT verify.
END OF BLOCK W140.4
```

---

## Needs your decision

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

