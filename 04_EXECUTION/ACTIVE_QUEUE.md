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

## ▶ NOW — WAVE 161 · SW-11 · five Sonnet blocks, 161.1-161.5 (operator 12-16 17:12 PT: "set up the next wave - 5 more")

**Wave 160 close (12-17 ~01:45Z).**
- **Merged:**
  - #796 (160.1): GameDraws contract, ticker -> Leg, one pricer, NBA / MLB adapters, dual-p record, challenger runner OFF.
  - #797 (160.5): NFL player layer on board_v3.
  - #795 (160.4): NHL GameDraws with skater / goalie layers.
  - #801: the `n` fix. Main had been red since #796 merged before its CI finished.
- **Still open:**
  - #799 (160.2-A, NBA v4_pam draws): main merged in by the window, CI re-running.
  - #798 (160.6, Muse feed): CI running. It is dark until you create ARCHIVE_READ_TOKEN.
  - #800 (160.3, MLB): draft, conflicts with main; 161.1 converges it.
- **What 160 measured (report only, NBA, 428 admissible games):**
  - Raw engine draws are worse than the frozen EXP-038 on moneyline, spread and team total. Moneyline Brier: draws 0.194, EXP-038 0.176,
    the Kalshi mid 0.153.
  - Rebounds / assists / threes are indistinguishable from serving.
  - Same-player points x threes correlation: 0.627 in the draws vs 0.539 realised.
  - MLB (2,429 games): the engine under-prices runs and over-prices batter props.

**The strategic read (shape memo `04_EXECUTION/WAVE_BLOCKS/SHAPE_W161.md`, audited before any block was written).**
- The market already prices liquid game lines better than either model. Your 10-21 decision says price = market + tested adjustments.
- So the engines' end-state job is not to set those levels. It is (a) the joint SHAPE that prices what the market prices thinly or not at all
  (alt lines, team totals, props, same-game and multigame parlays: the retail flow where the pot of gold starts), and (b) the DELTAS, where the
  engine disagrees with the market, as tested splits in the tree.
- Wave 161 builds that.
- **Window catch the auditor missed:** nothing on the box writes the draws store, so no engine price can ever log, whatever we switch on. 161.3 builds
  the daily producer.

**Pillars:**
- DEPTH: D5(b) applied (161.2, 161.4) and D6 (161.3: engine price reaches the ledger every evening).
- BREADTH: B1 / B4 (161.5: fast-lane families registered with a price source).
- RUNNING: R1 (161.3 producer).
- PROOF: P3 (161.5: the anchored PREREG draft with a power calendar).

**Pushback (window).**
- **No approval of the per-sport "engine p vs serving p" PREREG drafts (NBA / NHL / NFL BOARD_1).** After 161.2 the right comparison is
  anchored p plus its tested deltas. Freezing raw-engine tests now would be rework.
- **The auditor said switch the challenger on now.** That is impossible until 161.3, because no draws exist on the box. It goes on the first green
  evening after 161.3 lands, and gains `anchored_p` when 161.2 lands.
- **Not here:**
  - Look 3 and the DEMO_BOOK_PRICING ruling (tonight's 04:05Z read; your call);
  - NHL routing v2 (your call after Look 3);
  - MLB depth (idle until spring; MLB is used only as a correlation lab).

**Surface:** +1 component, the producer (161.3), registered `paused`; the challenger stays `paused`. The window installs both on one green evening.
**Dependencies:** all five start together.
- The window merges #799 (it holds board_draws_nba.py) before 161.3 / 161.4 start; if it is not merged, both branch from #799.
- 161.3's box runs wait for the window to merge its PR.
- Interfaces are frozen in COMMON_RULES_W161 §1; 161.4 / 161.5 code against the `anchor()` stub until 161.2 pushes.
- 161.2 and 161.4 read #799's v4_pam draws: from main if merged, else from its branch, read-only.

**Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W161.md`. **Pre-flight:** `04_EXECUTION/WAVE_BLOCKS/PREFLIGHT_W161.md`.
**Audited:** shape memo SHAPE OK WITH CHANGES (6 applied, plus the window's producer catch). Blocks SEND WITH CHANGES: 7 must-fix and 3 nits, all applied. Three of the must-fixes were window tactical misses, logged as W110: the frozen engine_v2, the NFL shim, the box_tasks allowlist. **Gate:** wave_preflight_check CLEAN at 7ea3193 (after the window merged #799).

### W161.1 — ONE CONTRACT, ONE PRICER: CONVERGE WAVE 160 (MLB onto the contract, legacy pricers to shims, the NBA tie leak)

```
W161.1 - DEPTH D5(a) (one pricer, correct settlement) - MODEL: Sonnet - ~3 h
PURPOSE: four pricers still exist: nba_engine/sgp_price.price_combo, nba_engine/combo_price.price_kalshi_combo, nfl_engine/combo_price.price_combo,
board_draws/price.py; mlb_engine/joint_board.joint_leg is a fifth. MLB's branch (#800) carries a stand-in GameDraws. Settlement must be exact in
every sport's draws (home ML + away ML = 1 where the sport cannot tie), because anchoring (161.2) matches the ML pair. #799's v4_pam path breaks
ties in board_draws_nba._break_ties with a coin flip; the legacy from_nba path leaks ties (GG-2083). Anchoring must run through ONE pricer on
correctly settled draws, or it gets built four times.

READ FIRST: COMMON_RULES_W161 (ownership §2), PR #800 (branch session/20261216T032137Z-w160-3-mlb-board-draws) + 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261216T0500Z_W160_3.md,
board_draws/contract.py, price.py, adapters.py, the deprecation list in SESSION_HANDOFF_20261216T0400Z_W160_1.md, nba_engine/engine_v2.py (simulate),
GG-2083 in GOVERNANCE_GAP_LOG (on #799 and on #800: the same id twice), scripts/lib/gg_id_uniqueness_check.py.
1. #800: merge main INTO the branch (never force-push). Replace its stand-in GameDraws with board_draws.contract.GameDraws via adapters.from_mlb.
   Re-run its 2,429-game backtest on the same seeds and prove the numbers are unchanged to 1e-9. Mark it ready; the window merges.
2. The duplicate GG-2083: the entry that reaches main first keeps the id; give the other the next free id (uniqueness check green). Fix every reference.
3. Settlement. Do NOT edit engine_v2 / engine_v4*: engine_v2.simulate feeds frozen EXP-047 (pregame_shadow/nba_engine_props_forecaster.py)
   and GG-2083's own Fix line says v2 is pinned.
   - Test home ML + away ML = 1 (to 1e-12) on board_draws_nba draws.
   - Replace the coin flip with an overtime model ONLY inside board_draws_nba._break_ties: one hunk, named in the PR so 161.4 merges it.
   - Leave the from_nba / nba_combo_shadow path unchanged; log its leak under GG-2083 for the window.
   - Same settlement test per sport on its GameDraws: NHL OT / shootout, NFL ties allowed, MLB extras.
4. The NBA legacy pricers (sgp_price.price_combo, combo_price.price_kalshi_combo) become thin shims over board_draws/price.py: same import paths,
   signatures and outputs.
   - BEFORE editing, capture golden fixtures from every caller (grep -rn each name in src/ scripts/ tests/; incident rule GG-072: every consumer).
   - After: equal to 1e-9.
   - scripts/nba_combo_shadow.py is live (RUNTIME_REGISTRY): add a TO RUN box readback line for the window.
5. Do NOT shim nfl_engine/combo_price: it prices exactly over the board's support points, with fractional player-leg vectors, and nfl_v3_challenger.py
   imports its _holds and parse_leg. List it, and mlb_engine/joint_board.joint_leg, with the exact gap to price.py (what it would take, what changes).
6. Handoff: pricers before -> after (count), consumers enumerated, settlement per sport, pattern_sweep (every doc that names a retired pricer;
   adapters.from_nba's docstring wrongly says "ties already broken there").
STRETCH: pin every sport's ladder monotonicity in the draws (P(total >= k) non-increasing in k, spreads likewise) as a property test in price.py's test file.
END OF BLOCK
```

### W161.2 — MARKET-ANCHORED DRAWS: THE PRICING CORE, WITH ITS ACCEPTANCE TEST

```
W161.2 - DEPTH D5(b) applied / D6 (market state + simulation joined) - MODEL: Sonnet - ~3 h+
PURPOSE: Earl's 10-21 rule is price = the market's probability + tested adjustments. The market prices liquid lines better than any engine we have
(NBA ML Brier: draws 0.194, EXP-038 0.176, Kalshi mid 0.153). Build the core that keeps the market's levels and the engine's joint shape:
reweight each GameDraws (exponential tilt, minimum KL) so its liquid legs land inside their quoted bid/ask bands. Every alt line, team total,
prop and parlay then prices consistently with the market from one draw set. This is the pricing core of the pot of gold.

READ FIRST: COMMON_RULES_W161 §1 (the frozen Quote / AnchoredDraws / anchor() / weighted-price interfaces) and §3 (admissibility),
SHAPE_W161 audit points 4-5, board_draws/price.py, quant/sgp.py, contract.py, legs.py, nfl_engine/draws_adapter.nfl_game_draws (NFL draws are
conditioned on the line NUMBERS, not the quoted prices: assert ~identity on the main spread and total only, not on ML), quant/props_candles.py,
scripts/kalshi_thin_history_fetch.py, scripts/archive_market_prices.py (PRICE_ARCHIVE row schema), 12_EXPLORATORY/nba_board_draws/RESULT_W160_2A.md (PR #799).
1. board_draws/quotes.py: Quote, plus quotes_at() over PRICE_ARCHIVE rows and historical Kalshi candles (public, $0).
   - Point in time: ts <= decision_ts. Staleness and depth filters, with the defaults justified in the docstring.
   - Consistency projection BEFORE anchoring: monotone ladders (isotonic over strikes); home + away ML bands intersect the simplex. Record each
     adjustment in residuals.
2. board_draws/anchor.py: anchor() per the frozen signature.
   - Tilt on smooth statistics only (margin, total, home and away team totals, standardized), never on step indicators.
   - Solve the convex dual so every anchoring leg's weighted p lies in [bid, ask] (inequality constraints, tolerance), minimizing KL to uniform.
   - Anchor on the MAIN lines: ML, the main spread, the main total (main = tightest quoted band, then greatest depth).
   - No feasible solution, or ESS below the floor: status infeasible / fallback_raw, uniform weights, residuals recorded. Justify the floor.
   - Integer lines: push / settlement per legs.py as it stands (GG-2084 is 161.5's; flag any leg it touches).
3. price.py: optional weights everywhere. With w=None, the output is identical to today's to 1e-12 (golden).
   - MC se under weights: sqrt(sum w^2 (x - p)^2).
   - `resolved` uses ESS, not n.
4. ACCEPTANCE (report only, no verdict).
   - Population: admissible games (tipped before 2026-11-06T01:03Z) with quotes at tip - 1 h on all three main lines AND at least one held-out
     leg (alt spread, alt total, team total, a player prop).
   - First count coverage per sport and family. If NBA has fewer than 100 such games, add NHL / NFL games from before the floor.
   - Score the held-out legs three ways: anchored p, raw draws p, and the held-out leg's own mid (the bar). Log loss and Brier, game-clustered 90%
     intervals; ESS distribution; percent fallback.
   - NBA draws: v4_pam via nba_engine/board_draws_nba.BoardDrawsCache (#799).
5. One memory and time line: anchor() on 20,000 draws, measured.
   Handoff: residual and fallback rates, the acceptance table, and what the 161.3 runner should pass as anchor_fn.
STRETCH: price the historically quoted same-game combos (if any existed before the floor) anchored vs raw: counts and log loss, report only.
END OF BLOCK
```

### W161.3 — THE DAILY DRAWS PRODUCER AND CHALLENGER v2 WITH A BOARD MODE (the missing foundation)

```
W161.3 - RUNNING R1 / DEPTH D6 / BREADTH B4 - MODEL: Sonnet - ~3 h
PURPOSE: no engine price can reach a ledger today. board_draws.store.save has no caller outside store.py, and scripts/run_board_challenger.py needs
--draws-root, which nothing fills. Build the one producer: every evening, each in-season sport's engine emits GameDraws for the slate as of decision
time and saves them. The challenger reads them beside serving prices. A board mode logs families with no serving price at all (the fast lane).
Built, tested, measured on the box; the window installs.

READ FIRST: COMMON_RULES_W161 (§1 ledger v2, §4 install rule), board_draws/store.py, challenger.py, scripts/run_board_challenger.py and its
RUNTIME_REGISTRY entry (key "cron|manual (default OFF, never scheduled)|scripts/run_board_challenger.py"), nba_engine/board_draws_nba.py (#799;
BoardDrawsCache), nhl_engine/board_draws_v1.emit_game_draws, nfl_engine/draws_adapter.nfl_game_draws (it takes the market line and total: read them point in
time from PRICE_ARCHIVE), the box inputs each one needs (rosters, PAM pit, NHL goalie snapshots from the Muse vendor), 12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.md.
1. new board_draws/producers.py: sport -> producer(game, as_of) -> GameDraws for NBA, NHL, NFL. MLB is registered and skips with reason "idle".
   - Inputs only from what is on the box at as_of, stamped in inputs_stamp.
   - Seeds derived from (game_id, as_of).
2. new scripts/board_draws_produce.py --sport --as-of [--games] [--dry-run].
   - The slate comes from Kalshi open events (public) or the sport's schedule feed.
   - It writes the store and prints one JSON summary line: games, written, skipped by reason, seconds, peak RSS.
   - Draw count and retention are chosen against memory. Measure the store bytes per game and per night; store.py gets a prune (> N days), with N justified.
3. challenger.py v2: ledger v2 fields; run(..., anchor_fn=None). When anchor_fn is given, fill anchored_p and the rest; a v1 reader reads v2 rows.
   - Board mode (--board): rows for every open ticker of the slate that legs.parse_ticker prices, with serving_p None.
   - family / market_type come from the registry, else "unregistered:<series>".
   - Engine route: on anchored_p when anchor_fn is given, else on the raw engine p, flagged `raw_engine`. With no serving p, only the engine route is recorded.
   - Rows are bounded per run; justify the cap.
   - Producers take a `joint_version` argument (default = today's layer) so 161.4's corrections are selectable by id.
4. On the box, measure, do not install. BOX_TASKS runs only argument-free allowlisted commands as they stand on main (scripts/box_tasks.py).
   - Add one allowlist key per run: nba / nhl / nfl dry-run, the scratch run, and the scratch challenger. Run each under systemd-run MemoryMax,
     like pooled_1_counts_read.
   - box_tasks.py is yours for these keys. The box runs need the window to merge your PR first; if it is not merged by hour 2, hand them off as TO RUN lines.
   - One request per push, outside 16Z-04Z (02Z-04Z is inside the blackout).
   - Record peak RSS and seconds per sport; the scratch run plus the challenger (shadow + board mode) gives a row count.
   - RUNTIME_REGISTRY entries status paused, with the proposed schedule (pre-slate, outside the memory lows), alarm and max_age_h.
5. Handoff: the exact install line for the window (one green evening), memory numbers per sport, rows per evening expected (shadow / board).
STRETCH: NHL period and team-total families end to end in board mode, on the scratch store.
END OF BLOCK
```

### W161.4 — JOINT STRUCTURE: CORRELATIONS MEASURED AND FIXED ON ANCHORED DRAWS (what makes props and parlays price right)

```
W161.4 - DEPTH D5(b) (cross-reference / cluster components applied) - MODEL: Sonnet - ~3 h
PURPOSE: anchoring fixes levels, not shape, and tilting passes the engine's dependence straight into parlay prices. #799 measured same-player points x threes
at 0.627 in the draws vs 0.539 realised; MLB's run / prop mix is off (#800). Every same-game parlay and prop the pot of gold prices inherits these
errors. Measure the joint structure that drives parlay prices, fix it in the player layers, and prove the marginals did not break.

READ FIRST: COMMON_RULES_W161 (§1: code against the anchor() stub until 161.2 pushes; then re-run on real anchor weights), RESULT_W160_2A.md (#799),
nba_engine/board_draws_nba.py + joint.py, nhl_engine/player_layer_v1.py, nfl_engine/player_layer.py, the #800 handoff (MLB numbers), quant/sgp.py.
1. A correlation atlas on admissible games (before 2026-11-06T01:03Z), realised vs draws (raw, and under anchor weights), game-clustered intervals.
   - NBA: same-player pts x 3pm / pts x reb / pts x ast / reb x ast, teammates' points (usage), player x team total, player x margin, margin x total.
   - NHL: skater points x team goals, team goals by period.
   - NFL: QB pass yards x top receiver yards, RB rush yards x margin, player x team total, where the data supports it.
   - MLB, measure only: batter H / TB x team runs, pitcher K x opponent runs.
2. Rank by PRICE IMPACT, not by correlation size: for each pair, the change in a typical 2-leg same-game parlay price if the correlation were right.
3. Fix the top pairs in the NBA and NHL player layers (NFL if the data holds).
   - A versioned correction (e.g. scaling the shared component or a copula correlation), fitted on train dates, checked on held-out dates.
   - Today's default is unchanged; the new version is selectable by id, for the challenger to read.
4. Held-out report:
   - parlay-lift error before / after;
   - the props' marginal Brier unchanged within noise (proof the marginals did not break);
   - repeated on anchored draws once 161.2 pushes.
5. Handoff: the atlas, the correction ids, and which parlay families are now priced from corrected structure.
STRETCH: the same-night cross-game check (realised correlation between different games' outcomes, expected ~0) to validate multigame pricing.
END OF BLOCK
```

### W161.5 — THE FAST LANE REGISTERED, THE STRIKE RULE SETTLED, AND THE ANCHORED-DELTA SPLIT WITH ITS PREREG DRAFT

```
W161.5 - BREADTH B1 / B4 / PROOF P3 / DEPTH D5(b) - MODEL: Sonnet - ~3 h
PURPOSE: the 12-16 series survey counts 140 NBA series and 13,285 open markets; the registry covers 8 game-scoped NBA families. Win margin, PRA,
halves / quarters spread / total / team total, steals and double-doubles are unregistered: the retail flow where the pot of gold starts. Two
statements of the strike rule (GG-2084: "YES iff value > N" vs titles "N+") put every price at risk. Register the families the draws can
price, settle the rule from settled markets, and measure where the engine-vs-market delta could be a split, feeding one anchored PREREG draft.

READ FIRST: COMMON_RULES_W161, 12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.md, board_draws/legs.py, c5_execution/market_type_registry.py,
GG-2084, HYPOTHESIS_DOCTRINE I.6 (B-198: pooled at split level, sequential, power, decision date), PREREG_DRAFT_NBA_BOARD_1 / NHL_BOARD_1 /
NFL_BOARD_1 / NFL_PROPS_FASTLANE_1 / POT_OF_GOLD_NFL_POOLED, RESULT_W160_2A.md.
1. GG-2084: settle the rule from settled markets (public API) of games before 2026-11-06T01:03Z ONLY.
   - Families: NBA and NFL fully (3+ families each); NHL / MLB one family each. Result plus the realised stat gives YES as >N or >=N per family.
   - One rule table in legs.py, tested on real settled tickers.
   - If the settled evidence changes the rule for any family, do NOT change the parse used by priced paths (nba_combo_shadow is live): route the
     change to the window as a GG with the evidence.
   - Other files that state the rule get a GG / T each (not yours), listed under pattern_sweep.
2. legs.py: parse the survey's game-scoped unregistered families the draws can price.
   - Families: win margin, PRA and other derived stats the player layers carry; 1H / 2H / quarter lines where periods exist; NHL periods / team totals;
     NFL props per 160.5.
   - Real-ticker fixtures for each.
   - Families the draws cannot price are listed with the missing piece.
3. market_type_registry.py: register these as cells, price source "anchored draws (raw-engine fallback flagged)", status not yet logging, band
   by the horizon rule. Write ONE combined pooled PREREG DRAFT for the family groups (B-198), committed as DRAFT; the window commits it before any first row.
4. The anchored-delta split (exploratory, report only).
   - On the 428 admissible NBA games, ML plus the main spread / total only. Use 161.2's quotes cache once it is pushed, so two blocks do not
     both fetch candles; until then work on the 397 moneyline mids:
     - key 1: RAW engine p - devigged market p, binned per family, per arm, net after costs under the router's own arm entry rules,
       game-clustered intervals;
     - key 2: anchored p - retail quote, as counts only (how many illiquid legs and parlays carried a quote before the floor).
   - Power per bin: the n needed for 80% power at the observed sd, and the date that n arrives at current volume.
5. The anchored-comparison PREREG DRAFT: router(anchored p + the delta split) vs router(serving p).
   - Pooled per B-198, using the power numbers from step 4.
   - For Earl's approval at wave close; the window brings it.
   - HYPOTHESIS_DOCTRINE line in the same PR.
STRETCH: KXNBATOTALPRECISE / "PROT" variants: define what they are from their rules text and settled examples (no parsing unless the rule is clear).
END OF BLOCK
```

## Needs your decision
> **SW-11 12-17 ~02:30Z (Wave 161):** nothing new to decide now. At wave close the window brings you ONE PREREG draft to approve: the router on
> anchored prices plus the tested engine deltas vs the router on serving prices (161.5). It replaces the three per-sport raw-engine drafts, which stay held.
> Still open: ARCHIVE_READ_TOKEN (below), and your DEMO_BOOK_PRICING ruling after tonight's Look 3.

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

