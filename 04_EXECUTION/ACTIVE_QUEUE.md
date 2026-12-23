# Active queue — the only prompt file to read

> **Wave 171 is out (SW-12, 2026-12-22): five blocks below, 171.1-171.5. No decision is waiting on Earl. Box memory NOT green.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## SW-12 goals (set 12-22, plan is to finish at Wave 180; operator 17:54 PT rejected a Jan 19 end)

The last five windows ran 20, 20, 30, 20 and 20 waves. SW-12 plans nine more and is ready to hand off at any wave close.

| # | Goal | Done when | Gate |
|---|---|---|---|
| 1 | Find who overpays, and why they would pay us | 3 new ideas through a first real test; each names the payer, the dollars and what kills it | one by 173, three by 177 |
| 2 | Spend games on few questions | every live test has a reachable date or is parked; 1-2 pooled questions chosen | 173 |
| 3 | One NBA path end to end (data, decision, fill, lesson) | a row is traced through all seven layers and its result changes or confirms a route | 178 |
| 4 | Execution truth without real money | posted prices replayed on historical trades with best / worst fill bounds; one-page case to the operator | replay 176, page 180 |
| 5 | MLB questions ready before opening day | 2-3 questions drafted with sample sizes | 179 |

**Every wave:** at least 3 of 5 blocks serve goals 1, 2 or 4. Every close states which goal moved and by what number; two closes with none = the plan
changes, unprompted. **Early handoff:** SW-12 repeats a mistake already in its log, or the operator has to make the same strategic catch twice.
**After 180:** the 01-05 and 01-19 late-entry looks belong to SW-13 and are handed over with the exact read rule and what each result does.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Status: OPEN gaps **87 on 2026-12-22 (192 on 12-21; 214 peak 12-05) — under 100 reached.** A gap stays OPEN only while it is consequential now (operator 12-21 21:35 / 21:37 PT); closures carry evidence or a retirement reason (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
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

**Verified against:** `origin/main` 6cbdeb6c, GitHub REST and box results, 2026-12-22 ~22:00Z (SW-12). Each row carries the date of the read under it.

| Fact | Value | Read |
|---|---|---|
| Wave 170 | #863 merged 21:20Z (before 12-23T00:00Z); #856-#862 closed or merged | GitHub REST 12-22 |
| Highest GG / ADR / EXP | GG-2166 · ADR-0079 · EXP-047 (never pre-assigned here) | SW-11 handoff 12-22 |
| Gap log | **86 OPEN** | live grep 12-22 23Z |
| Registry | **171 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 91 not built** | registry code 12-22 |
| Box code | HEAD = origin/main | `deploy_truth_read` 20261222T051520Z |
| Capital | **$0 real.** Kelly 0 on every live band; flat demo stakes only | code 12-22 |
| Open PRs | #824 (W165.4) · #800 (W160.3) · #686 (parked draft) | GitHub REST 12-22 |

---

## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-12 from Wave 171, 2026-12-22 →**; SW-11 ran Waves 151 → 170. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*The previous sitrep and table are archived verbatim in ACTIVE_QUEUE_ARCHIVE.md ("SW-12 prune, 2026-12-22").*

### 📏 DISTANCE TO OPTIMUM — SW-12 opening read, 2026-12-22 (**repo side fresh; box side still to come after 04Z**)

| Measure | Value | Box or code read it rests on |
|---|---|---|
| B1 | **77 / 171** (was 77 / 129: the board grew 12-16, the running count did not) | code 12-22 |
| B1H | 65 writing | **box 12-09, 13 days old** |
| B2 · B3 · B4 | 22 / 40 · 5 of 5 bands · 6 props families, 1 parlay family | code 12-22 |
| D5b applied | NFL 18 of 27 · NBA 11 of 17 · NHL 8 of 12 · MLB none | seats, 12-17 |
| D6 | 14 / 129 loose | **box 12-04, 18 days old** |
| E1 · E2 · E3 | 6.5% of 6,931 filled · +$0.049 a contract · fills 52.1% vs non-fills 48.4% | **box 12-03, 19 days old** |
| E, history replay | taker net spans 0 on every arm: RIDE +0.0076, FADE +0.0068, MOMENTUM +0.0121 | box 20261222T042642Z |
| P2 | **13 second looks read today: 9 hypotheses closed, 4 unresolved, 0 passed** | box 20261222T215033Z |
| P3 | H-DESK-LATE-1 / MID-1 **01-05**; EXP-045 01-12 | pre-registrations |
| R2 built, not running | **150**: switch 65 (35 of them Muse files with no reader) · no path 50 · approval 18 · memory 10 · look 4 · defect 2 · season 1 | code 12-22 |
| Box memory | NOT green: 216 / 167 / 220 MB at 00Z / 01Z / 02Z against 280 | box 20261222T045740Z |
| Disk | 77%, +0.5 points a day, **90% in 26 days** | box 20261222T053352Z |

### The five look dates that had passed

| Look | What happened |
|---|---|
| E03, E04 (NFL cells) | Scored by the box, never read. Read today, above. |
| E07, E08 (NBA engines) | Never missed. The registry carried a superseded date; the frozen pre-registrations say 01-31 and 04-20. Corrected. |
| H-INPLAY-NFL-1 | **Dead recorder.** Blind since ESPN blocked the box on 12-04 (GG-2037). It cannot reach 40 games this season. |

---

## ▶ NOW — WAVE 171 · SW-12 · five blocks, 171.1-171.5 (operator 12-22 14:25 PT: "Proceed with recommendations for those tactical matters that require operating decisions. Give me 5 blocks to send for the next wave")

**What 171 is for.** Judge the wave by how much uncertainty it removes. Three blocks end in a number that can kill a thesis this week; one makes
silent tests visible; one frees the memory and disk that gate everything built and not running.

- **171.1** makes a dead recorder or an unread look impossible to miss.
- **171.2** decides whether "sell long combos" is worth another wave. The window already ran the volume test on the committed sample:
  volume is there, and the markup sits where legs share a game, not in the clean cross-game combos the PDTP named.
- **171.3** cuts the box's biggest evening memory user and the disk's biggest files, and says which built switches are really worth flipping.
- **171.4** tests thin-market fair value on 510,294 rows already in the repo.
- **171.5** gives PAM its first pooled test as a route, on 2025-26 games.

**Pillars:** PROOF (171.1, 171.2, 171.4) · DEPTH (171.5) · PLUMBING (171.3, the one allowed).

**Dependencies:** none. Every input below was read today on origin/main or on Kalshi's public API. No block needs the box to finish; new box
keys are handed off as TO RUN and the window runs them.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` and `/session-end`. Challenger only, Kelly 0, no order, no install, no switch
turned on. Exploratory results are labelled EXPLORATORY. A new pre-registration is a DRAFT; the window freezes it.

| Block | Owns |
|---|---|
| 171.1 | new `scripts/forward_look_ledger.py`, new `04_EXECUTION/LOOKS_READ.json`, new `tests/test_w171_1_forward_look_ledger.py`, `scripts/proof_scoreboard.py`, `scripts/wave_preflight_check.py`, `tests/test_wave_preflight_check.py`, `src/prediction_market_bot/c5_execution/market_type_registry.py` (closed hypotheses only) |
| 171.2 | `12_EXPLORATORY/pot_of_gold/` (new files only) |
| 171.3 | new `04_EXECUTION/SWITCH_ORDER_W171_3.md`, `scripts/nba_combo_shadow.py`, `scripts/run_ride_board.py`, `src/prediction_market_bot/disk_retention.py`, `scripts/running_inventory.py`, `02_ARCHITECTURE_DESIGN/RUNNING_INVENTORY.json`, and their tests |
| 171.4 | new `12_EXPLORATORY/thin_fair_value/` |
| 171.5 | new `12_EXPLORATORY/nba_depth_pool/` |

Shared: `scripts/box_tasks.py` (each block adds only its own read keys); `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` (each block adds only its own row).

---

### W171.1 — THE FORWARD-LOOK LEDGER, AND THE INPUTS CHECK

```
W171.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — P3 and P1. Thirteen second looks were scored on the box between about 12-15 and 12-22 and nobody read them; the NFL in-play
recorder has been blind since 12-04 and its look date passed quietly. Build the one read that turns both of those red at every wave close.
METHODS: M4 (looks over time, peeking), M9 (streaming, measured peak). Work as the leading expert in clinical-trial data monitoring: an
enrolment and endpoint tracker that never sees an outcome.
Inputs:
- `scripts/proof_scoreboard.py` on main today: 71 live rows, 31 with a look date, 42 with a modal outcome. Repo read, no pull.
- `04_EXECUTION/BOX_TASKS/results/20261222T215033Z_first_look_verdicts_read.md`: 25 released cells. Repo read, no pull.
- `04_EXECUTION/LOOK_DAY.md`: the 13 looks and their manifest names. Repo read, no pull.
- Box ledgers (exp_output, data/shadow, logs): reached only by your new box key. You build and test on fixtures.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M4 / M9; `scripts/proof_scoreboard.py` (FACTS, COUNTERS, live_rows);
`src/prediction_market_bot/pregame_shadow/silent_arms.py` (which sport had games); `scripts/forward_counts_read.py` (streaming counts, no
outcome); `scripts/running_inventory_read.py` (newest row per ledger); `scripts/first_look_verdicts_read.py`.

1. Fix the scoreboard's counters first (~20 min). In COUNTERS, H-DEPTH-PAM-7 and H-DEPTH-ARCH-1 are NBA hypotheses and H-DEPTH-PAM-8 is
   NHL; all three count NFL games. Correct them, check every other COUNTERS row against its pre-registration, and add a test that the
   counter's sport equals the sport named in the hypothesis row. Collapse double-listed hypotheses (EXP-036 / 037 / 038 beside EXP-038;
   EXP-044 / 044b / 044c beside EXP-044b and EXP-044c; E05, E07, E08 beside their EXP ids) to one row each, keeping every date and n.
2. Build the new `scripts/forward_look_ledger.py` (~75 min). One row per live hypothesis: id, sport, population start, n needed, next look,
   the job that records it, the ledger it writes, newest row time, nights with games and nights with rows since the start, n so far
   (games, never an outcome), projected n at season end (trailing 14-day rate), and one state:
   - RED-SILENT: the sport had games in the last 3 days and the ledger has no row.
   - RED-UNREAD: a release manifest `exp_output/CALIBRATION/release_manifests/<cell>.look<n>.json` exists and that cell and look are not in
     the new `04_EXECUTION/LOOKS_READ.json`.
   - RED-PAST: the look date is behind today and n is short.
   - NO-RECORDER: nothing installed writes its rows; name the switch or install it waits on.
   - UNREACHABLE: projected n at season end is under the n needed; print both.
   - OK.
   Reds first, then counts per state. It never prints a price, probability, outcome or score; a test proves a fixture's outcome field
   cannot change the output. Seed LOOKS_READ.json with the 25 cells and looks in the box result above, each with its result stem.
3. Box key (~15 min): `forward_look_ledger_read` (new), read-only, MemoryMax 200M, in `scripts/box_tasks.py` with its test. TO RUN by the window.
4. The Inputs check (~30 min). In `structure_findings` of `scripts/wave_preflight_check.py`: every block needs an `Inputs:` line followed by
   at least one entry; an entry that mentions a pull must state calls and rate, or minutes. Failing drafts exit 1. Add passing and failing
   fixtures to `tests/test_wave_preflight_check.py`. This wave's own section in ACTIVE_QUEUE.md must pass.
5. Record the closures in the registry (~30 min). In `src/prediction_market_bot/c5_execution/market_type_registry.py` add a
   ClosedHypothesis, following the W112.2 pattern already there, for: NFL_SPREAD T1-T3, NFL_TEAM_TOTAL T1-T3, NFL_GAME_TOTAL T3 (EXP-037,
   n=150) and NBA_GAME_TOTAL T1, NBA_TEAM_TOTAL T1 (EXP-038, n=400). First check whether the ten NBA cells closed earlier carry one; if not,
   add those too, from the same result file. Status stays SHADOW, closed_arms stays empty, frozen_label is RULED_OUT. No arm closes.

Do not: change any pre-registration, re-score anything, or propose parking a test; list the UNREACHABLE ones and the window decides.

Handoff (/session-end): counts per state on fixtures and repo-side, the UNREACHABLE and NO-RECORDER lists by id, the counter rows you corrected,
the registry cells changed, METHODS used, and what was not verified (the box run).
END OF BLOCK
```

### W171.2 — LONG COMBOS: IS THE MARKUP REAL ONCE YOU PRICE THE LEGS?

```
W171.2 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — the thesis the PDTP ranks first (T1, sell long combos) gets its three kill tests now, not in Waves 174-177. End with one line:
draft the forward test, or park it.
METHODS: M6 (dependence, overround), M3 (adverse selection), M4 (post-hoc cuts, few clusters). Work as the leading expert in same-game parlay
pricing. Search at most 10 minutes for how sportsbooks load correlation into parlay prices.
Inputs:
- `12_EXPLORATORY/pot_of_gold/w169_1_public_combos.jsonl.gz`: 13,877 settled combos over 45 nights, each with legs, price and contracts;
  sha256 starts a6b35f25. Repo read, no pull.
- `12_EXPLORATORY/pot_of_gold/volume_read_sw12.py`: the window's read of that sample today. Runs in seconds.
- Kalshi public API, GET /markets/candlesticks with comma-separated market_tickers, start_ts, end_ts, period_interval=1: checked today, it
  returns 1-minute bid and ask for settled legs. A burst got HTTP 429. Pull: 2,000 calls at 3 a second, about 12 minutes; cap 40 minutes.
- Kalshi public API, GET /markets for leg results: 48,586 legs at 100 a call, about 490 calls at 3 a second, 3 minutes.

WHERE THE WINDOW GOT TO (EXPLORATORY; the cuts were chosen after seeing the data). Seller's gain per contract before fee, contract-weighted:
  8+ legs, all                          +0.0034 [+0.0013, +0.0051], 6,367 combos, 154 paid out, $69,666 premium in the sample
  8+, 2+ games, some legs share a game  +0.0042 [+0.0031, +0.0052], 3,937 combos, 89 paid out
  8+, every leg in its own game         +0.0017 [-0.0040, +0.0061], 1,415 combos, 29 paid out
  5-7 legs                              -0.0297 [-0.0748, +0.0009]: the seller LOST on this cut
Volume does not kill the thesis. The clean cross-game claim in the PDTP is the weak part. The hypothesis to break: whoever sells these
overcharges for correlation between legs of the same game.

1. Reproduce the four rows above, then lock the analysis set (~15 min): all 1,415 own-game combos plus a random 600 of the shared-game ones
   (seed 171), 8+ legs only.
2. Price the legs at the moment of the trade (~45 min with the pull). One call per combo, window [trade - 10 min, trade]. Leg fair value = mid of
   the last candle at or before the trade, side-aware (NO leg = 1 - mid). Drop and count a combo with any leg missing or wider than 10c.
   Product P = the product of leg mids. Markup = traded price - P. Report the median and the contract-weighted mean by leg count
   (8-9, 10-11, 12+) and by the two groups, night-clustered 90% intervals.
3. Test the correlation story (~35 min). For shared-game combos compare three numbers: traded price, P, and the realised rate. If legs of one
   game help each other, the realised rate should sit above P. Report realised minus P and price minus realised. Then replace each
   same-game group's product with an empirical joint: for the most common same-game leg pairs in the sample, estimate the pair lift from
   the 13,877 combos' own settled legs (leg results through the public markets endpoint; reuse `fetch_markets` in `combo_public_settle.py`),
   shrink it toward 1, and re-price. If price minus realised is explained by lift, say so.
4. The winner's curse (~30 min). A paper seller asks P plus a margin of 0.25c, 0.5c and 1c. He gets the trade only when his ask is at or below
   the traded price. Score only those: net per contract after the maker fee from `src/prediction_market_bot/quant/money.py` (fee_rate with
   side "maker"; state the series multiplier you used), beside the trades he did not get. Adverse selection = the difference.
5. The night (~20 min). For the 1c-margin seller at 1 contract per combo: the worst night, the share of nights lost, dollars of collateral
   (1 - price) tied up per dollar earned, and how much of the worst night came from one shared leg.
6. The verdict (~20 min). KILL if the lower bound of net after fee for the trades won is at or below 0 in both groups. Otherwise write the new
   `12_EXPLORATORY/pot_of_gold/PREREG_DRAFT_COMBO_SELL_1.md` (DRAFT): one group, one margin, one measure, nights from the freeze on, n
   nights with the detectable effect, look dates, kill line and modal outcome. No recorder is needed: the trades of any past night can be
   pulled again at the look (169.1 pulled 11-07 on 12-21). Prove that by re-pulling one 5-minute window from 11-07 today.

Output: the new `12_EXPLORATORY/pot_of_gold/RESULT_W171_2.md`, scripts beside it, one HYPOTHESIS_DOCTRINE row. Nothing is quoted, ordered or sent.

Handoff (/session-end): the markup table, realised minus P, net for trades won and not won, the worst night, KILL or DRAFT in one line, METHODS used,
and what was not verified.
END OF BLOCK
```

### W171.3 — FREE THE BOX: THE TWO BIGGEST MEMORY AND DISK USERS, THEN THE SWITCH ORDER

```
W171.3 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING — moves R1 / R2. Three approved installs and every depth switch wait on 280 MB free in each hour 00Z-07Z. On 12-22 those hours
read 216, 167 and 220 MB. Disk is 77% and gains 0.5 points a day: 90% in 26 days. Fix the causes, not the schedule.
METHODS: M9 (streaming, peak per step, measured not assumed). Work as the leading expert in running many jobs on a 1 GB machine.
Inputs:
- `04_EXECUTION/BOX_TASKS/results/20261222T045740Z_mem_sample_read.md`: hourly minimum and the two biggest processes, 12-01 to 12-22.
- `04_EXECUTION/BOX_TASKS/results/20261222T053352Z_disk_read.md`: the 25 largest directories and files.
- `scripts/nba_combo_shadow.py` runs hourly at :41 and peaked at 233, 278, 298 and 327 MB in hours 03Z-06Z on 12-16.
- The box's ride_board decisions log is 1.4 GB; the comment above LOG_FIELDS in `scripts/run_ride_board.py` says no code reads it.
- Five idle MLB logs, about 1.6 GB: audit_mlb_t4 730 MB, audit_mlb_t4_edge_decisions 271, t4_mlb_cycle_log 245, t4_mlb_live_cron.log 200,
  audit_mlb 140. MLB has been paused since 12-09. No data pull in this block.

1. Combo writer under 150 MB (~70 min). Measure its peak per phase (market pages, box store, simulation, rows) on a fixture of a 10-game slate with
   `src/prediction_market_bot/memory_guard.py`. Then: keep only same-game or multi-game NBA combos while paging, never the whole page list;
   simulate, price and append one game at a time and free its draws. Output rows must be byte-identical to today's for the same seed
   and input: prove it with a golden test before and after. Report MB before and after, per phase.
2. Ride-board log (~30 min). Write a new file per UTC day (decisions_ plus the date), keep decision_id unique and the join to
   orders.jsonl intact, and add a retention target that compresses days older than 3. Recheck that nothing reads the old name
   (`scripts/state_of_the_bot.py` names it) and fix what does. The existing 1.4 GB file becomes one closed file for retention to compress. Nothing is deleted.
3. Idle MLB logs (~35 min). In `src/prediction_market_bot/disk_retention.py` the targets mlb_inplay_logs and audit_ledgers are HELD because "idle"
   was not provable. Prove it with a season gate: compress only when RUNTIME_REGISTRY.toml says t4-mlb is paused AND the file has not changed for 7
   days, with the retention module's own verify-then-swap. List every reader of each file and convert it to `io_jsonl` where it is in src/ or
   scripts/; leave any file with an unconverted reader HELD, with the reader named. An appender that finds only the .gz must start a new plain file, tested.
4. The switch order (~40 min). Of the 65 "switch"-gated R2 items, 35 are Muse files no code reads. In `scripts/running_inventory.py` give those
   their own gate, no_reader, regenerate with --write, and update the test. For the other 30 write the new `04_EXECUTION/SWITCH_ORDER_W171_3.md`: item, what it
   records, the live hypothesis it feeds, whether that hypothesis can reach its n this season, memory cost if a probe measured it, and one call:
   FLIP (feeds a test that can decide), HOLD, or RETIRE (dead timer, superseded runner, closed hypothesis). Sort FLIP by what it lets us decide.
5. Arithmetic (~10 min): projected hourly minimum 00Z-07Z after step 1, projected disk percent after steps 2 and 3, each against its gate.

Do not: turn anything on, change a cron, install, delete, or touch H-EXEC-4 / H-POOLED-1 order paths.

Handoff (/session-end): combo peak before and after, MB of disk each target frees, both projections against the gates, the FLIP list, box keys TO RUN,
METHODS used, and what was not verified on the box.
END OF BLOCK
```

### W171.4 — DO THIN BOOKS MISPRICE WHAT LIQUID BOOKS NEXT TO THEM ALREADY KNOW?

```
W171.4 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — thesis T3. Kalshi's liquid prices are right to within 0.7c (170.1). If a thin book beside them is careless, the money comes from
that book, and no engine is needed: the fair value is built from the market's own liquid rungs. Decide it on data already in the repo.
METHODS: M1 (blend and log loss against the mid), M4 (BH, game clusters), M7 (who leaves the money there and why). Work as the leading expert in
relative-value pricing across strikes.
Inputs:
- `12_EXPLORATORY/market_calibration/rows.parquet`: 510,294 rows, commit eafc4934, sha256 starts a549899f; ticker, series, family, game, horizon,
  mid, spread, stale_s, y; 2026-10-01 to 2026-12-22. H-POOLED-1's spread rows are already sealed out by its builder. Repo read, no pull.
- Thin rows (spread 5c or wider) at 2h and 30m: NBA props 8,256 · NHL props 1,097 · NBA team totals 1,003 · NFL props 725. All horizons: NBA
  team totals 6,982 rows in 253 games, steals 3,478 in 245, points-rebounds-assists 3,264 in 228, NFL receiving yards 2,074 in 85.
- `src/prediction_market_bot/quant/blend.py` (fit_w, cv_gain, blend_report) and `src/prediction_market_bot/quant/ladder.py`. No pull anywhere in this block.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M1 / M4 / M7; `12_EXPLORATORY/market_calibration/RESULT_W170_1.md` and its builder;
`12_EXPLORATORY/structural_consistency/` (170.2 tested arbitrage between rungs, not fair value; do not repeat it).

1. Fix the split before looking (~10 min). Commit a short new `12_EXPLORATORY/thin_fair_value/SPEC.md` first: train on games before 2026-12-01, judge
   on games from 12-01 on; the cells; the measures; the bar. One look at the judge set.
2. Fair value from the neighbours (~70 min). For each thin rung, use only OTHER markets of the same game and horizon with a spread of 2c or less:
   - same ladder (a player's points rungs, a team's total rungs): fit the ladder's distribution from the liquid rungs, leave the thin rung out;
   - team totals: from the game total and spread mids;
   - points-rebounds-assists: from the player's own points, rebounds and assists ladders, with the dependence fitted on train.
   Stale rows matter: report results with stale_s under 300 beside all rows. A thin rung with too few liquid neighbours is counted, not filled.
3. Does it know something the thin mid does not (~35 min)? Fit w in p = mid + w x (fair - mid) on train, per family; on the judge set report the
   log-loss gain per row with 90% game-clustered intervals and BH at q 0.10. Show the same for liquid rungs as a control: it should be about zero.
4. Would it pay (~35 min)? On the judge set buy the side fair value favours at the touch (mid plus half the spread) when the gap exceeds half the
   spread plus the fee (`src/prediction_market_bot/quant/money.py`). Net per contract, games, trades per night, family by family. Then the honest second
   number: the same trades with the edge measured from the mid, which only a resting order could earn and which nothing here proves would fill.
5. Read the losers (~15 min). For the best and worst family, look at 20 trades by hand: stale quote, a player ruled out, or a real mispricing?
   A scratch that liquid rungs had priced and the thin one had not is a timing effect; label it.

The bar: a family survives only if step 3's interval clears zero after BH AND step 4's net at the touch is above zero with its interval. Otherwise
write "hypothesis closed (T3 on this family, parked for R&D)". If nothing survives, say so in the first line.

Output: the new `12_EXPLORATORY/thin_fair_value/RESULT_W171_4.md`, code and SPEC beside it, and one DESK row in HYPOTHESIS_DOCTRINE II.10.

Handoff (/session-end): w and log-loss gain per family with n, net at the touch and from the mid, the control row, what the 40 hand-read trades were, METHODS
used, and what was not verified.
END OF BLOCK
```

### W171.5 — PAM'S FIRST POOLED TEST AS A ROUTE

```
W171.5 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — D5(b). No depth factor has been shown to change a route for the better, and every PAM test waits for about 1,000 games per
leaf, which is years. Ask the question the season can answer: pooled over all leaves, does routing on PAM and rest beat routing without them?
METHODS: M2 (point-in-time features), M4 (partial pooling, one pooled test), M5 (paired comparison on the same rows). Work as the leading
expert in hierarchical models for lineup data.
Inputs:
- `qualitative_data/pam_pit/nba/records.jsonl`: 2,413 records with effective_from and effective_until, archetypes fitted on seasons before 2025-26;
  `name_map.json` beside it. Repo read, no pull.
- `12_EXPLORATORY/nba_arch_w109/applied_path_out_rows.csv.gz`: 397 priced 2025-26 moneyline games. Repo read, no pull.
- `12_EXPLORATORY/archive_nba_split/w153_6_fetch.py`: spreads and totals from Kalshi's public history. Its own run: about 8,000 calls, 25 minutes for
  the 294 games after 2026-03-17. Extend the start to 2026-02-11 and cap the pull at 60 minutes; score the games you have.
- 2025-26 player box scores for the rotation: `scripts/nba_player_box_backfill.py`, season 2026; if its source refuses, the sportsdataverse release
  file that `src/prediction_market_bot/c1_signal_ingestion/nba_current_season.py` already uses. One season file, minutes.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M2 / M4 / M5; `12_EXPLORATORY/pam_splits/PREREG.md` (H-DEPTH-PAM-7 judges 2026-27 rows only: this block
reads none); `src/prediction_market_bot/decision_trees/pam_splits.py` and `nba_pam_inputs.py`; `src/prediction_market_bot/decision_trees/filters/nba_depth.py`
(S6 rest and density); `12_EXPLORATORY/archive_nba_split/RESULT_W153_6.md`.

1. SPEC first (~20 min). Commit the new `12_EXPLORATORY/nba_depth_pool/SPEC.md` before joining any outcome: population 2025-26 only; fit on games to
   2026-03-17, judge after; factors = PAM lineup mix (side and total cells) and S6 rest / density, exactly as the two modules define their leaves;
   the shot-zone split is left out because 153.6 already read these games for it. Quote = last 1-minute candle at or before start minus 60 minutes.
2. Point-in-time join (~50 min). Rotation = the module's own rule (last 10 team games before the tip). A PAM record counts only if effective_from is
   at or before the game date and before effective_until. The records were
   written in November 2026, so recorded_at is ignored here; say so in the result (it is why this is EXPLORATORY). Print the share of games with a known leaf; under 60% known, stop and report why.
3. Two routers on the same rows (~50 min). Arms RIDE, FADE (the complement, as in SPEC_W153_6) and NO BET, net after the taker fee at the touch.
   - Base: arm chosen by market state only (family, price tier).
   - Depth: the same tiers split by the factor leaf, each leaf's net shrunk toward its tier with `partial_pool` in
     `src/prediction_market_bot/quant/variance.py`.
   Both may choose NO BET. That matters: in 153.6 a split "gained" 1.25c only by sitting out losing bets.
4. One number (~25 min). Judge set, game-clustered: depth net minus base net, 95% interval, and the smallest difference this n can see at 80% power.
   Beside it: how many leaves changed arm, how many of those moved to a real bet instead of NO BET, and whether the depth router's own net is above zero.
   Then the same line for PAM alone and rest alone, labelled secondary.
5. What it means for the build (~20 min). If depth changes routes and the interval clears zero: write a DRAFT forward pre-registration, pooled, with the n
   and date it can decide in 2026-27. If not: name the smallest effect ruled out, and how many games a pooled forward test would need for half of it.

Words: a losing look closes this hypothesis only (parked for R&D); PAM stays a factor in the tree and in the engines.

Output: the new `12_EXPLORATORY/nba_depth_pool/RESULT_W171_5.md`, code beside it, one HYPOTHESIS_DOCTRINE row (new id, no 2026-27 row read).

Handoff (/session-end): known-leaf share, the one number with its interval and detectable effect, arms changed and how many became real bets, PAM alone and
rest alone, METHODS used, and what was not verified.
END OF BLOCK
```

---

## Needs your decision

**Nothing open.** Ruled 2026-12-22 14:25 PT (operator: "Proceed with recommendations for those tactical matters that require operating decisions"), as recommended:

1. **Main-line engine depth paused for Waves 171-180**, only for work whose sole goal is to beat the mid. Engines keep running, frozen tests keep running, PAM and factor splits continue. DOCTRINE §7.
2. **Combo work before trade tape** for box memory and disk.
3. **`archive_dense_install` shelved.** Both approvals below stand unused; it is not run.
4. **Earned NFL spread leaf's closing line** is the last archived mid before kickoff (`12_EXPLORATORY/earned_leaf/AMENDMENT_2026-12-22_CLV_CLOSE.md`).
5. **Hard Rule 9** reworded to match ADR-0068.
6. **The stale Mac checkout (GG-2054)** is the window's to move; nothing is deleted.
7. SW-11's 04:10Z scheduled task is switched off; SW-12 runs its box reads.

**Coming, nothing to decide now:** if selling combos survives 171.2 and its forward test, whether to build a G6 path for a very small real quoting test.

**Housekeeping:** Muse's GitHub token expires about 2027-02-28.

**Standing approvals not yet run (verbatim):**

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> *(SW-12 12-22: of these five, `props_arm_orders_install` and `nhl_inplay_install` are installed; `data_offload_install`, `archive_dense_install` and `mlb_board_install` were refused by the disk gate 12-04.)*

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

