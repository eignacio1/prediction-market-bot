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

## ▶ NOW — WAVE 165 · SW-11 · five Sonnet blocks, 165.1-165.5 (operator 12-18 20:28 PT: "Send me 5 more")

**Wave 164 close (12-19 ~05:10Z).**
- **Built:**
  - player-rung anchoring in the pricing core; replay equals 163.2 to 1e-8 (#820);
  - the execution backfill, with frozen populations sealed (#821);
  - long props pulls moved to the box, with the empty-batch defect fixed (#822);
  - the NHL props test (#823).
- **164.1 never opened a PR,** so the pot-of-gold runner (#817) is still blocked at 1,209 MB.
- **Landing state:** #820 and #823 conflict; #821, #822 and #817 fail CI.
- **Window:** fixed main twice (W161 integration #814; PM_BIG_LOCK switches unclassified after #816). Merged #811, #818 and #819.

**What 164 measured (report only):**
- **NHL props, 451 games:** the market is not beaten. A generic Poisson prices the ladders as well as the engine shape. NHL props route to the
  generic shape; the engine adds nothing there.
- **NFL (163.2):** engine shape at market level earns on receiving yards and receptions.
- **So the engine earns per stat, not per sport.**

**Tonight's box runs (the window, 04Z):** built is not running.
- Producer dry runs: NBA 0 games (the slate had tipped by 04Z). NFL: 2 games, both `no_ladder` (no archive spread / total rungs before as_of).
- Engine acceptance NBA / NFL: exit 255, no output.
- props_parlays_score_read: exit 124 (timed out at 25 min).
- Memory at 01Z: 218 MB < 280. src/prediction_market_bot/run_pregame.py (214 MB, cron 25 1 * * *, NOT under the shared lock) overlapped
  run_nhl_shadow_staked.py (160 MB). No install.
- Demo book: night 2, 13 of 370 orders filled (3.5%, from 1.6%).

**Shape (window).** The gap is running, not building:
- land what exists (165.1);
- make every built box key produce output (165.3);
- clear the 01Z memory collision so the producer and challenger can install (165.4);
- fix the pot-of-gold runner's memory, never done (165.2);
- turn three waves of per-stat results into routes: a frozen prop-shape table (165.5).

**Pillars:** RUNNING R1 (165.1, 165.3, 165.4) · BREADTH B4 (165.2) · DEPTH D5(b) applied (165.5).

**Pushback (window):** no new engine depth and no new pulls. Three waves of results are sitting unrouted, and four box keys fail.

**Surface:** none added. 165.4 can only shrink it.

**Dependencies:**
- 165.5 works from #820's branch, read-only, until 165.1 lands it.
- 165.2 owns #817.
- 165.3's keys run after the window merges, outside 16Z-04Z.

**Gate:** wave_preflight_check CLEAN (21 paths, 2 switches, 3 task names).
**Rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W165.md`. **Hard Rule 17** (prepush_check CLEAN, one push, PR, handoff, END). Data pulls are capped at
60 minutes per session; longer goes to a box key. Admissibility: games after Nov 6 are usable, and only the frozen tests' own populations are
sealed until their looks (W113).

### W165.1 — LAND WAVE 164 (four PRs: two conflicts, two CI failures) + #815 (163.3, green, needs main merged in)

```
W165.1 - RUNNING R1 (PLUMBING share) - MODEL: Sonnet - ~2 h
PURPOSE: four built results sit unmerged. Nothing runs on the box until they are on main.
- #820 (164.2 player-rung anchoring) and #823 (164.4 NHL props) conflict with main.
- #821 (164.5 execution backfill) and #822 (164.3 props collector) fail CI.
Land all four.

READ FIRST: COMMON_RULES_W165, each PR's diff and handoff, its CI log (gh api .../actions/jobs/<id>/logs), scripts/prepush_check.py.
1. For each PR: merge main INTO the branch (never force-push), resolve, read the CI failure, fix its cause, prepush_check CLEAN, ONE push.
   Post "ready" on the PR; the window merges. Do not wait on CI.
2. Order: #815 (163.3: green CI, only a doc conflict: merge main in, one push), #823, #820, #822, #821. #821 and #822 both add box keys in scripts/box_tasks.py: keep both sets.
3. Never "fix" a failing test by skipping it. The skip ceiling is 21 on main; a new data-dependent skip needs a named reason in tests.yml.
4. Handoff: per PR, the cause of the failure and the fix; the box keys the window should run (backfill calibrate / net, props_collect_nfl_2025
   first chunk).
STRETCH: run the four PRs' own tests against the merged main locally, and list any cross-PR break (two PRs changing one contract), as 161 had.
END OF BLOCK
```

### W165.2 — THE POT-OF-GOLD RUNNER FITS THE BOX (164.1, never done; #817 at 1,209 MB)

```
W165.2 - BREADTH B4 / RUNNING R1 - MODEL: Sonnet - ~3 h
PURPOSE: W164.1 never ran. #817 (one pot-of-gold runner replacing three combo shadows) still fails CI's memory test: 1,209 MB measured against a
700 cap, on a 1 GB box. Its handoff says 105 MB on a fixture, so the two measure different things. Also unknown: how often demo answers an RFQ,
which is the parlay's only price. This block is 164.1's text, unchanged in purpose.

READ FIRST: COMMON_RULES_W165, PR #817 (branch session/20261218T181928Z-w163-1-pot-of-gold-runner) + its handoff,
tests/test_w163_1_pot_of_gold.py (test_memory_new_runner_vs_old_nba_runner_import_and_slate), scripts/run_pot_of_gold.py, scripts/combo_rfq_demo.py
and its RUNTIME_REGISTRY entry (cron 17 18 * * *), scripts/running_inventory.py (PM_POT_OF_GOLD is unclassified: the other CI failure).
1. Merge main into #817. Reproduce the 1,209 MB with the CI test's exact inputs, and find what allocates it (tracemalloc / per-import RSS).
   Fix the cause (lazy imports, streaming, freeing draws per game), never the cap.
2. Classify PM_POT_OF_GOLD in running_inventory.py.
3. Two new box keys: `pot_of_gold_rfq_answers_read` (from exp_output/COMBO_RFQ_DEMO: per night, RFQs sent / answered / latency / answered price vs
   ours; no settlement column) and `pot_of_gold_dry` (--dry-run on the next slate under systemd-run MemoryMax=300M, peak RSS on the run line).
4. prepush_check CLEAN, one push. Handoff: the memory cause, before / after, the swap line, the TO RUN keys.
STRETCH: if RFQ answers are rare, count the other price sources a combo has (last trade, the legs' product), per combo family.
END OF BLOCK
```

### W165.3 — EVERY BUILT BOX KEY PRODUCES OUTPUT (producer timing, NFL no_ladder, exit 255, exit 124)

```
W165.3 - RUNNING R1 / DEPTH D6 - MODEL: Sonnet - ~3 h
PURPOSE: the window's 04Z run on 12-19 showed four built paths that produce nothing:
(a) board_draws_nba_dry built 0 games: at 04Z the night's NBA slate has tipped, and the dry-run keys take no date, so they can never see a slate
    outside the 16Z-04Z window;
(b) board_draws_nfl_dry skipped both games with "no_ladder: no PRICE_ARCHIVE spread/total rungs at or before as_of" (26DEC19SEAPHI, 26DEC19CHIBUF),
    plus no_tip 2;
(c) board_anchor_accept_nba / _nfl exited 255 with no output at all;
(d) props_parlays_score_read exited 124 (timed out at 25 min).
Results: 04_EXECUTION/BOX_TASKS/results/20261219T040712Z_board_draws_nba_dry.md, ..._040816Z_board_draws_nfl_dry.md, ..._041027Z_board_anchor_accept_nba.md,
..._041525Z_props_parlays_score_read.md. Fix each at its cause, so the next 04Z run returns numbers.

READ FIRST: COMMON_RULES_W165, those four results, scripts/box_tasks.py (the four keys), scripts/board_draws_produce.py + board_draws/producers.py
(slate selection, the NFL ladder lookup), scripts/archive_market_prices.py (which NFL series and strikes it archives), 12_EXPLORATORY/board_anchor/run_accept.py
+ acceptance.py, 12_EXPLORATORY/props_parlays/run.py.
1. (a) A next-slate mode for the dry-run keys (`--next-slate`: the next calendar slate's games, as_of = now), so they run outside 16Z-04Z.
   The live producer's own schedule stays pre-slate, under the shared lock.
2. (b) Find why the archive has no NFL spread / total rungs for Saturday 12-19 games before as_of (series not archived, ticker format, a day-boundary bug)
   and fix it at the cause. Name it as a GG if it is the archiver.
3. (c) Reproduce run_accept locally with the box's arguments. Exit 255 with no stderr usually means a crash before logging or a systemd-run refusal;
   make the failure print. Fix it.
4. (d) Make props_parlays_score resumable in chunks under 20 minutes (checkpoint per game), so the key finishes across nights.
5. prepush_check CLEAN, one push. Handoff: per path, cause + fix, and the four keys the window reruns after merge.
STRETCH: a `box_keys_smoke` key that runs each read-only key with --limit 1 and reports exit code + bytes, so a dead key shows up in one request.
END OF BLOCK
```

### W165.4 — THE 01Z MEMORY COLLISION: CLEAR IT SO THE PRODUCER AND CHALLENGER CAN INSTALL

```
W165.4 - RUNNING R1 - MODEL: Sonnet - ~2 h
PURPOSE: 163.4 put eight big jobs under one shared lock, but the gate still failed on 12-19: 218 MB at 01Z. src/prediction_market_bot/run_pregame.py
(214 MB, cron 25 1 * * *, logs/pregame_late_cron.log) is NOT under the lock and overlapped scripts/run_nhl_shadow_staked.py (160 MB). Until every
evening hour holds >= 280 MB, the board producer and challenger cannot install: every engine price on the board waits on this.

READ FIRST: COMMON_RULES_W165, src/prediction_market_bot/big_lock.py, 163.4's handoff (W163_4), RUNTIME_REGISTRY.toml entries for run_pregame.py and
run_nhl_shadow_staked.py, deploy/cron.conf, 04_EXECUTION/BOX_TASKS/results/20261219T041441Z_mem_sample_read.md (the hourly table).
1. What run_pregame.py at 01:25Z is, which sport it serves and whether that sport is in season. If it serves MLB (idle until spring), pause it
   for the off-season with a dated reason (RUNTIME_REGISTRY, the same PR).
   If it serves a live arm, put it under big_lock.
2. Every other job over 100 MB starting 00Z-07Z: under the lock or justified in one line.
3. Projection per evening hour after the change, plus the producer and challenger's measured peaks (162.1 / 163.5: ~155 MB NHL, ~61 MB idle).
   The answer to "install tonight: yes / no".
4. prepush_check CLEAN, one push. The window deploys and reads back one evening (mem_sample_read).
STRETCH: the gate status as one line in the session scan.
END OF BLOCK
```

### W165.5 — THE PROP-SHAPE ROUTE TABLE: THREE WAVES OF RESULTS BECOME HOW EACH LADDER IS PRICED

```
W165.5 - DEPTH D5(b) applied - MODEL: Sonnet - ~3 h
PURPOSE: the doctrine says a test result is a route, never a stop. Three waves measured per stat which shape prices a prop ladder best at
market level:
- NFL receiving yards / receptions: engine shape (163.2);
- NFL rushing yards: a zero-inflated lognormal, the generic hurdle (163.2);
- NFL passing yards: anything, all within noise;
- NHL goals / points / shots: generic Poisson (164.4, 451 games);
- NBA: generic at market level within 0.010 (162.2).
Nothing uses those findings yet. Build the frozen route table and the selector, so every prop row the challenger logs is priced by the measured
shape for its (sport, stat), with the evidence id on the row.

READ FIRST: COMMON_RULES_W165, RESULT_W162_2.md, RESULT_W163_2.md, 164.4's RESULT (PR #823), 164.2's anchor(..., player_rungs=True)
(PR #820: work from that branch read-only until 165.1 lands it), board_draws/challenger.py (prop rows), 12_EXPLORATORY/nfl_props_shape/shape.py
(the hurdle families), HYPOTHESIS_DOCTRINE (where each result is registered).
1. New board_draws/prop_shapes.py, a frozen table (sport, stat) -> {shape: engine_rung | hurdle_lognormal | hurdle_gamma | poisson | nb | normal,
   params, evidence: RESULT id + n games + log-loss vs mid}.
   - Unmeasured (sport, stat) pairs default to the generic at market level, flagged "unmeasured".
   - Changing a row needs a new evidence id.
2. A selector price_prop_ladder(g_or_none, sport, stat, rungs, quotes):
   - engine_rung uses anchor(..., player_rungs=True);
   - the generic families take the level from the main rung, as 163.2 did;
   - a test reproduces 163.2's RECYDS engine_rung column and its RSHYDS hurdle column from the cached data.
3. Challenger: prop rows get shape + evidence id columns (ledger v2 additions, None when OFF). Default OFF.
4. HYPOTHESIS_DOCTRINE: one line per routed (sport, stat), "routed to <shape> (evidence)", in routing words.
5. prepush_check CLEAN, one push. Handoff: the table, which rows are measured vs unmeasured, and the next measurement each unmeasured row needs.
STRETCH: the same table for parlays. Same-game player x team correlations measured so far (161.4 NBA, 164.4 NHL stretch, if run) -> which
correlation version prices each combo family.
END OF BLOCK
```

### NEXT UP — 165.6 and 165.7 (forward work, added 12-18 20:55 PT): paste each into the FIRST terminal that finishes (165.1 and 165.4 are ~2 h)

### W165.6 — NBA PROPS: DOES THE ENGINE SHAPE EARN ANYWHERE? (the answer the box timed out on, run locally)

```
W165.6 - DEPTH D5(b) - MODEL: Sonnet - ~3 h (collection capped at 60 minutes)
PURPOSE: the engine earns per stat. NFL receiving yards / receptions earn (163.2); NHL props earn nothing (164.4, 451 games). NBA is unanswered:
162.2 ran only the generic column (within +0.010 of the market on 40 games), and the box's engine column timed out (props_parlays_score_read,
exit 124). The NBA engine runs locally: #799 ran 428 games with v4_pam. Run 163.2's exact test on NBA props here, not on the box. That decides
which NBA stats the engine shape prices and which a generic one does.

READ FIRST: COMMON_RULES_W165, RESULT_W162_2.md + RESULT_W163_2.md (the method: mid / generic / engine / engine_rung, paired, game-clustered),
12_EXPLORATORY/nfl_props_shape/ (copy collect.py with its historical fallback, score.py, shape.py into 12_EXPLORATORY/nba_props_shape/),
nba_engine/board_draws_nba.BoardDrawsCache (v4_pam) + the w161_4_nba_a correction, board_draws/anchor.py (player_rungs=True if #820 has landed; else
163.2's tilt), Kalshi KXNBAPTS / REB / AST / 3PT.
1. Collect newest first, HARD CAP 60 minutes. Games after Nov 6 are allowed (props are in no frozen test). Count before scoring.
2. Columns: mid; generic at main-rung level (NB / Poisson for counts, a skewed family for points); engine (v4_pam, anchored on game lines);
   engine_rung (engine tilted to the player's main rung); engine_rung + w161_4_nba_a.
   Selection on the earlier half of the dates, scoring on the later half.
3. RESULT_W165_6.md: per stat, which shape earns, in routing words, with n and intervals. These rows feed 165.5's route table.
4. prepush_check CLEAN, one push, handoff.
STRETCH: NBA same-player points x threes and points x rebounds, realised vs engine_rung draws (the pot-of-gold correlations), on the same games.
END OF BLOCK
```

### W165.7 — NFL SAME-GAME PARLAYS: PRICE THE CORRELATIONS WHERE THE ENGINE EARNS (pot of gold)

```
W165.7 - BREADTH B4 / DEPTH D5(b) - MODEL: Sonnet - ~3 h (collection capped at 60 minutes)
PURPOSE: the pot of gold is same-game parlays priced off the retail flow. NFL is where the engine's shape earns (receiving yards, receptions,
163.2). A parlay of those legs is priced by their joint distribution, and that has never been measured against what happened. Measure the realised
same-game correlations behind the common NFL parlay legs, compare them with the engine draws at market level, and fix the joint if it is off.
This is what makes a combo price right before the runner (165.2) logs a single one.

READ FIRST: COMMON_RULES_W165, RESULT_W163_2.md (engine_rung on NFL props), nfl_engine/player_layer.py + draws_adapter.nfl_game_draws,
12_EXPLORATORY/joint_structure/ (161.4's NBA atlas: copy its method), board_draws/price.py (price_combo, weights), nflverse weekly stats (local, $0).
1. Realised correlations (2025 season + 2026 to date; games after Nov 6 allowed, no frozen test covers them), game-clustered:
   QB pass yds x top WR rec yds; WR rec yds x team total; WR receptions x rec yds (same player); RB rush yds x margin; anytime TD x team total.
2. The same pairs under engine draws (anchored on game lines), and under engine_rung (tilted to the players' main rungs).
3. Rank by price impact on a typical 2-3 leg same-game combo, and fix the top pairs in the NFL player layer as a versioned correction
   (w165_7_nfl_a), selected on train weeks, checked on held-out weeks. Default unchanged.
4. RESULT_W165_7.md: the atlas, the correction, held-out parlay-lift error before / after. Combo families now priced from measured structure.
5. prepush_check CLEAN, one push, handoff.
STRETCH: the same five pairs for any NFL combos with an RFQ answer in exp_output/COMBO_RFQ_DEMO: our joint p vs their answer.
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

