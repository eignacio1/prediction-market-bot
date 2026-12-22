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

## ▶ NOW — WAVE 170 · SW-11 (last wave) · seven blocks, 170.1-170.7 (operator 12-22 10:02 PT: "make it count ... 5 blocks"; 170.6-170.7 added 11:39 PT: "take advantage of the fact that YOU have context within this window")

**Wave 169 close (12-22 ~18:45Z, #855).**
- **Gone:** parlays are not shown rich (169.1: demo's RFQ quote is a stub; public combo prices sit near their hit rates; H-COMBO-FADE-1
  parked). NHL puck line RIDE fails BH (p 0.023 against 0.0028), and no backfill cell survives (169.2). Resting never beats taking for any
  arm, across 51,420 decided resting decisions (169.5). The engine split changes 0 routes (169.4).
- **Alive:** the 7 DESK timing cells, pre-registered (H-DESK-LATE-1, H-DESK-MID-1, H-DESK-LATE-MLB-1; forward from 12-23); SW-10's
  earned NFL spread leaf, whose edge came at settlement.
- **Running:** NBA builds on the box (3 of 3, 220 MB, GG-2166 resolved). OPEN gaps 192 → 87.

**What 170 is for.** After 169 waves, prediction hasn't beaten the market anywhere, and the deployment edges tested so far are gone. This
wave tests four theses that need no better engine, each decided by data already held. A fifth block runs the full PDTP assessment, so
SW-12 starts from a reasoned answer, not from this window's summary.
- **The market's own price as the signal:** a favourite-longshot bias by family, price and horizon (170.1).
- **Structural consistency inside a game's markets** (170.2).
- **Whether news reaches us before the price moves** (170.3).
- **What a line move predicts** (170.4).
- **The PDTP run** (170.5).

**Pillars:** PROOF (170.1-170.3, 170.5) · EXECUTION E2 (170.4). No PLUMBING block.

**Dependencies:** none. Each block reads data that exists today; 170.5 reads the evidence pack and whatever 170.1-170.4 have pushed
when it runs, and doesn't wait for them.

**Rules:** Hard Rule 17, `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` (methods: rule 7) and `/session-end` (rewritten 12-22). Frozen
populations are excluded with `12_EXPLORATORY/exec_backfill/` SEALS and a test, and every block uses the backfill's own fee function (no
re-derived fee). Exploratory results are labelled EXPLORATORY. A survivor gets a DESK registry entry (HYPOTHESIS_DOCTRINE II.10), and its
PREREG is the window's or SW-12's.

| Block | Owns |
|---|---|
| 170.1 | new `12_EXPLORATORY/market_calibration/` |
| 170.2 | new `12_EXPLORATORY/structural_consistency/` |
| 170.3 | new `12_EXPLORATORY/info_arrival/` |
| 170.4 | new `12_EXPLORATORY/line_moves/`, its DESK registry entries |
| 170.5 | new `12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md` |
| 170.6 | new `scripts/land_wave.py`, new `tests/test_land_wave.py` |
| 170.7 | `scripts/distance_to_optimum.py` (R1 / R2 only), new `scripts/running_inventory_read.py`, new `tests/test_running_r1.py` |

`scripts/box_tasks.py`: each block adds only its own read keys.

---

### W170.1 — IS THE MARKET'S OWN PRICE MISCALIBRATED? (favourite-longshot bias by family, price and horizon)

```
W170.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — if Kalshi's own price is systematically wrong somewhere (longshots overpriced, favourites underpriced, or the reverse),
the arm is ride or fade by price bucket, with no engine needed. SW-10's earned NFL spread leaf made its money at settlement, not from line
movement, which hints at exactly this. Measure the market's calibration on every settled market since Nov 6.
METHODS: M1 (reliability by bucket, Murphy decomposition), M7 (favourite-longshot bias; Snowberg & Wolfers), M4 (BH across cells;
cluster by game). Work as the leading expert in betting-market efficiency. Spend up to 10 minutes searching for current work on
favourite-longshot bias in exchange and prediction markets.

READ FIRST: COMMON_RULES.md; `04_EXECUTION/WAVE_BLOCKS/METHODS_LIBRARY.md` M1 / M4 / M7; the price archive (`PRICE_ARCHIVE`, daily
`prices_YYYY-MM-DD.jsonl[.gz]`, read ONLY through `src/prediction_market_bot/io_jsonl.py`); how settled outcomes are read (reuse the source
`scripts/board_ledger_settle.py` uses, 168.2); `12_EXPLORATORY/exec_backfill/` (fee function, SEALS).

1. **Build the set (~40 min).** Take every NFL / NBA / NHL game-family and prop market settled since 2026-11-06 (plus MLB 2026
   postseason as a separate cell). Take its mid at fixed horizons before start (24 h, 6 h, 2 h, 30 min, from the archive) and its outcome.
   Drop sealed rows. Stream day by day, never loading a month at once. Write a parquet of rows (ticker, family, sport, horizon, mid,
   spread, outcome) to the new `12_EXPLORATORY/market_calibration/rows.parquet` (gitignored if over 20 MB; then commit a sample and the
   builder).
2. **Measure (~60 min).** Per family × price bucket (0-0.1, 0.1-0.25, 0.25-0.4, 0.4-0.6, 0.6-0.75, 0.75-0.9, 0.9-1) × horizon:
   - realized rate vs mean mid, with game-clustered bootstrap intervals and n;
   - Brier reliability and resolution;
   - the net per contract of buying YES / NO at the touch (the mid plus half the spread) after the backfill's fee.

   Apply BH at q = 0.10 across all cells.
3. **Robustness (~30 min).** For each survivor: split by month and by sport, and check that it holds with the touch price instead of the
   mid. A survivor that only exists at the mid is not an edge.
4. **Output.** A new `12_EXPLORATORY/market_calibration/RESULT_W170_1.md` (EXPLORATORY), with a reliability chart (png) per family. Add a
   DESK registry entry per survivor (thesis, mechanism, baseline = no bet).

Handoff (/session-end): the survivor table with n and intervals, the robustness checks, METHODS used, and what was not verified.
END OF BLOCK
```

---

### W170.2 — DO A GAME'S MARKETS AGREE WITH EACH OTHER? (structural consistency, no prediction)

```
W170.2 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — a game's spread ladder, total ladder, moneyline and team totals all imply one joint distribution of the score. Where
Kalshi's prices contradict each other beyond fees and spread, the trade needs no prediction: the market disagrees with itself. Find out
how often, how large, and whether it's takeable at the touch.
METHODS: M6 (implied distributions; dependence between margin and total), M3 (touch prices, depth, a fill counts only if both legs
exist), M4 (BH; cluster by game). Work as the leading expert in derivatives no-arbitrage pricing applied to sports ladders. Spend up to
10 minutes searching for how exchange-traded sports ladders are checked for consistency.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M3 / M4 / M6; the price archive via io_jsonl (books with best bid / ask per ticker); Kalshi
ticker families for spreads, totals, moneylines and team totals (see `src/prediction_market_bot/board_draws/` adapters for the mapping); the
backfill's fee function and SEALS.

1. **Checks per game snapshot (every archived snapshot from 24 h to start, since 11-06):**
   - **monotonicity:** P(margin > k) must fall as k rises, and P(total > t) must fall as t rises;
   - **exclusive sets** (moneyline both sides; a ladder's adjacent rungs) sum within fees and spread;
   - **cross-family:** the moneyline vs P(margin > 0) from the spread ladder; team totals vs game total plus spread.
2. **Size it.** For every violation, the profit per contract at the touch on every leg after the backfill's fee, and whether the book
   depth covers one contract. Report per family pair: count, size distribution, how long violations last between snapshots, and the
   share still present at the next snapshot.
3. **Decide.** BH across family pairs. A takeable violation that recurs is a candidate arm: STRUCTURE, a new DESK thesis with its
   mechanism and a baseline of no bet. If none survives, it's a routing result, said plainly.
4. **Output:** a new `12_EXPLORATORY/structural_consistency/RESULT_W170_2.md` (EXPLORATORY), plus the checker as a module with tests on
   fixtures.

Handoff (/session-end): violations per family pair with takeable net, persistence, METHODS used, and what was not verified.
END OF BLOCK
```

---

### W170.3 — DOES NEWS REACH US BEFORE THE PRICE MOVES? (information-arrival event study)

```
W170.3 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — availability (goalies, lineups, inactives) is the factor class Muse feeds the engines. It can only make a timing edge if
we hold the news before the market has priced it. Measure, per news type, how far the price moves before vs after Muse's snapshot time.
That decides whether availability is a timing edge or only a pre-game prior.
METHODS: M7 (event studies around information arrival), M2 (which availability events matter by sport), M4 (clustered intervals; BH
across news types × sport). Work as the leading expert in market microstructure event studies. Spend up to 10 minutes searching for
how sports-market prices react to lineup and injury news.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M2 / M4 / M7; Muse snapshots `qualitative_data/archive_vendor/snapshots/live/` (nhl goalies,
nba lineups, nfl inactives; `snapshot_at_utc` is the time we hold it); `src/prediction_market_bot/archive_intake/snapshots.py`; the price
archive via io_jsonl; the 169.5 public trade prints (`12_EXPLORATORY/exec_backfill/`); gap log GG-2070 (Muse lineup source down).

1. **Events.** Each snapshot record that changes something versus the prior expectation:
   - a goalie confirmed who is not the season starter;
   - an NBA starter listed out;
   - an NFL inactive who is a starter.

   For each event take snapshot_at_utc and the affected markets (moneyline, spread, total, the player's props).
2. **Price path.** The mid from 6 h before to 30 min after snapshot_at_utc, from the archive and prints. Measure the share of the total
   move (snapshot−6 h → start) that happened before snapshot_at_utc, per news type × sport, with intervals.
3. **What's takeable.** The net per contract of trading at the touch at snapshot_at_utc + 2 min in the news direction, held to start,
   after the backfill's fee. Apply BH.
4. **Latency.** Per news type: the typical gap between the market's move and our snapshot. Say how early a snapshot would have to arrive
   to capture the move, so the Muse schedule can be judged on it.
5. **Output:** a new `12_EXPLORATORY/info_arrival/RESULT_W170_3.md` (EXPLORATORY). Survivors go into the DESK registry.

Handoff (/session-end): share-of-move-before-snapshot per news type, the takeable net, the latency needed, METHODS used, and what was not
verified.
END OF BLOCK
```

---

### W170.4 — WHAT DOES A LINE MOVE PREDICT? (continuation vs reversal, by horizon and size)

```
W170.4 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — the MOMENTUM arm nets +0.0121 per contract as a taker, with an interval spanning 0 (12-22 backfill). It is one
pooled number over very different situations. Find where a move continues (momentum) and where it reverses (fade the move). Paired
against RIDE on the same opportunities, through the DESK harness.
METHODS: M7 (overreaction / underreaction by horizon), M5 (paired replay; the logging policy's selection), M4 (BH; e-values for the
forward follow-up). Work as the leading expert in short-horizon return predictability. Spend up to 10 minutes searching for momentum
vs reversal in betting-exchange prices.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M4 / M5 / M7; `src/prediction_market_bot/research_desk/` (registry, replay, SEALS) and
`scripts/desk_explore.py`; HYPOTHESIS_DOCTRINE II.10; the price archive and 169.5 prints; the 12-22 backfill net read
(20261222T042642Z_exec_backfill_net_read).

1. **Opportunities.** Every archived snapshot where the mid moved at least k ticks (k = 2, 4, 8) in the preceding window w (15 min,
   1 h, 6 h), by family and hours to start.
2. **Policies (paired, through the harness).**
   - Baseline: RIDE (back the current price).
   - Candidates: follow the move, fade the move, and no bet.

   Report per family × k × w × horizon bucket: paired net per opportunity after the fee, game-clustered interval, n, and BH survivors at
   q = 0.10.
3. **Mechanism check.** For each survivor, does the move coincide with a news event (170.3's event list if pushed, otherwise Muse
   snapshot times)? A move with news that continues is information; a move without news that reverses is overreaction. Name which.
4. Add registry entries and the round file. Update II.10 (a new DESK-MOVE row: STATED → explored), and nothing else in that file.

Handoff (/session-end): the shortlist with mechanism labels, the survivors, METHODS used, and what was not verified.
END OF BLOCK
```

---

### W170.5 — THE PDTP ASSESSMENT: WHERE THIS BOT'S EDGE COMES FROM (Opus, its own session)

```
W170.5 - PROOF - MODEL: Opus (operator 12-21 22:01 PT) - ~3 h
PURPOSE: PROOF — run the Princeton Deep Thinking Protocol (`00_ADMIN/Princeton Protocol.txt`, every category, in order) on one question.
The answer is SW-12's starting point.

THE QUESTION: after 169 waves, the engines out-price the generic models but not the market, and the deployment edges tested so far are
gone. Where is this bot's edge actually going to come from? What does the build look like if every wave is aimed at it?

METHODS: PDTP in full. Its Knowledge Loading uses `04_EXECUTION/WAVE_BLOCKS/METHODS_LIBRARY.md` M1-M9 as a floor and searches the web for
better. Work as the leading quant researcher in sports and event-contract markets. This block is not light: PDTP is the tool here.

READ FIRST:
- `12_EXPLORATORY/edge_question/EVIDENCE_PACK_SW11.md` (the evidence, with sources; its section 5 is a belief to test, not to inherit);
- its 169 addendum at the bottom;
- DOCTRINE.md;
- HYPOTHESIS_DOCTRINE.md;
- CLAUDE.md's north star;
- whatever 170.1-170.4 have pushed by the time you reach Category 06 (read their RESULT files if present; don't wait for them).

1. **Run PDTP category by category,** with its required artifacts: the Subproblem Log, the claim graph and the adversarial pass. Ground
   every claim in the evidence pack, the repo or a cited source. Mark anything unsupported as an assumption.
2. **The adversarial pass must argue both:** the case that no durable edge exists at this scale with free data and Kalshi fees, and the
   case for the strongest edge thesis. The answer says which wins and why.
3. **Deliverable:** a new `12_EXPLORATORY/edge_question/PDTP_EDGE_ASSESSMENT.md` with:
   - (a) ranked edge theses, each with its mechanism, the cheapest decisive test, and what would kill it;
   - (b) the ten-wave build sequence aimed at the top theses: what stops, what continues, what is parked;
   - (c) measures that tell within two weeks whether the aim is right;
   - (d) where the evidence pack's beliefs are wrong;
   - (e) what the operator must decide.

   2,500 words at most. Assumptions are marked.

Handoff (/session-end): the top three theses and the first three waves of the sequence, in ten lines.
END OF BLOCK
```

---

### W170.6 — LANDING A WAVE BECOMES ONE SCRIPT (what the window did by hand five times, with its mistakes)

```
W170.6 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING — every wave lands as one integration PR (WINDOW_RULES 6). SW-11 did this by hand for Waves 166-169 and erred almost
every time:
- duplicate gap ids across two PRs (W167: GG-2162 / 2163);
- a gap log edited by two blocks that both ran the retire step (W169: merged by entry id);
- `scripts/box_tasks.py` with both sides adding keys;
- DECISION_LOG conflict markers committed;
- a prepush FAIL missed by truncating output (W168);
- window pushes to main re-conflicting the land-all PR (W119).

Make landing one script that does the safe merges, refuses the unsafe ones, and reports.
METHODS: M9 (scripted, idempotent, refuses rather than guesses). Work as the leading release engineer for a monorepo with many
concurrent branches. Spend up to 10 minutes searching for how merge queues resolve append-only files.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M9; WINDOW_RULES 6; WINDOW_ERROR_LOG W115, W116, W119; DECISION_LOG rows for the 167-169 land-alls
(each lists the conflicts met); `scripts/retire_resolved_gaps.py`, `scripts/generate_gap_arm_index.py`,
`scripts/lib/gg_id_uniqueness_check.py`, `scripts/prepush_check.py`.

1. **A new `scripts/land_wave.py <pr> [<pr> ...]`:**
   - **setup:** makes a worktree from origin/main on branch `w<wave>-land-all` and merges each PR head in order;
   - **append-only markdown** (DECISION_LOG, SESSION_CLAIMS, the PLAN / TODO_NEXT / MEMORY_BANK nav lines, ACTIVE_QUEUE_ARCHIVE):
     keeps both sides, in order, markers removed;
   - **gap log, archive and arm index:** merges by entry id. Base is ours; an entry changed only on theirs takes theirs; an entry changed
     on both is a stop. Then it runs the retire step once, regenerates the arm index and runs the uniqueness check;
   - **`box_tasks.py` TASKS, `RUNTIME_REGISTRY.toml` entries, `deploy/*.env` lines:** takes the union when both sides only ADD distinct
     keys. The same key edited two ways is a stop;
   - **new GG ids:** the same new id in two PRs gets renumbered in the later PR's files, and the report says so;
   - **anything else:** a stop, listing the files;
   - **the end:** runs `prepush_check.py` and prints EVERY FAIL line with its PRE-EXISTING classification. It opens the PR with a body
     listing merges, resolutions, renumbers and the prepush verdict. It never merges to main.
2. **Tests** (a new `tests/test_land_wave.py`) on throwaway fixture repos: append-only union; a gap-log by-id merge where both sides
   retired entries; a box_tasks union; the same key edited two ways (stop); a duplicate new GG id (renumber); a non-append conflict
   (stop).
3. Replay it on the real Wave 169 PRs (#848-#854, heads still on origin), in a scratch worktree, never pushed. It must reproduce #855's
   open-gap count (87) and key set.

Handoff (/session-end): the replay result against #855, the test list, and what was not verified.
END OF BLOCK
```

---

### W170.7 — BUILT VS RUNNING (R1 / R2): THE NUMBER THAT WOULD HAVE CAUGHT "THE ENGINES WERE NEVER SCHEDULED"

```
W170.7 - BREADTH - MODEL: Sonnet - ~3 h
PURPOSE: BREADTH — the operator defined R1 / R2 on 12-08 (CLAUDE.md, RUNNING): every built component counted as running green / built OFF
/ installed-not-writing, and each OFF item with the gate it waits on and its age. It was "computed by B-203; reported n/a until then",
and it never was. That is how the producer and board challenger sat "default OFF, never scheduled" until W168 found them. Compute it
from box readbacks, never from registry status (GG-2013).
METHODS: M9 (measure on the box; a status flag is not evidence), M1-style honesty about "unknown" (a component with no readback counts as
unknown, never as running). Work as the leading SRE for a fleet of batch jobs.

READ FIRST: COMMON_RULES.md; METHODS_LIBRARY M9; CLAUDE.md "RUNNING — built vs running"; `scripts/distance_to_optimum.py` (B1H row check,
`B1H_LEDGER_ROOTS`); `02_ARCHITECTURE_DESIGN/RUNTIME_REGISTRY.toml`; `scripts/running_inventory.py` (PM_* switches); `scripts/box_tasks.py`
(`*_install` / `*_readback` keys).

1. **Inventory.** Every built component by kind:
   - cron / service / workflow (RUNTIME_REGISTRY);
   - model / engine (the board producers per sport);
   - order path (arm, props, engine, props-shape, combo streams);
   - logging key;
   - tree split behind a switch (default-OFF PM_*);
   - box install (an `*_install` key).

   Each gets the file or log it should write.
2. **Box readback.** A new `scripts/running_inventory_read.py` plus box key `running_inventory_read` (read-only, MemoryMax 200M): per
   component, the newest row timestamp it wrote and the row count in the last 48 h. No outcome is printed.
3. **R1 / R2 in `scripts/distance_to_optimum.py`:** R1 = running green ÷ built, per kind, never pooled. R2 = each OFF item with its gate
   (memory, approval by name, a look, a switch, a defect) and its age in days. A component without a readback counts as UNKNOWN, never
   running. Tests on fixtures go in a new `tests/test_running_r1.py`.
4. **Today's numbers:** run it on the box result if the key has run (window), else on a local fixture. In the handoff, list the five
   oldest OFF items with their gates.

Handoff (/session-end): R1 per kind, the R2 list, and what was not verified.
END OF BLOCK
```

## Needs your decision

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.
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

