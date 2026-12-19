# Active queue — the only prompt file to read

> **SW-11. Wave 153 out 12-08 ~20:10 PT: six blocks, 153.1-153.6, below (152 closed; the earned leaf did not replicate). Decide B-198 (unit of testing) and B-134 in "Needs your decision". Memory NOT green. Muse on budget.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **166 (2026-12-07; 214 on 12-05) → under 100**, closures with per-gap evidence only (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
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
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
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

**Verified against:** `origin/main` at ebadc90 (2026-12-08 ~04:20Z, SW-11), GitHub REST, and the box bridge (`deploy_truth_read`
20261208T005759Z: box HEAD 4ee4dd5d; `disk_retention_readback` 20261208T010207Z; `mem_sample_read` 20261208T004448Z; `exec_fills_count_read`
20261208T041036Z).

| Fact | Value |
|---|---|
| Highest GG / ADR | **GG-2064** · **ADR-0079** (T and EXP ids: assign at push time, never pre-assigned here) |
| Gap log | **166 OPEN** (0 CRITICAL · 8 HIGH · 78 MEDIUM · 79 LOW · 1 unlabelled), live grep 04:20Z |
| Registry | **129 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 49 not built** (CLAUDE.md Right-now, generated 12-08) |
| Surface (ADR-0074) | 103 registry-live · 0 unreviewed · 9 no-alarm · **red: memory** (12-07 18Z evening minimum 155 MB) |
| Disk | 68.1% used, 7.9 GB free; retention cron live |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072) |
| Look 2 (due 10:00Z 12-08) | export 301 rows, 31,386 bytes: fits the 52,000-byte cap, 1 page, plan_sha f5d4430137c7c57e (counts only) |
| Open PRs | Wave 151: #751 (151.3, draft) · #752 (151.4, draft) · #753 (151.2) · #754 (151.5, draft) · 151.1 none yet · #686 parked |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-11 from Wave 151, 2026-12-07 →**; SW-10 ran Waves 131 → 150. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-10 handoff, 2026-12-07, Wave 150 CLOSED.** The previous sitrep (last recomputed at the W133/134 close) is archived in
ACTIVE_QUEUE_ARCHIVE.md; it was not recomputed at closes 135-150 (SW-10 audit). SW-11 recomputes at every close.*

### 📏 DISTANCE TO OPTIMUM — SW-10 handoff 12-07 (box `distance_read` 20261206T2055Z; D6 box d6_read 12-04 23:07Z)

| Measure | Value | Source / note |
|---|---|---|
| B1 · B1H | 77 / 129 · **65 writing** | B1H counts only cells writing rows (4 stale, 4 FLOW identity copies, 4 MLB out of season) |
| B2 · B3 · B4 | 22 / 26 · 5 of 5 bands · 6 props families, 1 parlay/combo family | |
| D1 | NFL {matchup, personnel, team, weather} on main (148.3); box read still shows team only | |
| D6 | **1-14 / 129** (strict 1 · loose 14, interim) · loose NBA 5 · NFL 2 · NHL 7 | range per D10; loose count winner's-curse prone (W145.1) |
| E1 · E2 · E3 | 6.5% of 6,931 demo orders filled · +$0.049 / filled contract after fees (451 settled) · fills 52.1% vs non-fills 48.4% | E2 interval at Look 1 spans 0 |
| P1 · P2 · P3 | 25 / 49 · 25 verdicts (12 hypotheses parked) · no first-look date | flat all of SW-10 |
| POWER (new, W151.3) | **13 of 34 open tests can decide this season** · NFL 5/12 · NBA 7/14 · NHL 1/2 · MLB 0/2 · cross-sport 0/4 | box `distance_read` 20261208T050921Z |
| OPEN gaps | 166 (GG max GG-2064) | 214 peak 12-04 |
| Surface | 103 live · 0 unreviewed · 9 no alarm · **red: memory** (12-07 18Z 155 MB) | `runtime_registry.py surface`; `mem_sample_read` 12-08 00:44Z |
| Disk | **68.1% used, 7.9 GB free** (was 75% on 12-04); retention cron live, compressing daily, 0 errors | SW-11 box `disk_retention_readback` 20261208T010207Z. The "~80% by 12-14" projection is superseded |

*SW-11 Wave 151 close, 12-08 05:30Z: recomputed from box `distance_read` 20261208T050921Z. B1 77/129, B1H 65, B2-B4, D6 (box d6_read 12-04), E1-E3 (fill join 12-03) and P1-P3 are unchanged; the POWER row is new. The measures that move next are E (Look 2, 10:10Z; the earned-leaf flip) and B1H (memory-gated flips once 151.1 + 152.1 deploy).*

---

## ▶ NOW — WAVE 166 · SW-11 · five Sonnet blocks, 166.1-166.5 (operator 12-18 22:21 PT: "Give me 5 for the next wave")

**Wave 165 close (12-19 ~06:40Z).**
- **Merged:** 165.3 (#825: the four dead 04Z box keys fixed at their causes, plus box_keys_smoke).
- **Landing in one PR, #827:** 165.1 landed 163.1, 163.3 and 164.2-164.5 together.
- **#817's 1,209 MB was never the runner (165.2):** Linux ru_maxrss inherits pytest's peak through fork+exec. It is now read from VmHWM, and the
  pot-of-gold runner is installable.
- **165.4 (#824):** memory-aware lock. The evening gate after the fix is still unread.
- **165.5, the prop-shape route table, never pushed.** It is rebuilt here as 166.1, ending in rows on the box.

**What the waves measured, per stat** (engine shape at the market's level vs the best generic family vs the market):

| Stat | Result | Source | Routes to |
|---|---|---|---|
| NFL receiving yards | engine beats the best generic (-0.018) | 163.2 | engine |
| NFL receptions | engine beats the best generic (-0.029) | 163.2 | engine |
| NFL rushing yards | zero-inflated lognormal ties the market | 163.2 | generic hurdle |
| NFL passing yards | everything within noise | 163.2 | generic |
| NHL props | generic Poisson suffices, engine adds nothing | 164.4, 451 games | generic |
| NBA rebounds | engine is the best shape (-0.041, Brier clear of zero), but only 42 games | 165.4 | engine, provisional |
| NBA points / threes / assists | generic | 165.4 | generic |

**Shape (window).** One question per block, each ending in rows or a number. Each fix it needs sits inside it:
- props priced by the measured shape, logging (166.1);
- the pot of gold prices real combos against real RFQ answers (166.2);
- execution costs become routes (166.3);
- the one NBA stat where the engine may earn gets a real sample (166.4);
- NHL reaches the board end to end (166.5).
No fix-only block.

**Pillars:** BREADTH B4 (166.1, 166.2) · DEPTH D5(b) / D6 (166.1, 166.4, 166.5) · EXECUTION E1-E3 (166.3) · PROOF (166.4) · RUNNING R1 (every block runs on the box).

**Box runs:** the blocks file their own requests. Commit 04_EXECUTION/BOX_TASKS/requests/<stem>.toml straight to main (docs-only), one per push,
outside 16Z-04Z, and read results/. A box result is not CI. If the time window closes, hand off as TO RUN lines.

**Dependencies:**
- #827 lands first: the window merges it on green, minutes after this wave goes out. Until then, build and test locally.
- 166.1 and 166.5 both edit board_draws/challenger.py: 166.1 owns prop rows, 166.5 owns NHL game-family rows. Merge main in before the push.

**Gate:** wave_preflight_check CLEAN. Rule held: no fix-only block (W114).
**Rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W166.md`.
- Hard Rule 17.
- Data pulls are capped at 60 minutes in-session; longer runs as a box key.
- Games after Nov 6 are usable, except the frozen tests' own populations, which stay sealed.

### W166.1 — PROPS PRICED BY THE MEASURED SHAPE, LOGGING ON THE BOX (the route table 165.5 never pushed)

```
W166.1 - BREADTH B4 / DEPTH D5(b) applied / D6 - MODEL: Sonnet - ~3 h
PURPOSE: four waves measured, per (sport, stat), which shape prices a prop ladder best at the market's level (the table in the wave header). None of it is
used. Build the frozen route table and the selector, wire them into the challenger's prop rows, and end with prop rows on the box carrying their
shape and evidence id. This is the first time an engine result changes how a market is priced.

READ FIRST: COMMON_RULES_W166, RESULT_W162_2.md, RESULT_W163_2.md, 164.4's RESULT (12_EXPLORATORY/nhl_props_shape/), 12_EXPLORATORY/nba_props_shape/RESULT_W165_4_NBA.md
(PR #824's branch), board_draws/anchor.py (player_rungs=True, from #820 via #827), board_draws/challenger.py (ledger v2, board mode),
12_EXPLORATORY/nfl_props_shape/shape.py (hurdle families), scripts/board_draws_produce.py (--next-slate, 165.3), box keys board_draws_scratch_run +
board_draws_scratch_challenger.
1. New board_draws/prop_shapes.py, frozen: (sport, stat) -> {shape, params, evidence: RESULT id, n games, log loss vs mid, status: routed | provisional | unmeasured}.
   Rows as in the wave header. Unmeasured pairs default to the generic at market level. Changing a row needs a new evidence id.
2. price_prop_ladder(...): engine_rung via anchor(..., player_rungs=True); generic families take their level from the main rung. A test reproduces
   163.2's RECYDS engine_rung column and its RSHYDS hurdle column, and 165.4's NBA rebounds engine_rung column, from the cached data.
3. Challenger prop rows (board mode): shape, evidence and status columns (ledger v2 additions, None when OFF). Default OFF; the box runs set it.
4. Box: file board_draws_scratch_run, then board_draws_scratch_challenger (one per push). Report prop rows by (sport, stat, shape).
   Anything that breaks on the way is yours to fix in this block.
5. HYPOTHESIS_DOCTRINE: one routing line per row. Handoff: the table, the box row counts, and the install line for the window.
STRETCH: the parlay version: which correlation version (base / w161_4_nba_a / 166.2's NFL correction) prices each combo family.
END OF BLOCK
```

### W166.2 — THE POT OF GOLD PRICES REAL COMBOS AGAINST REAL RFQ ANSWERS (runner on the box + NFL same-game correlations)

```
W166.2 - BREADTH B4 / DEPTH D5(b) - MODEL: Sonnet - ~3 h
PURPOSE: the pot-of-gold runner (#817, landing in #827) is installable now. Its 1,209 MB was a measurement artifact (165.2). It has never priced
a live combo, and we still do not know how often demo answers an RFQ, the only price a parlay has (162.2). And NFL, where the engine earns, has
never had its same-game correlations measured. Price real combos, see the answers, and fix the joint where it is wrong.

READ FIRST: COMMON_RULES_W166, scripts/run_pot_of_gold.py, scripts/combo_rfq_demo.py, memory_guard.peak_rss_mb (VmHWM), box keys pot_of_gold_dry +
pot_of_gold_rfq_answers_read, RESULT_W163_2.md, nfl_engine/player_layer.py + draws_adapter.nfl_game_draws, 12_EXPLORATORY/joint_structure/ (161.4's NBA
atlas: the method), board_draws/price.py (price_combo, weights), nflverse weekly stats (local, $0).
1. Box, first: pot_of_gold_rfq_answers_read, then pot_of_gold_dry (one per push). Report RFQs sent / answered / latency / answered price vs ours, per night,
   and the dry run's combos priced, peak RSS and errors. Fix what breaks.
2. NFL same-game correlations (2025 + 2026 to date; games after Nov 6 allowed), realised vs engine_rung draws, game-clustered:
   QB pass yds x top WR rec yds; WR rec yds x team total; WR receptions x rec yds (same player); RB rush yds x margin; anytime TD x team total.
3. Rank by price impact on a 2-3 leg same-game combo. Fix the top pairs as a versioned correction w166_2_nfl_a in the player layer, selected on train
   weeks, checked on held-out weeks. Default unchanged.
4. RESULT_W166_2.md: the RFQ answer table, the atlas, held-out parlay-lift error before / after, and every NFL combo with an RFQ answer: our joint p
   vs their answer.
5. Handoff, with the install line for the runner (the window installs it on a green evening).
STRETCH: the same five pairs for NBA (points x rebounds, points x threes) under engine_rung, from 165.4's games.
END OF BLOCK
```

### W166.3 — EXECUTION COSTS BECOME ROUTES (run the backfill, calibrate it against demo, route the arms)

```
W166.3 - EXECUTION E1-E3 / PROOF - MODEL: Sonnet - ~3 h
PURPOSE: the execution backfill (#821, landing in #827) is built and has never run. It answers the question demo cannot this season: which
arms survive costs as takers, on every game, with the frozen tests' populations sealed. Run it, check it against demo's real fills, and turn the
answer into a cost table the router can read.

READ FIRST: COMMON_RULES_W166, 12_EXPLORATORY/exec_backfill/ (backfill.py, the sealed-population builder, README), box keys exec_backfill_calibrate_read
+ exec_backfill_net_read, 12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md, decision_trees/router.py + leaf_map.py (how an arm's cost
enters today), quant/kalshi_fees.json.
1. Box: exec_backfill_calibrate_read, then exec_backfill_net_read (one per push). Fix what breaks. Sealed files stay sealed: sha256 only in your handoff.
2. Calibration: the backfill's predicted fill vs demo's real fill per arm family, and the direction of the miss (it should over-fill resting orders).
3. Net, backfilled, per arm / family / leaf outside the sealed populations, taker-only vs taker + sure-resting, game-clustered. In routing words: which
   arms survive costs as takers, which only as resting, which route to ride / no bet.
4. A frozen arm-cost table (config + loader, default OFF): per (arm, family), the measured taker cost and fill share, with evidence id. The router can
   read it behind a switch. Golden test: switch absent = today's routing, byte-identical.
5. RESULT_W166_3.md + the PREREG draft's power numbers updated from the calibrated rates. Handoff.
STRETCH: the depth-coverage share per family (decisions with a depth sample within N s), and the archiver change that would raise it (proposal only).
END OF BLOCK
```

### W166.4 — NBA REBOUNDS: THE ONE NBA STAT WHERE THE ENGINE MAY EARN, GIVEN A REAL SAMPLE

```
W166.4 - DEPTH D5(b) / PROOF - MODEL: Sonnet - ~3 h (the long collection runs as a box key, not in this session)
PURPOSE: 165.4 found engine shape at the market's level beats the best generic family on NBA rebounds (-0.041 log loss, Brier clear of zero), but on
42 games from one April fortnight. Every other NBA stat routes to generic. Grow the sample to the 2025-26 season and 2026-27 to date with the box
collector, and re-score with 165.4's method. That settles whether rebounds routes to the engine; points, threes and assists get real n too.

READ FIRST: COMMON_RULES_W166, 12_EXPLORATORY/nba_props_shape/ (RESULT_W165_4_NBA.md, collect / score / shape: the method), 12_EXPLORATORY/props_collect/
(164.3's resumable box collector, landing in #827), box key props_collect_nba_2025_26, quant/props_candles.py (historical fallback),
nba_engine/board_draws_nba.BoardDrawsCache (v4_pam).
1. Box: run props_collect_nba_2025_26 in chunks of 60 minutes or less (each chunk resumes), one request per push, outside 16Z-04Z.
   Add a props_score_nba key if none exists (read-only, MemoryMax). Fix what breaks.
2. If the box collection cannot finish in this session, score what is collected. Report n per stat, and hand the remaining chunks to the window as TO RUN.
3. Score, 165.4's columns, selection on the earlier dates, scoring on the later: mid; generic (zero-inflated NB etc.); engine; engine_rung. Paired,
   game-clustered 90% intervals.
4. RESULT_W166_4.md: per stat, the route and its n. If rebounds holds, it moves from provisional to routed in 166.1's table (send the evidence id
   to the window). If it does not, it routes to generic: a routing result, not a failure.
5. Handoff.
STRETCH: NBA same-player points x rebounds and points x threes, realised vs engine_rung draws on the same games.
END OF BLOCK
```

### W166.5 — NHL ON THE BOARD, END TO END (inputs exist since 163.5; the producer, challenger and acceptance have never run for NHL)

```
W166.5 - DEPTH D6 / BREADTH B1 / RUNNING R1 - MODEL: Sonnet - ~3 h
PURPOSE: 163.5 put NHL engine inputs on the box (frozen fit, upcoming-game row, goalie PIT). Locally it built 11 of 11 games at 155 MB. Not one NHL
engine price has been written on the box. The producer's dry run, the challenger's board mode for NHL families and the engine acceptance (engine vs
stand-in on liquid ladders) have never run for NHL. Run all three, fix what breaks, and end with NHL engine rows on the box.

READ FIRST: COMMON_RULES_W166, board_draws/producers.produce_nhl + box_sources.NhlBoxSource, nhl_engine/board_draws_v1.emit_game_draws, 163.5's handoff,
scripts/board_draws_produce.py (--next-slate), board_draws/challenger.py (board mode; NHL families: puck line, totals, team totals, periods),
12_EXPLORATORY/board_anchor/ (acceptance.py, run_accept.py: fixed in 165.3), box keys board_draws_nhl_dry, board_draws_scratch_challenger, board_anchor_accept_*.
1. Box: board_draws_nhl_dry (--next-slate). Games built, skipped by reason, peak RSS. Fix what breaks.
2. Challenger board mode on the NHL scratch store: rows per NHL family, engine-priced vs unpriced, with reasons.
3. NHL acceptance: add board_anchor_accept_nhl if missing (MemoryMax). Anchored engine vs anchored stand-in vs mid vs raw on held-out NHL alt lines and
   team totals, the same table as RESULT_W161_2. Games after Nov 6 allowed, except the sealed populations (NHL_PUCK_LINE x MODEL_FADE from 12-14 is
   H-POOLED-1's).
4. RESULT_W166_5.md: what runs, what it priced, and in routing words whether the NHL engine's shape earns on game lines.
5. Handoff: the install line for the window, and memory numbers for the gate.
STRETCH: NHL period families (P1 / P2 / P3 totals) priced from the draws' period split, if emit_game_draws carries it.
END OF BLOCK
```

## Needs your decision
> **SW-11 12-18 (Wave 164) — EXECUTION: RULED 14:59 PT ("Proceed").** Backfill execution against history (164.5). Taker fills are backfilled almost
> exactly; resting fills come out as a range. Demo's real fills calibrate the backfill. Pooling (option 1) comes with 164.5's PREREG draft for your approval.
> **Still waiting on you:** the FINAL anchored PREREG (`12_EXPLORATORY/anchored_delta/PREREG_FINAL_H-ANCHOR-CMP-1.md`); flipping DEMO_BOOK_CROSSING=edge
> (163.3, demo only, built OFF), which matters only once you pick option (1) or (2); ARCHIVE_READ_TOKEN.

> **SW-11 12-15 19:30 PT: one action only you can take.** Create a fine-grained GitHub token, read-only, for repository eignacio1/sports-intel-archive
> (Contents: Read), and save it as Actions secret ARCHIVE_READ_TOKEN in eignacio1/prediction-market-bot. Without it the bot's copy of Muse's files
> stays frozen at 12-08 (W160.6 builds the daily refresh that uses it).

> **SW-11, 12-15:** (1) send the Muse message (`04_EXECUTION/MUSE_MONDAY_2026-12-15_DRAFT.md`, paste section); (2) after tonight's Look 3, your ruling on DEMO_BOOK_PRICING (#788; `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`).

> **RULED 2026-12-08 22:14 PT (operator: "Yes you have my approval for the recommendations regarding operator decisions"): all three as recommended.** (1) vendor switch stays on; #769 rebased as #770 and merged by the window. (2) wait for 154.1, then decide (b) as a labeled secondary read. (3) stop t4-mlb until MLB spring training: the window adds a stop task after 154.2 lands (154.2 owns box_tasks.py this wave), registry status in the same PR. Was: SW-11, Wave 153 close - three for the morning:
> **1. Muse NHL snapshots: confirm your yes.** The 153.5 terminal recorded your approval as "Continue -- you have my approvals" and switched
> `PM_MUSE_SNAPSHOT_VENDOR=on` on the box; PR #769 (pin bump to 8243720d) is green. The window did not see that approval, and it is not in
> DECISION_LOG. Your 19:44 ruling said switch-on after memory is green. **Recommended: keep it on and merge #769** (read-only small files;
> NHL goalie rows reached the bot for the first time, 0 -> 590). The window holds #769 until you say yes.
> **2. Execution measurement if the demo book is dead (decide before Look 3, 12-15; 154.1 brings the facts).** (a) Taker orders on demo
> for chosen arms: always fill, but they only measure the cost to cross a thin demo book. (b) Measure execution against the production
> venue's public tape as a labeled counterfactual beside E1. Doctrine says that is not execution evidence (GG-527), so it would need your
> amendment. (c) Accept that real execution evidence waits for G6. **Recommended: wait for 154.1;** if the fast fills were one source that stopped,
> then (b) as a labeled secondary read plus settlement-first pooled tests (154.4), with no change to H-EXEC-4.
> **3. Idle MLB service holds memory.** `run_t4_mlb_live.py` (t4-mlb, the one ACTIVE cell) held 133 MB at the 12-08 evening's lowest
> hour with MLB idle until 2027. Stopping it until spring frees the most memory of any single change, and memory gates the NFL ARITH flips and the
> NHL in-play install. **Recommended: stop t4-mlb until MLB spring training** (no real capital involved; restart is one line). Your call by name.

> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse:** the 12-07 message was applied 05:00Z (16 jobs, 83 runs/week, STATUS 1.32 MB -> 0.33 MB). **Reply to send now** (in chat and below): IG unfollow watch stays off this week (your call: say the word to turn it on); feed-pulse jobs: does it cost usage; claim order C-5889 then the 61 cut-off chunks; usage % in HEARTBEAT.
> **RULED 2026-12-08 19:44 PT (operator: "Proceed with recommendations for those decisions"): (a)+(b) now, (c) after W153.2; DOCTRINE §1 + HYPOTHESIS_DOCTRINE I.6.** Was: Unit of testing (B-198) - the window recommends (a)+(b): 152.2 showed the one earned leaf does not replicate on independent data (-0.4c on 196 games), and 1 BH pass in 83 leaf looks is weak evidence on its own. (a) **No new 15-game leaf tests**; existing frozen ones run to their looks. (b) **New forward tests at the split / mechanism level, pooled across leaves, with sequential monitoring** (e.g. the NBA shot-zone split if 153.6 holds), each with power and a decision date this season stated up front. (c) **Fill-based execution tests** once 153.2 restores fills. Your call: (a)+(b) now, (c) after 153.2; or something else.
> **RULED 2026-12-08 19:44 PT: vendor.** Was: B-134 - Muse snapshot files on the box: the window recommends **vendor** the small daily snapshot files into the bot repo at a pinned archive SHA (the box already pulls the repo; no token on the box). 153.5 builds that path OFF either way; switching it on is a separate step you approve by name once memory is green (and a pin bump is a PREREG amendment, yours).
> **151.4 and B-134:** once the archive split is scored, putting its small derived table on the box is your open B-134 call (vendor at a pinned SHA, recommended). Nothing reaches the box until you say yes.

> **SW-10 handoff (12-07) — open for Earl, one line each, SW-11 owns them:**
> **Unit of testing (SW-10 audit, B-198):** coarser leaves / pooled-sequential / fill-based tests, vs ~one earned leaf a year. Recommended: no new 15-game leaf test until you answer; brief `12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md`.
> **Step-back** (your 12-05 ask): after Look 2, using the brief above.
> **GG-2054:** move the stale Mac root checkout (your machine). Recommended: yes.
> **B-134:** Muse token vs vendoring. Open.
> **Class-O gaps:** GG-1254 (pre-register a forward window for the 11 W89.2 survivors: yes, when ride is next scheduled); GG-416 (re-derive Gate 2/G7 on the tick grid before any gate cites it: yes); GG-408 (EXP-027 NFL incumbent has no artifact: retire the head-to-head recommended).
> **Hard Rule 9** band clause vs ADR-0068 horizon bands: your call (open since 11-30).
> **DECIDED 2026-12-06 14:36 PT (D15, operator: "No don't land the batch"):** #737 batch 2 (79 gaps archived unfixed) is not landed; #737 closed by the window (batch 1 already on main via #743). 150.2 does the evidence version and comments its closures on #737.
> **DECIDED 2026-12-06 13:29 PT (D13, operator: "I accept both recommendations"):** the withholding lifts for **the earned leaf only** (taker orders); every other NFL per-leaf leaf stays withheld. The 12-08 11:40Z scheduled run does it with W149.2's switch.
> **DECIDED 2026-12-06 13:29 PT (D14):** earned-leaf taker orders are **excluded** from H-EXEC-4's judged population from Look 3 (dated amendment `12_EXPLORATORY/edge_location/exec_fills/AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md`); Look 3's cut (look_3_cut -> ab_read) already drops them; 150.3 proves it end to end (B-196).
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

